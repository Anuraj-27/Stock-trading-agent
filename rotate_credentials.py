"""Run locally from the app directory with the private config.yaml present."""

import os
import secrets
import tempfile
from getpass import getpass
from pathlib import Path

import bcrypt
import yaml


def main():
    path = Path("config.yaml")
    if not path.is_file() or path.is_symlink():
        raise SystemExit("Run beside your private config.yaml file.")
    config = yaml.safe_load(path.read_text(encoding="utf-8"))
    username = input("Existing username: ").strip()
    users = config["credentials"]["usernames"]
    if username not in users:
        raise SystemExit("Unknown username. Nothing changed.")

    password = getpass("New unique password (at least 16 characters): ")
    if len(password) < 16 or len(password.encode()) > 72:
        raise SystemExit("Use at least 16 characters and at most 72 UTF-8 bytes.")
    if not secrets.compare_digest(password.encode(), getpass("Confirm password: ").encode()):
        raise SystemExit("Passwords differ. Nothing changed.")

    users[username]["password"] = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    config["cookie"]["key"] = secrets.token_urlsafe(48)
    # Re-serialize to discard comments that may contain old credentials.
    fd, name = tempfile.mkstemp(dir=path.parent, prefix=".config-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as tmp:
            yaml.safe_dump(config, tmp, sort_keys=False)
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)
    print("Local password and cookie key rotated. Update the private deployment config and restart.")


if __name__ == "__main__":
    main()
