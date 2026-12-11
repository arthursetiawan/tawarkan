#!/usr/bin/env python3
"""Generate synthetic bid/outcome logs aligned with src/lib/bargain.ts seller rules."""

from __future__ import annotations

import csv
import random
import uuid
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "data" / "synthetic"

CATEGORIES = ("ponsel", "audio", "tablet", "wearable")
CONDITIONS = ("baru", "bekas")

# Ask price bands (IDR) loosely matching seed listings
ASK_RANGES: dict[str, tuple[int, int]] = {
    "ponsel": (8_000_000, 22_000_000),
    "audio": (1_500_000, 8_000_000),
    "tablet": (4_000_000, 15_000_000),
    "wearable": (2_000_000, 12_000_000),
}

RNG = random.Random(42)
N_NEGOTIATIONS = 4_000
MAX_ROUNDS = 6


def round_50k(x: float) -> int:
    return int(round(x / 50_000) * 50_000)


def simulate_seller(ask: int, buyer_amount: int) -> tuple[str, int]:
    """Mirror simulateSellerResponse in bargain.ts."""
    floor = round(ask * 0.86)
    sweet = round(ask * 0.95)

    if buyer_amount >= sweet:
        return "accept", buyer_amount

    if buyer_amount < floor:
        return "walk_away", ask

    gap = ask - buyer_amount
    counter = min(ask - 25_000, round(buyer_amount + gap * 0.55))
    rounded = round_50k(counter)
    seller_amount = max(buyer_amount + 50_000, min(ask, rounded))
    return "counter", seller_amount


def initial_buyer_offer(ask: int) -> int:
    ratio = RNG.uniform(0.78, 0.94)
    return round_50k(ask * ratio)


def re_counter_offer(low: int, high: int, strategy: str) -> int:
    gap = high - low
    if strategy == "random":
        raw = RNG.uniform(low + 50_000, high - 50_000)
    elif strategy == "midpoint":
        raw = low + gap * 0.5
    elif strategy == "eda_suggested":
        # Fraction tuned in eda_acceptance.py (~42% of gap from buyer)
        raw = low + gap * 0.42
    else:
        raw = low + gap * 0.5
    rounded = round_50k(raw)
    return max(low + 50_000, min(high - 50_000, rounded))


@dataclass
class NegotiationResult:
    negotiation_id: str
    category: str
    condition: str
    ask_price: int
    outcome: str
    rounds: int
    agreed_price: int | None
    strategy: str


def run_negotiation() -> tuple[NegotiationResult, list[dict]]:
    neg_id = str(uuid.uuid4())
    category = RNG.choice(CATEGORIES)
    condition = RNG.choice(CONDITIONS)
    lo, hi = ASK_RANGES[category]
    ask = round_50k(RNG.uniform(lo, hi))

    strategy = RNG.choices(
        ["random", "midpoint", "eda_suggested"],
        weights=[0.35, 0.25, 0.40],
    )[0]

    rows: list[dict] = []
    buyer_amount = initial_buyer_offer(ask)
    outcome = "in_progress"
    agreed: int | None = None
    round_idx = 0

    while round_idx < MAX_ROUNDS:
        round_idx += 1
        rows.append(
            {
                "negotiation_id": neg_id,
                "round": round_idx,
                "side": "buyer",
                "amount_idr": buyer_amount,
                "offer_ratio": round(buyer_amount / ask, 4),
                "seller_action": "",
                "category": category,
                "condition": condition,
                "ask_price_idr": ask,
                "buyer_strategy": strategy,
            }
        )

        action, seller_amount = simulate_seller(ask, buyer_amount)
        rows.append(
            {
                "negotiation_id": neg_id,
                "round": round_idx,
                "side": "seller",
                "amount_idr": seller_amount,
                "offer_ratio": round(seller_amount / ask, 4),
                "seller_action": action,
                "category": category,
                "condition": condition,
                "ask_price_idr": ask,
                "buyer_strategy": strategy,
            }
        )

        if action == "accept":
            outcome = "sepakat"
            agreed = seller_amount
            break
        if action == "walk_away":
            outcome = "walk_away"
            break

        buyer_amount = re_counter_offer(buyer_amount, seller_amount, strategy)

    if outcome == "in_progress":
        outcome = "max_rounds"

    meta = NegotiationResult(
        negotiation_id=neg_id,
        category=category,
        condition=condition,
        ask_price=ask,
        outcome=outcome,
        rounds=round_idx,
        agreed_price=agreed,
        strategy=strategy,
    )
    return meta, rows


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    all_rows: list[dict] = []
    negotiations: list[NegotiationResult] = []

    for _ in range(N_NEGOTIATIONS):
        meta, rows = run_negotiation()
        negotiations.append(meta)
        all_rows.extend(rows)

    bid_fields = [
        "negotiation_id",
        "round",
        "side",
        "amount_idr",
        "offer_ratio",
        "seller_action",
        "category",
        "condition",
        "ask_price_idr",
        "buyer_strategy",
    ]

    with (OUT_DIR / "bid_outcomes.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=bid_fields)
        w.writeheader()
        w.writerows(all_rows)

    neg_fields = [
        "negotiation_id",
        "category",
        "condition",
        "ask_price_idr",
        "outcome",
        "rounds",
        "agreed_price_idr",
        "buyer_strategy",
    ]
    with (OUT_DIR / "negotiations.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=neg_fields)
        w.writeheader()
        for n in negotiations:
            w.writerow(
                {
                    "negotiation_id": n.negotiation_id,
                    "category": n.category,
                    "condition": n.condition,
                    "ask_price_idr": n.ask_price,
                    "outcome": n.outcome,
                    "rounds": n.rounds,
                    "agreed_price_idr": n.agreed_price if n.agreed_price else "",
                    "buyer_strategy": n.strategy,
                }
            )

    sepakat = sum(1 for n in negotiations if n.outcome == "sepakat")
    print(
        f"Wrote {len(all_rows)} offer rows, {len(negotiations)} negotiations. "
        f"Sepakat rate: {sepakat / len(negotiations):.1%}"
    )


if __name__ == "__main__":
    main()