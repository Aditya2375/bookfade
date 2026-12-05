import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))
from book import Book
def ev(U, u, b=(), a=()): return {"U": U, "u": u, "b": [list(map(str, x)) for x in b], "a": [list(map(str, x)) for x in a]}
SNAP = {"lastUpdateId": 100, "bids": [["10", "1"], ["9", "2"]], "asks": [["11", "1"], ["12", "2"]]}
class T(unittest.TestCase):
    def mk(self): b = Book(); b.load_snapshot(SNAP); return b
    def test_old_events_dropped(self):
        b = self.mk(); self.assertEqual(b.feed(ev(90, 100, b=[(10, 5)])), "dropped"); self.assertEqual(b.bids[10.0], 1.0)
    def test_bridge_event_applies(self):
        b = self.mk(); self.assertEqual(b.feed(ev(95, 105, b=[(10, 5)])), "applied"); self.assertEqual(b.bids[10.0], 5.0)
    def test_gap_after_snapshot(self):
        b = self.mk(); self.assertEqual(b.feed(ev(103, 110)), "gap"); self.assertFalse(b.synced); self.assertEqual(b.gaps, 1)
    def test_gap_between_events_forces_resync(self):
        b = self.mk(); b.feed(ev(101, 105)); self.assertEqual(b.feed(ev(107, 110)), "gap"); self.assertFalse(b.synced)
    def test_zero_removes_level(self):
        b = self.mk(); b.feed(ev(101, 102, a=[(11, 0)])); self.assertNotIn(11.0, b.asks)
    def test_contiguous(self):
        b = self.mk(); b.feed(ev(101, 105)); self.assertEqual(b.feed(ev(106, 110, b=[(9, 7)])), "applied"); self.assertEqual(b.bids[9.0], 7.0)
if __name__ == "__main__": unittest.main()
