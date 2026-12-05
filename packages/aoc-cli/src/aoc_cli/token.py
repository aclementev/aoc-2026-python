"""The session cookie lives in the macOS login keychain, via `/usr/bin/security`."""

import os
import subprocess

from aoc_cli.puzzle import AocError

# The same keychain item the Rust CLI in ../aoc-2026 uses: the cookie is your
# AoC login, not per-repo state, so one `login` serves every tool and an
# expired cookie only needs replacing once.
SERVICE = "aoc-cli"
ACCOUNT = "session"


def get() -> str:
    """`AOC_SESSION` wins over the keychain, for one-off shells and CI."""
    if token := os.environ.get("AOC_SESSION", "").strip():
        return token
    result = subprocess.run(
        ["security", "find-generic-password", "-s", SERVICE, "-a", ACCOUNT, "-w"],
        capture_output=True,
        check=False,
        text=True,
    )
    if result.returncode != 0:
        raise AocError("no session token found: run `uv run aoc login` (or set AOC_SESSION)")
    return result.stdout.strip()


def store() -> None:
    print(
        "Paste the value of the `session` cookie from adventofcode.com\n"
        "(DevTools → Application/Storage → Cookies). Input is hidden.\n"
    )
    # A trailing `-w` with no value makes `security` prompt on the terminal
    # itself, so the token never appears in argv (visible to `ps`) or in this
    # process.
    result = subprocess.run(
        ["security", "add-generic-password", "-U", "-s", SERVICE, "-a", ACCOUNT,
         "-l", "Advent of Code session", "-w"],
        check=False,
    )  # fmt: skip
    if result.returncode != 0:
        raise AocError("`security add-generic-password` failed")
    print(f"Stored in the login keychain as service {SERVICE!r}.")


def delete() -> None:
    result = subprocess.run(
        ["security", "delete-generic-password", "-s", SERVICE, "-a", ACCOUNT],
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        raise AocError("no stored session token to remove")
    print("Removed the session token from the keychain.")
