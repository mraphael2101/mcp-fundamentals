"""A minimal hosted Hugging Face chat-completions wrapper."""

import argparse
import sys

import httpx

from mcp_fundamentals.cli import required_env


ENDPOINT = "https://router.huggingface.co/v1/chat/completions"


def chat(messages, *, token=None, model=None, tools=None, client=None):
    """Send chat messages and return the assistant message, including any tool calls.

    Tool calls are returned to the caller, never executed by this wrapper.
    """
    token = token or required_env("HF_TOKEN")
    model = model or required_env("HF_MODEL")
    payload = {"model": model, "messages": messages, "stream": False}
    if tools is not None:
        payload["tools"] = tools

    def request(http_client):
        response = http_client.post(
            ENDPOINT,
            headers={"Authorization": f"Bearer {token}"},
            json=payload,
        )
        response.raise_for_status()
        try:
            return response.json()["choices"][0]["message"]
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            raise ValueError("Hugging Face returned an invalid chat response.") from exc

    if client is not None:
        return request(client)
    with httpx.Client(timeout=60) as http_client:
        return request(http_client)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prompt", help="Text to send to the hosted model")
    args = parser.parse_args()
    try:
        message = chat([{"role": "user", "content": args.prompt}])
        print(message.get("content") or "(No text response.)")
    except (ValueError, httpx.HTTPError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()