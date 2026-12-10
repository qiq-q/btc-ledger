#!/usr/bin/env python3
"""Complete BTC block ledger — incremental, resumable sync.

Builds a ledger of every Bitcoin block since genesis (height, hash, time,
tx count, size, weight, difficulty, miner reward estimate) into SQLite +
CSV export. Full history is ~900k blocks, so sync is checkpointed: run it
repeatedly and it resumes where it left off; re-runs only fetch new blocks.

Data source: Blockstream Esplora public API (no key). For bulk history,
point --api at a local Esplora/Electrs instance to avoid rate limits.

Usage:
  python3 main.py sync [--to HEIGHT] [--api URL] [--db ledger.db]
  python3 main.py export [--db ledger.db] [--out ledger.csv]
  python3 main.py status [--db ledger.db]
  python3 main.py selftest   # offline fixture test, no network
"""
import argparse, csv, json, sqlite3, sys, time, urllib.request

API = "https://blockstream.info/api"
SCHEMA = """CREATE TABLE IF NOT EXISTS blocks(
 height INTEGER PRIMARY KEY, hash TEXT, time INTEGER, tx_count INTEGER,
 size INTEGER, weight INTEGER, difficulty REAL, reward_btc REAL)"""

def reward(height):  # subsidy schedule, fees excluded
    halvings = height // 210_000
    return 50 / (2 ** halvings) if halvings < 64 else 0.0

# --- Trading-signal helpers (candle based, no order placement) ---
# A candle is a dict with open/high/low/close. pct_change measures the
# move across the candle; signal() turns it into a plain buy/sell/hold
# hint: buy on a strong green candle, sell on a strong red one, else
# hold. Thresholds are deliberately conservative to avoid whipsawing
# on noise; this is a signal aid, not financial advice.
def pct_change(candle):
    """Percent move from open to close; 0.0 for a degenerate candle."""
    o, c = candle.get("open", 0), candle.get("close", 0)
    return (c - o) / o * 100 if o else 0.0

def signal(candle, buy_pct=2.0, sell_pct=-2.0):
    pct = pct_change(candle)
    if pct >= buy_pct:
        return "buy"
    if pct <= sell_pct:
        return "sell"
    return "hold"

def fetch(api, path, retries=3):
    """GET JSON with bounded retries/backoff so a transient API hiccup
    does not abort a long resumable sync."""
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(api + path, headers={"User-Agent": "btc-ledger/1.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read())
        except Exception as e:  # network/HTTP/JSON errors are all retryable here
            last = e
            if attempt + 1 < retries:
                time.sleep(2 ** attempt)
    raise last

def upsert(db, b):
    db.execute("INSERT OR REPLACE INTO blocks VALUES (?,?,?,?,?,?,?,?)",
        (b["height"], b["id"], b["timestamp"], b["tx_count"], b["size"],
         b["weight"], b.get("difficulty", 0), reward(b["height"])))

def sync(api, db_path, to_height=None, batch=10):
    db = sqlite3.connect(db_path); db.execute(SCHEMA)
    tip = to_height if to_height is not None else int(fetch(api, "/blocks/tip/height"))
    done = db.execute("SELECT COALESCE(MAX(height),-1) FROM blocks").fetchone()[0]
    print(f"tip={tip} already_synced_to={done}")
    h = done + 1
    while h <= tip:
        # Esplora: /blocks/:start_height returns 10 blocks descending
        start = min(h + batch - 1, tip)
        blocks = fetch(api, f"/blocks/{start}")
        for b in sorted(blocks, key=lambda x: x["height"]):
            if b["height"] >= h: upsert(db, b)
        db.commit(); h = start + 1
        print(f"\rsynced to {start}/{tip}", end="", flush=True)
        time.sleep(0.2)  # be polite to the public API
    print("\ndone"); db.close()

def export(db_path, out):
    db = sqlite3.connect(db_path)
    rows = db.execute("SELECT * FROM blocks ORDER BY height")
    with open(out, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["height","hash","time","tx_count","size","weight","difficulty","reward_btc"])
        w.writerows(rows)
    print(f"exported -> {out}")

def status(db_path):
    db = sqlite3.connect(db_path); db.execute(SCHEMA)
    n, lo, hi = db.execute("SELECT COUNT(*),MIN(height),MAX(height) FROM blocks").fetchone()
    print(f"blocks={n} range={lo}..{hi} complete_from_genesis={lo==0 and n==(hi or -1)+1}")

def selftest():
    import tempfile, os
    genesis = {"height":0,"id":"000000000019d6689c085ae165831e934ff763ae46a2a6c172b3f1b60a8ce26f",
               "timestamp":1231006505,"tx_count":1,"size":285,"weight":1140,"difficulty":1}
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "t.db"); db = sqlite3.connect(p); db.execute(SCHEMA)
        upsert(db, genesis); upsert(db, {**genesis,"height":210000,"id":"x"*64})
        db.commit()
        assert reward(0) == 50 and reward(210000) == 25 and reward(840000) == 3.125
        assert signal({"open": 100, "close": 103}) == "buy"   # +3% candle
        assert signal({"open": 100, "close": 97}) == "sell"   # -3% candle
        assert signal({"open": 100, "close": 100.5}) == "hold"
        assert pct_change({"open": 0, "close": 5}) == 0.0
        assert db.execute("SELECT COUNT(*) FROM blocks").fetchone()[0] == 2
        export(p, os.path.join(d,"t.csv")); status(p)
    print("selftest OK")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", nargs="?", default="selftest", choices=["sync","export","status","selftest"])
    ap.add_argument("--api", default=API); ap.add_argument("--db", default="ledger.db")
    ap.add_argument("--to", type=int); ap.add_argument("--out", default="ledger.csv")
    a = ap.parse_args()
    {"sync": lambda: sync(a.api, a.db, a.to), "export": lambda: export(a.db, a.out),
     "status": lambda: status(a.db), "selftest": selftest}[a.cmd]()
