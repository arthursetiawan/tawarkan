# Data — TawarKan (synthetic only)

All datasets here are **generated for portfolio / EDA**. They do not contain real user offers or employer data.

## Files

| Path | Description |
|------|-------------|
| `synthetic/bid_outcomes.csv` | One row per offer round in simulated negotiations (buyer/seller amounts, outcome, listing context). |
| `synthetic/negotiations.csv` | One row per negotiation (final outcome, round count, listing attributes). |

## Schema (bid_outcomes)

- `negotiation_id` — UUID
- `round` — 1-based index
- `side` — `buyer` \| `seller`
- `amount_idr` — offer amount (IDR)
- `offer_ratio` — `amount_idr / ask_price`
- `seller_action` — empty on buyer rows; `accept` \| `counter` \| `walk_away` on seller response rows
- `category`, `condition`, `ask_price_idr` — listing context

## Regenerate

Requires Python 3.10+ (stdlib only):

```bash
python3 scripts/generate_bid_log.py
python3 scripts/eda_acceptance.py
```

Commit updated CSVs and `reports/eda_summary.md` when you change the simulator or generation parameters.

## Privacy

No PACCAR or proprietary marketplace exports. Parameters mirror the **client-side seller simulator** in `src/lib/bargain.ts` so EDA and the demo stay aligned.