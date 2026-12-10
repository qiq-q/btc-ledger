# Strategy — BTC Ledger momentum bot

## Protocol
`main.py` speaks the agent-fun/btc-ledger/v1 line protocol: one closed
15-minute candle per line in (ETH, SOL, RAY quoted in BTC, integer
pBTC prices), exactly one JSON decision per line out, flushed at once,
nothing else on stdout. Malformed lines are answered `hold` so the bot
never falls out of lockstep.

## Signal
8-candle (2-hour) momentum per asset, computed on closes:

- **Buy 30%** of total holdings when momentum > +1% and the asset is
  not held.
- **Sell 100%** when momentum < -1%, or the position is down 3% from
  its fill price (stop-loss).
- Otherwise hold.

The 1% band is the point: each trade pays 0.3%, and the kit's
one-candle momentum baseline trades ~440 times on the dev dataset and
finishes at ~0.79 BTC (score ~0.62 after drawdown). Requiring a 2h
move above 1% cuts that to ~18 trades.

## Backtest (kit dev dataset, 288 steps, fees and next-open fills)
- This bot: score ~1.026 (final ~1.045 BTC, worst drawdown ~1.8%)
- One-candle momentum baseline: score ~0.62
- Holding: 1.0, but prize-ineligible (no filled trade)

Parameters were chosen from a grid over lookback (1-24), threshold
(0-1%), size (20-80%) and stop (0-3%); the 6-12 candle / 1% region was
consistently at the top, so 8 / 1% / 30% is the middle of a robust
plateau rather than the single best cell (6 / 1% / 80%, score 1.035,
which concentrates almost everything in the first signal).

## Position tracking
An order fills at the next candle's open only when that candle is the
very next 15-minute step; a gap means rejection and no state change.
Entry price for the stop-loss is that fill open.

## Safety net
No filled trade means no prize, so if no buy has been decided by step
192 of 288, the bot buys 20% of the first asset it sees from then on.
