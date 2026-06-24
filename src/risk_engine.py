from __future__ import annotations

import csv
import json
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


HIGH_RISK_TAGS = {
    "mixer_exposure": 35,
    "sanctions_exposure": 45,
    "scam_exposure": 30,
    "high_value_unknown": 20,
    "unknown_counterparty": 10,
    "cross_chain_bridge": 8,
    "defi_router": 5,
}


@dataclass(frozen=True)
class Transaction:
    tx_hash: str
    timestamp: str
    wallet: str
    wallet_persona: str
    direction: str
    counterparty: str
    asset: str
    amount_usd: float
    counterparty_label: str
    risk_tag: str
    control_note: str


def load_transactions(path: str | Path) -> list[Transaction]:
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        return [
            Transaction(
                tx_hash=row["tx_hash"],
                timestamp=row["timestamp"],
                wallet=row["wallet"],
                wallet_persona=row.get("wallet_persona", "Unclassified wallet"),
                direction=row["direction"],
                counterparty=row["counterparty"],
                asset=row["asset"],
                amount_usd=float(row["amount_usd"]),
                counterparty_label=row["counterparty_label"],
                risk_tag=row["risk_tag"],
                control_note=row.get("control_note", ""),
            )
            for row in reader
        ]


def filter_wallet(transactions: Iterable[Transaction], wallet: str) -> list[Transaction]:
    wallet_normalized = wallet.lower()
    return [tx for tx in transactions if tx.wallet.lower() == wallet_normalized]


def score_wallet(transactions: Iterable[Transaction]) -> dict[str, object]:
    wallet_txs = list(transactions)
    total_value = sum(tx.amount_usd for tx in wallet_txs)
    high_risk_hits = [tx for tx in wallet_txs if tx.risk_tag in HIGH_RISK_TAGS]
    tag_counts = Counter(tx.risk_tag for tx in high_risk_hits)
    counterparty_value: dict[str, float] = defaultdict(float)

    for tx in wallet_txs:
        counterparty_value[tx.counterparty] += tx.amount_usd

    top_counterparty_value = max(counterparty_value.values(), default=0.0)
    concentration_ratio = top_counterparty_value / total_value if total_value else 0.0

    value_component = min(int(total_value / 2_000), 20)
    activity_component = min(len(wallet_txs) * 2, 15)
    concentration_component = int(concentration_ratio * 20)
    typology_component = sum(HIGH_RISK_TAGS[tag] * count for tag, count in tag_counts.items())
    score = value_component + activity_component + concentration_component + typology_component
    score = min(score, 100)

    if score >= 70:
        rating = "High"
    elif score >= 40:
        rating = "Medium"
    else:
        rating = "Low"

    persona = wallet_txs[0].wallet_persona if wallet_txs else "No transactions found"
    timeline = sorted(
        [
            {
                "timestamp": tx.timestamp,
                "direction": tx.direction,
                "counterparty": tx.counterparty,
                "amount_usd": round(tx.amount_usd, 2),
                "risk_tag": tx.risk_tag,
            }
            for tx in wallet_txs
        ],
        key=lambda item: item["timestamp"],
    )

    return {
        "wallet_persona": persona,
        "transaction_count": len(wallet_txs),
        "total_value_usd": round(total_value, 2),
        "risk_score": score,
        "risk_rating": rating,
        "score_breakdown": {
            "value": value_component,
            "activity": activity_component,
            "concentration": concentration_component,
            "typology": min(typology_component, 100),
        },
        "high_risk_hit_count": len(high_risk_hits),
        "risk_tags": dict(tag_counts),
        "counterparty_concentration": round(concentration_ratio, 3),
        "top_counterparties": sorted(
            ((cp, round(value, 2)) for cp, value in counterparty_value.items()),
            key=lambda item: item[1],
            reverse=True,
        )[:5],
        "timeline": timeline,
    }


def format_summary(summary: dict[str, object]) -> str:
    lines = [
        f"Wallet persona: {summary['wallet_persona']}",
        f"Risk rating: {summary['risk_rating']} ({summary['risk_score']}/100)",
        f"Transactions reviewed: {summary['transaction_count']}",
        f"Total value reviewed: USD {summary['total_value_usd']:,.2f}",
        f"High-risk hits: {summary['high_risk_hit_count']}",
        f"Counterparty concentration: {summary['counterparty_concentration']:.1%}",
        f"Score breakdown: {json.dumps(summary['score_breakdown'], sort_keys=True)}",
        "Top counterparties:",
    ]
    for counterparty, value in summary["top_counterparties"]:
        lines.append(f"- {counterparty}: USD {value:,.2f}")
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print("Usage: python src/risk_engine.py data/sample_transactions.csv 0xAlpha")
        return 1
    transactions = load_transactions(argv[1])
    wallet_txs = filter_wallet(transactions, argv[2])
    print(format_summary(score_wallet(wallet_txs)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
