Reddit collector (skeleton)

Files
- token_manager.py  -> handles refresh_token -> access_token (cached)
- fetch_reddit.py    -> main collector: reads config.json, fetches /r/<sub>/new, appends new items to data/reddit_new.jsonl, updates state/reddit_state.json
- config.json       -> list of subreddits and limit

Quick setup
1) pip install requests
2) Create Reddit web app (client_id/client_secret) and get a refresh_token (see instructions in main chat). Keep client_secret and refresh_token private.
3) Export env vars for cron or wrapper:
   export REDDIT_CLIENT_ID=... \
          REDDIT_CLIENT_SECRET=... \
          REDDIT_REFRESH_TOKEN=... \
          REDDIT_USER_AGENT="linux:lobo-tech.reddit:v1.0 (by /u/YOUR_USER)"

Run dry-run locally
- cd ~/.openclaw/agents/lobo-tech/scripts/reddit_collector
- env REDDIT_CLIENT_ID=... REDDIT_CLIENT_SECRET=... REDDIT_REFRESH_TOKEN=... REDDIT_USER_AGENT="..." python3 fetch_reddit.py

Cron example (run nightly at 23:30)
SHELL=/bin/bash
30 23 * * * cd /home/sergio/.openclaw/agents/lobo-tech/scripts/reddit_collector && \
  /usr/bin/env REDDIT_CLIENT_ID=... REDDIT_CLIENT_SECRET=... REDDIT_REFRESH_TOKEN=... REDDIT_USER_AGENT="..." /usr/bin/python3 fetch_reddit.py >> /home/sergio/.openclaw/agents/lobo-tech/logs/reddit_collector.log 2>&1

Notes
- Store secrets with file perms 600 or use a secrets manager.
- Keep one checkpoint per subreddit in state/reddit_state.json.
- When you want, I can add integration to Supabase/Tavily/YouTube/TikTok and a formatter that creates the daily digest message.
