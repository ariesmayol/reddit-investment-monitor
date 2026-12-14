"""Validate chart bars separately so an incomplete candle never breaks the report."""

import math


def candles(dates, source, cutoff):
    result = {}
    for i, day in enumerate(dates):
        if day >= cutoff:
            continue
        try:
            o, h, low, c = (
                float(source[k][i]) for k in ("open", "high", "low", "close")
            )
            if not (all(math.isfinite(x) for x in (o, h, low, c)) and 0 < low <= min(o, c) <= max(o, c) <= h):
                continue
            vol = source.get("volume") or []
            volume = max(0, int(vol[i] or 0)) if i < len(vol) else 0
            result[day] = dict(
                time=day.isoformat(), open=o, high=h, low=low, close=c, volume=volume
            )
        except (IndexError, KeyError, ValueError, TypeError, OverflowError):
            continue
    return [result[d] for d in sorted(result)]
