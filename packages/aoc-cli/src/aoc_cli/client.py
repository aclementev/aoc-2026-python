"""The only module that talks to adventofcode.com."""

import os
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from aoc_cli.puzzle import YEAR, AocError

BASE_URL = "https://adventofcode.com"


def user_agent() -> str:
    # AoC asks automated tools to identify themselves so its maintainers can
    # reach the author; AOC_USER_AGENT lets you add a repo URL or contact.
    return os.environ.get("AOC_USER_AGENT") or f"aoc-{YEAR}-python/0.1 (personal tool)"


class Client:
    def __init__(self, session: str) -> None:
        self._session = session

    def _request(self, path: str, form: dict[str, str] | None = None) -> str:
        url = f"{BASE_URL}/{YEAR}/{path}"
        req = Request(
            url,
            data=urlencode(form).encode() if form else None,
            headers={"Cookie": f"session={self._session}", "User-Agent": user_agent()},
        )
        try:
            with urlopen(req, timeout=30) as resp:
                return resp.read().decode()
        except HTTPError as e:
            # AoC answers an expired or bogus cookie with 400 or 500, not 401.
            if e.code in (400, 401, 500):
                raise AocError(
                    f"{url} rejected the session cookie; run `uv run aoc login` with a fresh one"
                ) from None
            if e.code == 404:
                raise AocError(f"{url} returned 404: not unlocked yet?") from None
            raise

    def input(self, day: int) -> str:
        return self._request(f"day/{day}/input")

    def page(self, day: int) -> str:
        return self._request(f"day/{day}")

    def submit(self, day: int, part: int, answer: str) -> str:
        return self._request(f"day/{day}/answer", {"level": str(part), "answer": answer})
