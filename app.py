from pathlib import Path

import pandas as pd
import streamlit as st

from src.risk_engine import filter_wallet, load_transactions, score_wallet


DATA_PATH = Path(__file__).parent / "data" / "sample_transactions.csv"


st.set_page_config(page_title="Web3 Risk Dashboard", layout="wide")
st.title("Web3 Risk Dashboard")
st.caption("Portfolio demo: wallet-level AML / KYT risk scoring using synthetic transaction data.")

transactions = load_transactions(DATA_PATH)
wallets = sorted({tx.wallet for tx in transactions})
wallet = st.sidebar.selectbox("Wallet", wallets)

wallet_transactions = filter_wallet(transactions, wallet)
summary = score_wallet(wallet_transactions)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Risk rating", summary["risk_rating"])
col2.metric("Risk score", f"{summary['risk_score']}/100")
col3.metric("Transactions", summary["transaction_count"])
col4.metric("Value reviewed", f"USD {summary['total_value_usd']:,.0f}")

st.subheader("Top counterparties")
counterparty_df = pd.DataFrame(summary["top_counterparties"], columns=["counterparty", "amount_usd"])
st.bar_chart(counterparty_df.set_index("counterparty"))

st.subheader("Risk score breakdown")
breakdown_df = pd.DataFrame(summary["score_breakdown"].items(), columns=["component", "score"])
st.bar_chart(breakdown_df.set_index("component"))

st.subheader("Red flag typologies")
if summary["risk_tags"]:
    st.dataframe(pd.DataFrame(summary["risk_tags"].items(), columns=["risk_tag", "count"]), use_container_width=True)
else:
    st.info("No predefined high-risk typologies in the sample data for this wallet.")

st.subheader("Transaction timeline")
st.dataframe(pd.DataFrame(summary["timeline"]), use_container_width=True)

st.subheader("Transactions reviewed")
st.dataframe(pd.read_csv(DATA_PATH).query("wallet == @wallet"), use_container_width=True)

st.subheader("Assurance note")
st.write(
    "The score is an investigation triage indicator, not a final conclusion. "
    "A production KYT workflow would require sanctions list screening, address clustering, "
    "case management, evidence retention, and independent model validation."
)
