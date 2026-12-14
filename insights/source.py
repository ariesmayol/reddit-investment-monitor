import os
from pathlib import Path

import praw
from dotenv import load_dotenv


def client():
    load_dotenv(Path(".env"), interpolate=False)
    keys = ("client_id", "client_secret", "user_agent")
    settings = {k: os.getenv("REDDIT_" + k.upper()) for k in keys}
    if not all(settings.values()):
        raise SystemExit("Live mode needs the three REDDIT_ settings in .env.example")
    api = praw.Reddit(**settings, check_for_updates=False)
    if not api.read_only:
        raise SystemExit("Only read-only clients are supported")
    return api
