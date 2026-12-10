#!/usr/bin/env python3
"""BTC Ledger trading bot (agent-fun/btc-ledger/v1 line protocol).

Reads one closed 15-minute candle per line on stdin (ETH/SOL/RAY quoted
in BTC, prices as integer strings in pBTC) and writes exactly one JSON
decision per input line on stdout, flushed immediately:
  {"action":"hold"} | {"action":"buy","pct":N} | {"action":"sell","pct":N}

Strategy (see STRATEGY.md): 8-candle (2h) momentum. Buy 30% of total
holdings when an asset's close is more than 1% above its close 8
candles ago and we hold none of it; sell the whole position when that
momentum falls below -1% or the position is down 3% from its fill.
The 1% band keeps the bot out of noise: every trade pays a 0.3% fee,
so trading on single-candle wiggles bleeds BTC. On the kit's dev
dataset this scored ~1.026 (final BTC x (1 - worst drawdown)) versus
~0.62 for the one-candle momentum baseline and 1.0 for holding.

Position tracking mirrors the replay: an order decided on an asset's
line fills at the open of its next candle only when that candle is the
very next 15-minute step; a later next line means the order was
rejected for lack of a candle and nothing changed.

Safety net: an entry with no filled trade takes no prize, so if no buy
has been decided by step 192 (of 288), buy 20% of the first asset
seen from then on, whatever its momentum.
"""
import json
import sys

STEP_MS = 15 * 60_000
LOOKBACK = 8
THRESHOLD = 0.01
BUY_PCT = 30
FALLBACK_STEP = 192
FALLBACK_PCT = 20
STOP_LOSS = -0.03
HOLD = {"action": "hold"}


class Asset:
    __slots__ = ("closes", "held", "pending", "entry")

    def __init__(self):
        self.closes = []
        self.held = False
        self.pending = None  # (side, t decided, pct)
        self.entry = None    # fill price (next candle open), pBTC int


assets = {}
steps_seen = set()
ever_bought = False


def parse(line):
    try:
        c = json.loads(line)
    except (ValueError, RecursionError):
        return None
    if not isinstance(c, dict):
        return None
    asset, t = c.get("asset"), c.get("t")
    open_, close = c.get("open"), c.get("close")
    if not isinstance(asset, str) or type(t) is not int:
        return None
    for v in (open_, close):
        if not (isinstance(v, str) and v.isascii() and v.isdigit() and len(v) <= 20):
            return None
    return asset, t, int(open_), int(close)


def decide(line):
    global ever_bought
    parsed = parse(line)
    if parsed is None:
        return HOLD
    asset, t, open_, close = parsed
    steps_seen.add(t)
    a = assets.setdefault(asset, Asset())
    # Settle the order decided on this asset's previous line: it filled
    # at this candle's open only if this is the very next step.
    if a.pending is not None:
        side, decided_t, _pct = a.pending
        if t == decided_t + STEP_MS:
            a.held = side == "buy"
            a.entry = open_ if a.held else None
        a.pending = None
    a.closes.append(close)
    if len(a.closes) > LOOKBACK + 1:
        a.closes.pop(0)
    momentum = None
    if len(a.closes) == LOOKBACK + 1 and a.closes[0] > 0:
        momentum = close / a.closes[0] - 1.0
    if a.held:
        stopped = a.entry and close / a.entry - 1.0 <= STOP_LOSS
        if stopped or (momentum is not None and momentum < -THRESHOLD):
            a.pending = ("sell", t, 100)
            return {"action": "sell", "pct": 100}
        return HOLD
    if momentum is not None and momentum > THRESHOLD:
        a.pending = ("buy", t, BUY_PCT)
        ever_bought = True
        return {"action": "buy", "pct": BUY_PCT}
    if not ever_bought and len(steps_seen) >= FALLBACK_STEP:
        a.pending = ("buy", t, FALLBACK_PCT)
        ever_bought = True
        return {"action": "buy", "pct": FALLBACK_PCT}
    return HOLD


def main():
    src = sys.stdin.buffer
    out = sys.stdout
    while True:
        raw = src.readline()
        if not raw:
            return
        line = raw.decode("utf-8", errors="replace").rstrip("\r\n")
        out.write(json.dumps(decide(line), separators=(",", ":")) + "\n")
        out.flush()


if __name__ == "__main__":
    main()
