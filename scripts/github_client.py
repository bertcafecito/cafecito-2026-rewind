"""Small GitHub REST client with pagination and explicit failures."""
import json
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

API = "https://api.github.com"


class GitHub:
    def __init__(self, token=None):
        self.token = token

    def get(self, path, **params):
        url = API + path + ("?" + urlencode(params) if params else "")
        headers = {"Accept": "application/vnd.github+json",
                   "X-GitHub-Api-Version": "2022-11-28",
                   "User-Agent": "cafecito-2026-rewind"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        try:
            with urlopen(Request(url, headers=headers), timeout=45) as response:
                return json.load(response)
        except HTTPError as error:
            if error.code == 409 and path.endswith("/commits"):
                return []
            raise RuntimeError(f"GitHub HTTP {error.code} for {path}; no snapshot written. "
                               "Check repository access or rate limits and retry.") from None
        except (URLError, TimeoutError) as error:
            raise RuntimeError(f"GitHub request failed for {path}: {type(error).__name__}") from None

    def pages(self, path, **params):
        for page in range(1, 1001):
            records = self.get(path, per_page=100, page=page, **params)
            if not isinstance(records, list):
                raise RuntimeError(f"Unexpected list response for {path}")
            yield from records
            if len(records) < 100:
                return
        raise RuntimeError(f"Pagination limit reached for {path}")
