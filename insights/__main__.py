import argparse
import os
from pathlib import Path

from .demo import fixture
from .digest import render, public_page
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
        output = Path("build/demo")
        (output / "index.html").replace(output / "sandbox.html")
        (output / "index.html").write_text(public_page(), encoding="utf-8")
        (output / "zh.html").write_text(public_page(zh=True), encoding="utf-8")
        (output / "ja.html").write_text(public_page(ja=True), encoding="utf-8")
        print("Open build/demo/index.html or build/demo/sandbox.html for the offline demo")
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
