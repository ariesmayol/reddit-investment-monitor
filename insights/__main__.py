import argparse
import os
from pathlib import Path

from .demo import fixture
from .digest import render
from .market import FUNDS, OUT, collect_market
from .quotes import collect_quotes


def main():
    parser = argparse.ArgumentParser(
        description="Build a static investment research dashboard"
    )
    parser.add_argument("mode", choices=("demo", "live"), nargs="?", default="demo")
    args = parser.parse_args()
    if args.mode == "demo":
        render(fixture(), Path("build/demo"), True)
        print("Open build/demo/index.html")
        return
    os.umask(0o077)
    if os.environ.get("GITHUB_ACTIONS") and os.environ.get("PRIVATE_RUN") != "true":
        parser.error("Use the live workflow in a private repository.")
    stamp, scope, rows = collect_market()
    quotes, indices = collect_quotes(rows)
    render((stamp, scope, rows, quotes, indices, FUNDS), OUT, False)
    print("Open build/live/index.html")


if __name__ == "__main__":
    main()
