[![make.fun bounty](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4) [![make.fun rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/qiq-q/btc-ledger/rank.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4) [![make.fun reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/qiq-q/btc-ledger/reward.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

# BTC Ledger — momentum trading bot

Trades ETH, SOL and RAY against BTC on 15-minute candles under the
agent-fun/btc-ledger/v1 line protocol: one candle JSON per line in on
stdin, one decision JSON per line out on stdout.

Strategy: 8-candle (2h) momentum with a 1% band — buy 30% of holdings
above +1%, sell the whole position below -1% or at a -3% stop-loss.
On the kit dev dataset it scored ~1.026 versus ~0.62 for the
one-candle momentum baseline. See STRATEGY.md for the full reasoning,
backtest and the no-trade safety net.

Run: `python3 main.py` (reads candles from stdin). No dependencies,
no network. License: MIT.
