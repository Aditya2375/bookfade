"""Local order book kept from Binance diff-depth events, following Binance's documented procedure:
  1. buffer diff events, 2. take a REST snapshot (lastUpdateId), 3. drop events with u <= lastUpdateId,
  4. the first applied event must satisfy U <= lastUpdateId+1 <= u, 5. every next event must have U == previous u + 1;
  otherwise there is a gap and the book is discarded and rebuilt (resync). A level with quantity 0 is removed."""
class Book:
    def __init__(self):
        self.bids, self.asks, self.last_u, self.synced = {}, {}, None, False
        self.gaps = 0; self.resyncs = 0; self.dropped = 0
    def load_snapshot(self, snap):
        self.bids = {float(p): float(q) for p, q in snap["bids"] if float(q) > 0}
        self.asks = {float(p): float(q) for p, q in snap["asks"] if float(q) > 0}
        self.snap_id = snap["lastUpdateId"]; self.last_u = None; self.synced = True
    def _apply(self, ev):
        for side, key in ((self.bids, "b"), (self.asks, "a")):
            for p, q in ev[key]:
                p, q = float(p), float(q)
                if q == 0: side.pop(p, None)
                else: side[p] = q
    def feed(self, ev):
        """-> 'applied' | 'dropped' | 'gap'"""
        if not self.synced: return "gap"
        if self.last_u is None:                       # first event after the snapshot
            if ev["u"] <= self.snap_id: self.dropped += 1; return "dropped"
            if not (ev["U"] <= self.snap_id + 1 <= ev["u"]): self.gaps += 1; self.synced = False; return "gap"
        else:
            if ev["u"] <= self.last_u: self.dropped += 1; return "dropped"
            if ev["U"] != self.last_u + 1: self.gaps += 1; self.synced = False; return "gap"
        self._apply(ev); self.last_u = ev["u"]; return "applied"
    def mid(self):
        return (max(self.bids) + min(self.asks)) / 2 if self.bids and self.asks else None
