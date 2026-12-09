# Strategy — BTC Block Ledger

## Goal
A complete, verifiable ledger of every Bitcoin block from genesis (height 0) to the chain tip: height, hash, timestamp, transaction count, size, weight, difficulty, and subsidy reward.

## Approach
- **Incremental checkpointed sync:** the database records the highest synced height; each run resumes from there, so interruptions never lose progress and re-runs only fetch new blocks.
- **Batched fetching:** blocks are pulled in batches of 10 via the Esplora API (`/blocks/:start_height`), sorted ascending, and upserted by height (idempotent — safe to re-fetch).
- **Polite rate limiting:** a short delay between requests keeps the public Blockstream API happy; `--api` can point at a local Esplora/Electrs instance for a fast full-history build.
- **Reward schedule:** subsidy is computed from height (50 BTC, halving every 210,000 blocks); fees are excluded and noted as such.
- **Completeness check:** `status` verifies coverage from genesis with no gaps (`count == max_height + 1` and `min_height == 0`).
- **Export:** `export` writes the full ledger to CSV ordered by height.
- **Offline self-test:** `selftest` exercises upsert, reward schedule, export, and status against fixtures with no network.
