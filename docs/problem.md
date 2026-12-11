# Problem brief — TawarKan

## Customer

- **Buyer:** Indonesian shoppers hunting phones and gadgets on secondary marketplaces who expect to *tawar* (haggle) but hate opaque “DM for price” threads.
- **Seller:** Individual resellers who want serious buyers without endless lowball chats.

## Pain

1. **Unstructured haggling** — offers scatter across chat; neither side knows if a number is “fair” or a waste of time.
2. **Trust gap** — without a visible offer history, buyers suspect hidden defects; sellers suspect flakers.
3. **Slow close** — too many rounds because neither side has a credible anchor between first counter and ask.

## Success metric (north star)

**Bid acceptance rate** — share of negotiations that end in **Sepakat** (agreed deal) within a bounded number of rounds, without the buyer accepting full ask on the first click.

Supporting signals (synthetic / product analytics later):

| Signal | Why it matters |
|--------|----------------|
| Offers per listing | Engagement depth |
| Counter depth | Friction in the loop |
| Time-to-agree | UX latency |
| Re-counter use | Whether guidance helps close |

## Hypothesis (iter 2)

Buyers who re-counter in the **middle band** between their last offer and the seller’s counter (not at the edges) see higher simulated acceptance in our synthetic log. Surfacing a **suggested re-counter** on that path should nudge users toward numbers that historically close.

## Scope boundary

This repo uses **synthetic bid/outcome data** only (see `data/README.md`). No live marketplace PII, payments, or production negotiation logs.

## Out of scope (MVP)

Payments, shipping, chat, IMEI checks, real multi-user realtime negotiation.