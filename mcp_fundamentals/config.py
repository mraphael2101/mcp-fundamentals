"""Small shared configuration helpers."""

import os


def required_env(name):
    value = os.environ.get(name, "").strip()
    if not value:
        raise ValueError(f"Set the {name} environment variable first.")
    return value