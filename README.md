# bookfade

**Live: https://aditya2375.github.io/bookfade/**

Replay of a real Binance.US BTCUSDT order book session (80 s recording, 157 half-second frames). The book is rebuilt from the `btcusdt@depth@100ms` diff stream plus a REST depth snapshot, following Binance's documented procedure, and drawn as a heat map (time across, price up; cyan bids, amber asks) with a depth ladder at the playhead.

## Keeping the book honest
`pipeline/book.py`: buffer diffs, take a snapshot, drop updates with `u <= lastUpdateId`, apply the first update with `U <= lastUpdateId+1 <= u`, then require `U == previous u + 1`. A gap discards the book and resyncs from a new snapshot. `tests/test_book.py` covers dropped, bridging, gap-after-snapshot, gap-between-events, zero-size removal and contiguous updates.

The shipped session (80 s, 646 updates) had 0 gaps and 0 resyncs, so the gap path is verified by unit tests, not by this recording.

## Data source note
Binance's global endpoints return HTTP 451 from the build environment, so this uses Binance.US (thinner book). Prices are bucketed to 5 dollars around the start price. A sample, not a market study.

Re-record: `python3 pipeline/record.py 80` (needs `websockets`). Static site in `docs/`. Not investment advice. MIT OR Apache-2.0.
