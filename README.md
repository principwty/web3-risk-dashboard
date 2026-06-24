# Web3 Risk Dashboard

An on-chain AML / KYT risk scoring dashboard built for a risk assurance audience. The project converts wallet transaction activity into a concise risk view: transaction volume, top counterparties, red flag typologies, concentration, and an executive-style finding.

## Objective

Demonstrate how a Risk Assurance Associate can assess wallet-level blockchain activity using public-style transaction data and convert technical signals into audit and compliance language.

## Risks covered

- Exposure to high-risk counterparties
- Interaction with mixer, sanctioned, scam, bridge, and unknown labels
- Counterparty concentration
- Unusual transaction value or volume
- Incomplete evidence trail caused by off-chain context limitations

## Controls tested

- Transaction monitoring logic identifies predefined red flag typologies.
- Wallet risk score reflects value, frequency, concentration, and tagged counterparties.
- Output is reproducible from a documented sample dataset.
- Findings disclose limitations and avoid unsupported conclusions.

## Data source

This repository uses `data/sample_transactions.csv`, a synthetic dataset created for portfolio demonstration. It does not contain client, employer, or private wallet data.

## Portfolio upgrade

This version includes three wallet personas:

- `0xLowRisk`: low-risk exchange and merchant style user.
- `0xBridgeHeavy`: medium-risk wallet with bridge, DeFi router, and unknown counterparty exposure.
- `0xHighRisk`: investigation case with mixer, scam, sanctions, bridge, and high-value unknown exposure.

It also includes an optional Etherscan API connector in `src/etherscan_client.py`. The portfolio works without an API key using the reviewed sample CSV.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/risk_engine.py data/sample_transactions.csv 0xHighRisk
python src/generate_charts.py data/sample_transactions.csv 0xHighRisk screenshots
streamlit run app.py
```

## Example finding

For wallet `0xHighRisk`, the sample dataset flags mixer exposure, sanctions-labelled exposure, scam-labelled exposure, bridge usage, high-value unknown counterparty transfer, and concentration in a small number of counterparties. The project treats these as investigation triggers, not final determinations of illicit activity.

## Visual preview

![Risk score breakdown](screenshots/0xhighrisk-score-breakdown.svg)

![Top counterparties](screenshots/0xhighrisk-top-counterparties.svg)

## Limitations

- Sample data is synthetic and intentionally small.
- Address labels are manually assigned for demonstration.
- Real KYT requires richer data, entity clustering, sanctions screening, chain coverage, and case management workflow.
- Optional Etherscan integration retrieves normal transactions only; token transfers and address labels require additional data sources.

## Interview talk track

The project shows how I would move from transaction evidence to a risk conclusion: define typologies, test activity against them, quantify exposure, document limitations, and present a concise management-ready view.
