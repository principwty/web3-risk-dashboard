from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request
from pathlib import Path


ETHERSCAN_URL = "https://api.etherscan.io/v2/api"


def build_txlist_url(address: str, api_key: str, chain_id: str = "1") -> str:
    params = {
        "chainid": chain_id,
        "module": "account",
        "action": "txlist",
        "address": address,
        "startblock": 0,
        "endblock": 99999999,
        "page": 1,
        "offset": 100,
        "sort": "desc",
        "apikey": api_key,
    }
    return f"{ETHERSCAN_URL}?{urllib.parse.urlencode(params)}"


def fetch_normal_transactions(address: str, output_path: str | Path) -> Path:
    api_key = os.getenv("ETHERSCAN_API_KEY")
    if not api_key:
        raise RuntimeError("ETHERSCAN_API_KEY is not set. Use sample CSV data or create .env from .env.example.")

    chain_id = os.getenv("ETHERSCAN_CHAIN_ID", "1")
    url = build_txlist_url(address, api_key, chain_id)
    with urllib.request.urlopen(url, timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))

    output = Path(output_path)
    output.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return output


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 3:
        raise SystemExit("Usage: python src/etherscan_client.py <address> <output.json>")
    print(fetch_normal_transactions(sys.argv[1], sys.argv[2]))

