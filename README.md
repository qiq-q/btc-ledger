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
