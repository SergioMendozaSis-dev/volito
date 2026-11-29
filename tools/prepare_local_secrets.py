#!/usr/bin/env python3
"""Create ignored, high-entropy local secrets without printing their values."""

from __future__ import annotations

import argparse
import os
import secrets
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ENV_PATH = ROOT / ".env"
DEVICE_SECRETS_PATH = ROOT / "firmware" / "device_secrets.py"


def read_env() -> tuple[list[str], dict[str, str]]:
    lines = ENV_PATH.read_text(encoding="utf-8").splitlines() if ENV_PATH.exists() else []
    values: dict[str, str] = {}
    for line in lines:
        if "=" in line and not line.lstrip().startswith("#"):
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip()
    return lines, values


def write_env_value(lines: list[str], key: str, value: str) -> list[str]:
    prefix = f"{key}="
    replaced = False
    result = []
    for line in lines:
        if line.startswith(prefix):
            if not replaced:
                result.append(f"{key}={value}")
                replaced = True
        else:
            result.append(line)
    if not replaced:
        result.append(f"{key}={value}")
    return result


def ensure_secret(values: dict[str, str], lines: list[str], key: str, *, length: int) -> tuple[dict[str, str], list[str], bool]:
    current = values.get(key, "")
    if len(current) >= length and not current.lower().startswith(("replace_", "generate_", "change_me")):
        return values, lines, False

    if key == "APP_DB_PASSWORD":
        generated = secrets.token_hex(32)
    elif key == "DASHBOARD_SECRET_KEY":
        generated = secrets.token_urlsafe(48)
    else:
        generated = secrets.token_urlsafe(32 if key == "DASHBOARD_PASSWORD" else 48)
    values[key] = generated
    lines = write_env_value(lines, key, generated)
    return values, lines, True


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--new-env",
        action="store_true",
        help="Also replace the example database-owner password for a brand-new local volume.",
    )
    args = parser.parse_args()

    lines, values = read_env()
    generated = []
    for key, minimum in (
        ("IOT_DEVICE_TOKEN", 48),
        ("APP_DB_PASSWORD", 64),
        ("DASHBOARD_PASSWORD", 32),
        ("DASHBOARD_SECRET_KEY", 48),
    ):
        values, lines, changed = ensure_secret(values, lines, key, length=minimum)
        if changed:
            generated.append(key)

    if args.new_env:
        values, lines, changed = ensure_secret(values, lines, "POSTGRES_PASSWORD", length=48)
        if changed:
            generated.append("POSTGRES_PASSWORD")

    ENV_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    ENV_PATH.chmod(0o600)

    token = values["IOT_DEVICE_TOKEN"]
    DEVICE_SECRETS_PATH.write_text(
        "# Local-only device credential. This file is ignored by Git.\n"
        f"DEVICE_TOKEN = {token!r}\n",
        encoding="utf-8",
    )
    DEVICE_SECRETS_PATH.chmod(0o600)

    if generated:
        print("Generated local secrets for: " + ", ".join(generated) + ". Values were not printed.")
    else:
        print("Local secrets are present and the firmware token file is synchronized. Values were not printed.")


if __name__ == "__main__":
    main()
