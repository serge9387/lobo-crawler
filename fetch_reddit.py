#!/usr/bin/env python3
import os
import json
import time
from pathlib import Path

try:
    import requests
except Exception:
    raise SystemExit("missing Python dependency: pip install requests")

from token_manager import get_access_token

SCRIPTS_DIR = Path(__file__).resolve().parent
AGENT_ROOT = Path(__file__).resolve().parents[2]
STATE_DIR = AGENT_ROOT / "state"
DATA_DIR = AGENT_ROOT / "data"
STATE_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR.mkdir(parents=True, exist_ok=True)
STATE_FILE = STATE_DIR / "reddit_state.json"
OUTBOX = DATA_DIR / "reddit_new.jsonl"
CONFIG_FILE = SCRIPTS_DIR / "config.json"


def load_config():
    if not CONFIG_FILE.exists():
        raise RuntimeError(f"missing config: {CONFIG_FILE}")
    return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))


def load_state():
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def save_state(state):
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")


def append_outbox(items):
    with open(OUTBOX, "a", encoding="utf-8") as f:
        for it in items:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")


def fetch_new(subreddit, token, last_seen=None, limit=50):
    headers = {"Authorization": f"bearer {token}", "User-Agent": os.environ.get("REDDIT_USER_AGENT", "linux:lobo-tech.reddit:v1.0 (by /u/youruser)")}
    url = f"https://oauth.reddit.com/r/{subreddit}/new?limit={limit}"
    r = requests.get(url, headers=headers, timeout=20)
    r.raise_for_status()
    data = r.json()
    children = data.get('data', {}).get('children', [])
    new = []
    for child in children:
        d = child.get('data', {})
        fullname = d.get('name')
        if fullname == last_seen:
            break
        new.append({
            'fullname': fullname,
            'subreddit': subreddit,
            'id': d.get('id'),
            'title': d.get('title'),
            'author': d.get('author'),
            'created_utc': d.get('created_utc'),
            'url': d.get('url'),
            'selftext': d.get('selftext','')
        })
    # returned list is newest-first (Reddit), reverse to oldest-first
    return list(reversed(new)), (children[0]['data']['name'] if children else last_seen)


def main():
    cfg = load_config()
    subs = cfg.get('subreddits', [])
    limit = cfg.get('limit', 50)
    state = load_state()
    token = get_access_token()
    total = 0
    for sub in subs:
        last = state.get(sub)
        try:
            items, new_last = fetch_new(sub, token, last_seen=last, limit=limit)
        except Exception as e:
            print(f"error fetching {sub}: {e}")
            time.sleep(2)
            continue
        if items:
            append_outbox(items)
            state[sub] = new_last
            total += len(items)
        time.sleep(1.0)
    save_state(state)
    print(f"done: fetched {total} new items")


if __name__ == '__main__':
    main()
