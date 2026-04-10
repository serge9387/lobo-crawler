#!/usr/bin/env python3
import os
import time
import json
from pathlib import Path

try:
    import requests
except Exception:
    raise SystemExit("missing Python dependency: pip install requests")

AGENT_ROOT = Path(__file__).resolve().parents[2]
RUNTIME_DIR = AGENT_ROOT / "runtime"
RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
CACHE_FILE = RUNTIME_DIR / "reddit_token_cache.json"

USER_AGENT_DEFAULT = os.environ.get("REDDIT_USER_AGENT", "linux:lobo-tech.reddit:v1.0 (by /u/youruser)")


def _load_cache():
    if CACHE_FILE.exists():
        try:
            return json.loads(CACHE_FILE.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def _save_cache(obj):
    CACHE_FILE.write_text(json.dumps(obj), encoding="utf-8")


def _env(name):
    return os.environ.get(name)


def get_access_token():
    """Return a valid access_token (cached until expiry). Requires env vars:
    REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET, REDDIT_REFRESH_TOKEN
    """
    client_id = _env("REDDIT_CLIENT_ID")
    client_secret = _env("REDDIT_CLIENT_SECRET")
    refresh_token = _env("REDDIT_REFRESH_TOKEN")
    user_agent = _env("REDDIT_USER_AGENT") or USER_AGENT_DEFAULT

    if not (client_id and client_secret and refresh_token):
        raise RuntimeError("Set REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET, REDDIT_REFRESH_TOKEN in environment")

    cache = _load_cache()
    token = cache.get("access_token")
    expires_at = cache.get("expires_at", 0)
    if token and time.time() < expires_at - 30:
        return token

    url = "https://www.reddit.com/api/v1/access_token"
    auth = (client_id, client_secret)
    data = {"grant_type": "refresh_token", "refresh_token": refresh_token}
    headers = {"User-Agent": user_agent}
    r = requests.post(url, auth=auth, data=data, headers=headers, timeout=15)
    r.raise_for_status()
    js = r.json()
    token = js.get("access_token")
    expires_in = int(js.get("expires_in", 3600))
    cache = {"access_token": token, "expires_at": int(time.time()) + expires_in}
    _save_cache(cache)
    return token


if __name__ == "__main__":
    try:
        t = get_access_token()
        print("OK", t[:10] + "...")
    except Exception as e:
        print("ERROR:", e)
        raise
