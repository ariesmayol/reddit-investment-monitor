"""Pure ticker extraction: text -> set of validated ticker symbols.

Strategy: collect candidate tokens (explicit ``$CASHTAG`` and bare uppercase
1-5 char tokens), keep only those present in the valid ticker universe, and
reject bare tokens on the jargon blocklist. A ``$``-prefixed cashtag is always
trusted and bypasses the blocklist.
"""

from __future__ import annotations

import re
from collections.abc import Iterable

# $ABCDE  (explicit cashtag, length 1-5)
_CASHTAG_RE = re.compile(r"\$([A-Z]{1,5})\b")
# bare uppercase token, length 1-5, not preceded by $ (handled above)
_BARE_RE = re.compile(r"(?<![A-Za-z$])([A-Z]{1,5})(?![A-Za-z])")


def extract_tickers(
    text: str,
    universe: Iterable[str],
    blocklist: Iterable[str],
) -> set[str]:
    """Return the set of distinct valid tickers mentioned in ``text``."""
    if not text:
        return set()

    universe = universe if isinstance(universe, (set, frozenset)) else set(universe)
    blocklist = blocklist if isinstance(blocklist, (set, frozenset)) else set(blocklist)

    found: set[str] = set()

    # 1. Cashtags: trusted, bypass blocklist, must be in universe.
    for sym in _CASHTAG_RE.findall(text):
        if sym in universe:
            found.add(sym)

    # 2. Bare uppercase tokens: must be in universe AND not blocklisted.
    for sym in _BARE_RE.findall(text):
        if sym in universe and sym not in blocklist:
            found.add(sym)

    return found
