"""Record a live Binance.US BTCUSDT depth session -> docs/data/session.json. usage: record.py SECONDS"""
import asyncio, json, sys, time, urllib.request, websockets
from datetime import datetime, timezone
from pathlib import Path
from book import Book
SYM = "BTCUSDT"; STEP = 5.0; HALF = 40; DT = 0.5
OUT = Path(__file__).resolve().parents[1] / "docs" / "data" / "session.json"
def snapshot():
    return json.load(urllib.request.urlopen(urllib.request.Request(f"https://api.binance.us/api/v3/depth?symbol={SYM}&limit=1000", headers={"User-Agent": "Mozilla/5.0"}), timeout=20))
async def main(secs):
    book = Book(); frames = []; log = []; base = None; t0 = time.time(); next_s = t0 + 2; events = 0
    async with websockets.connect(f"wss://stream.binance.us:9443/ws/{SYM.lower()}@depth@100ms", open_timeout=15) as ws:
        buf = []
        async def resync(reason):
            nonlocal buf; book.resyncs += 1 if book.last_u is not None or reason else 0
            snap = await asyncio.get_event_loop().run_in_executor(None, snapshot); book.load_snapshot(snap)
            log.append({"t": round(time.time() - t0, 2), "what": reason, "snapshot_id": snap["lastUpdateId"]})
            for e in buf:
                book.feed(e)
            buf = []
        # step 1: buffer a moment, then snapshot (events arriving during the REST call are bridged)
        buf.append(json.loads(await ws.recv())); await resync("initial snapshot"); book.resyncs = 0
        while time.time() - t0 < secs:
            ev = json.loads(await asyncio.wait_for(ws.recv(), 10)); events += 1
            r = book.feed(ev)
            if r == "gap": buf = [ev]; await resync(f"gap before update {ev['U']}")
            m = book.mid()
            if m and time.time() >= next_s:
                next_s += DT
                if base is None: base = round(m / STEP) * STEP
                lo = base - HALF * STEP
                bid = [0.0] * (2 * HALF); ask = [0.0] * (2 * HALF)
                for p, q in book.bids.items():
                    k = int((p - lo) // STEP)
                    if 0 <= k < 2 * HALF: bid[k] += q
                for p, q in book.asks.items():
                    k = int((p - lo) // STEP)
                    if 0 <= k < 2 * HALF: ask[k] += q
                frames.append({"t": round(time.time() - t0, 2), "mid": round(m, 2), "u": book.last_u, "bid": [round(x, 3) for x in bid], "ask": [round(x, 3) for x in ask],
                               "bb": max(book.bids), "ba": min(book.asks)})
    OUT.write_text(json.dumps({"venue": "Binance.US spot", "symbol": SYM, "stream": f"{SYM.lower()}@depth@100ms", "rest": "GET /api/v3/depth?limit=1000", "step": STEP, "base": base, "half": HALF,
        "started": datetime.fromtimestamp(t0, timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"), "events": events, "gaps": book.gaps, "dropped": book.dropped, "resyncs": book.resyncs, "log": log, "frames": frames}, separators=(",", ":")))
    print(len(frames), "frames; events", events, "gaps", book.gaps, "resyncs", book.resyncs, "dropped", book.dropped)
asyncio.run(main(float(sys.argv[1])))
