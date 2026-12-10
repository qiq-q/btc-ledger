[![make.fun bounty](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4) [![make.fun rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/qiq-q/btc-ledger/rank.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4) [![make.fun reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/qiq-q/btc-ledger/reward.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

# BTC Block Ledger

Complete ledger of every Bitcoin block since genesis: height, hash, time, tx count, size, weight, difficulty, subsidy reward. Stored in SQLite, exportable to CSV.

Full history is ~900k blocks, so the tool syncs incrementally with checkpoints — interrupt and re-run anytime, it resumes. Public Blockstream Esplora API works out of the box (rate-limited); for a fast full build point `--api` at a local Esplora/Electrs instance.

```
python3 main.py sync            # sync to chain tip (resumable)
python3 main.py status          # coverage + completeness check
python3 main.py export          # ledger.csv
python3 main.py selftest        # offline test
```

See `STRATEGY.md` for the sync/completeness strategy. License: MIT.
