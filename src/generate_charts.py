from __future__ import annotations

import html
import sys
from pathlib import Path

from risk_engine import filter_wallet, load_transactions, score_wallet


def write_bar_svg(title: str, labels: list[str], values: list[float], output_path: Path, width: int = 820, height: int = 420) -> None:
    max_value = max(values) if values else 1
    chart_left = 210
    chart_top = 70
    bar_height = 34
    gap = 18
    chart_width = width - chart_left - 60
    rows = []
    for index, (label, value) in enumerate(zip(labels, values)):
        y = chart_top + index * (bar_height + gap)
        bar_width = 0 if max_value == 0 else int((value / max_value) * chart_width)
        rows.append(
            f'<text x="20" y="{y + 23}" font-size="14" fill="#1f2937">{html.escape(label)}</text>'
            f'<rect x="{chart_left}" y="{y}" width="{bar_width}" height="{bar_height}" rx="4" fill="#2563eb" />'
            f'<text x="{chart_left + bar_width + 8}" y="{y + 23}" font-size="13" fill="#374151">{value:,.0f}</text>'
        )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">'
        '<rect width="100%" height="100%" fill="#ffffff"/>'
        f'<text x="20" y="36" font-size="22" font-family="Arial" font-weight="700" fill="#111827">{html.escape(title)}</text>'
        f'<g font-family="Arial">{"".join(rows)}</g>'
        '</svg>'
    )
    output_path.write_text(svg, encoding="utf-8")


def generate_wallet_charts(data_path: str | Path, wallet: str, output_dir: str | Path) -> list[Path]:
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    transactions = filter_wallet(load_transactions(data_path), wallet)
    summary = score_wallet(transactions)
    written: list[Path] = []

    breakdown = summary["score_breakdown"]
    path = output / f"{wallet.lower()}-score-breakdown.svg"
    write_bar_svg(f"{wallet} risk score breakdown", list(breakdown.keys()), list(breakdown.values()), path)
    written.append(path)

    counterparties = summary["top_counterparties"]
    path = output / f"{wallet.lower()}-top-counterparties.svg"
    write_bar_svg(
        f"{wallet} top counterparties by USD value",
        [item[0] for item in counterparties],
        [item[1] for item in counterparties],
        path,
    )
    written.append(path)

    return written


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("Usage: python src/generate_charts.py data/sample_transactions.csv 0xHighRisk screenshots")
    for chart in generate_wallet_charts(sys.argv[1], sys.argv[2], sys.argv[3]):
        print(chart)
