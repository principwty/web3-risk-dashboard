from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from risk_engine import filter_wallet, load_transactions, score_wallet


DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "sample_transactions.csv"


def test_alpha_scores_high_due_to_red_flags():
    transactions = load_transactions(DATA_PATH)
    summary = score_wallet(filter_wallet(transactions, "0xHighRisk"))

    assert summary["risk_rating"] == "High"
    assert summary["high_risk_hit_count"] == 5
    assert "mixer_exposure" in summary["risk_tags"]
    assert summary["score_breakdown"]["typology"] > summary["score_breakdown"]["activity"]


def test_low_risk_wallet_scores_lower_than_high_risk_wallet():
    transactions = load_transactions(DATA_PATH)
    high = score_wallet(filter_wallet(transactions, "0xHighRisk"))
    low = score_wallet(filter_wallet(transactions, "0xLowRisk"))

    assert low["risk_score"] < high["risk_score"]
    assert low["risk_rating"] in {"Low", "Medium"}
    assert low["transaction_count"] == 5
