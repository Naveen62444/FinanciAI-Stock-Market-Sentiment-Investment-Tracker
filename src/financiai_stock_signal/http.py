from __future__ import annotations
import json
import time
from pathlib import Path
from hashlib import sha256
import requests

class CachedHttpClient:
    """Small GET client with file caching, timeout and 429/5xx backoff."""
    def __init__(self, cache_dir: str, timeout: int = 30, max_attempts: int = 4):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.timeout = timeout
        self.max_attempts = max_attempts
        self.session = requests.Session()

    def _path(self, url: str, params: dict) -> Path:
        raw = json.dumps([url, sorted(params.items())], sort_keys=True).encode()
        return self.cache_dir / f"{sha256(raw).hexdigest()}.json"

    def get_json(self, url: str, params: dict, headers: dict | None = None, refresh: bool = False):
        path = self._path(url, params)
        if path.exists() and not refresh:
            return json.loads(path.read_text(encoding="utf-8"))
        last_error = None
        for attempt in range(self.max_attempts):
            try:
                response = self.session.get(url, params=params, headers=headers, timeout=self.timeout)
                if response.status_code == 429 or response.status_code >= 500:
                    wait = float(response.headers.get("Retry-After", 2 ** attempt))
                    time.sleep(min(wait, 20))
                    continue
                response.raise_for_status()
                data = response.json()
                path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
                return data
            except (requests.RequestException, ValueError) as exc:
                last_error = exc
                time.sleep(min(2 ** attempt, 8))
        raise RuntimeError(f"API request failed after {self.max_attempts} attempts: {last_error}")
