"""Small GitHub REST client with pagination and explicit failures."""
import json
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

API = "https://api.github.com"


class GitHub:
    def __init__(self, token=None):
        """Store an optional API token for authenticated, read-only requests."""
        self.token = token

    def get(self, path, **params):
        """Fetch and decode a JSON response from a GitHub REST API endpoint.

        Supply query parameters as keyword arguments. Return an empty list for
        an empty repository's commits endpoint; raise an actionable error for
        other API or network failures rather than silently using partial data."""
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
            # GitHub returns 409 when a repository has no commits yet. That
            # is a valid empty result, unlike access or rate-limit errors.
            if error.code == 409 and path.endswith("/commits"):
                return []
            raise RuntimeError(f"GitHub HTTP {error.code} for {path}; no snapshot written. "
                               "Check repository access or rate limits and retry.") from None
        except (URLError, TimeoutError) as error:
            raise RuntimeError(f"GitHub request failed for {path}: {type(error).__name__}") from None

    def pages(self, path, **params):
        """Yield records across API pages until the last page is reached.

        Always request 100 records per page. Fail if the response is not a list
        or the page limit is reached, so a truncated result is never accepted."""
        for page in range(1, 1001):
            records = self.get(path, per_page=100, page=page, **params)
            if not isinstance(records, list):
                raise RuntimeError(f"Unexpected list response for {path}")
            yield from records
            if len(records) < 100:
                return
        raise RuntimeError(f"Pagination limit reached for {path}")
