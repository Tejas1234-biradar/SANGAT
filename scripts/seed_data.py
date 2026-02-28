"""
Seed Script — IBM AML Dataset → Case Store
==========================================
Reads HI-Small_Trans.csv from the IBM AML dataset,
generates synthetic customer profiles for each unique account,
and populates the Case Store via the ingestion service.

Usage:
    python -m scripts.seed_data
    python -m scripts.seed_data --limit 500
    python -m scripts.seed_data --limit 1000 --batch-size 20

Run from project root (SANGAT/) with venv activated.
"""

import sys
import os
import argparse
import pandas as pd
from collections import defaultdict

# Make sure project root is on path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.session import CaseStoreSession
from app.services.ingestion import (
    generate_synthetic_customer,
    normalize_customer,
    normalize_transaction,
    upsert_customer,
    upsert_transaction,
    create_case
)


# -------------------------------------------------------
# Config
# -------------------------------------------------------

CSV_PATH = os.path.join(os.path.dirname(__file__), "HI-Small_Trans.csv")
DEFAULT_LIMIT = 200        # rows to process by default
DEFAULT_BATCH_SIZE = 10    # transactions per case
SOURCE_SYSTEM = "IBM_AML_SEED"


# -------------------------------------------------------
# Helpers
# -------------------------------------------------------

def load_csv(path: str, limit: int) -> pd.DataFrame:
    print(f"\n📂 Loading CSV: {path}")
    df = pd.read_csv(path, nrows=limit)
    print(f"✅ Loaded {len(df)} rows")
    print(f"   Columns: {list(df.columns)}\n")
    return df


def group_by_account(df: pd.DataFrame) -> dict:
    """
    Group transaction rows by source account (customer).
    Returns: { account_number: [row_dict, ...] }
    """
    groups = defaultdict(list)
    for _, row in df.iterrows():
        account = str(row.get("Account", "UNKNOWN"))
        groups[account].append(row.to_dict())
    return groups


def chunk_list(lst: list, size: int) -> list:
    """Split a list into chunks of given size."""
    return [lst[i:i + size] for i in range(0, len(lst), size)]


# -------------------------------------------------------
# Main Seed Logic
# -------------------------------------------------------

def seed(limit: int = DEFAULT_LIMIT, batch_size: int = DEFAULT_BATCH_SIZE):
    print("=" * 55)
    print("  SANGAT — Case Store Seed Script")
    print("=" * 55)

    # 1 — Load CSV
    df = load_csv(CSV_PATH, limit)

    # 2 — Group transactions by account (customer)
    account_groups = group_by_account(df)
    print(f"📊 Unique accounts found: {len(account_groups)}")
    print(f"📦 Batch size (txns per case): {batch_size}\n")

    # 3 — Open DB session
    db = CaseStoreSession()

    total_customers = 0
    total_transactions = 0
    total_cases = 0
    skipped = 0

    try:
        for account_number, raw_transactions in account_groups.items():

            # 4 — Generate synthetic customer for this account
            synthetic = generate_synthetic_customer(account_number)
            customer_data = normalize_customer(synthetic)

            # 5 — Upsert customer
            upsert_customer(db, customer_data)
            total_customers += 1

            # 6 — Normalize all transactions for this account
            normalized_txs = []
            for raw in raw_transactions:
                raw["customer_id"] = account_number
                try:
                    tx_data = normalize_transaction(raw)
                    upsert_transaction(db, tx_data)
                    normalized_txs.append(tx_data["transaction_id"])
                    total_transactions += 1
                except Exception as e:
                    print(f"  ⚠️  Skipped transaction: {e}")
                    skipped += 1
                    continue

            # 7 — Split transactions into batches, one case per batch
            # This simulates realistic case grouping
            batches = chunk_list(normalized_txs, batch_size)
            for batch in batches:
                if not batch:
                    continue
                try:
                    case = create_case(
                        db=db,
                        customer_id=account_number,
                        transaction_ids=batch,
                        source_system=SOURCE_SYSTEM
                    )
                    total_cases += 1
                except Exception as e:
                    print(f"  ⚠️  Skipped case for account {account_number}: {e}")
                    skipped += 1
                    continue

        # 8 — Commit everything
        db.commit()
        print("\n" + "=" * 55)
        print("  ✅ Seed Complete!")
        print("=" * 55)
        print(f"  Customers inserted : {total_customers}")
        print(f"  Transactions stored: {total_transactions}")
        print(f"  Cases created      : {total_cases}")
        print(f"  Skipped (errors)   : {skipped}")
        print("=" * 55 + "\n")

    except Exception as e:
        db.rollback()
        print(f"\n❌ Fatal error during seed — rolled back: {e}")
        raise

    finally:
        db.close()


# -------------------------------------------------------
# Entry Point
# -------------------------------------------------------

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Seed Case Store with IBM AML transaction data"
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=DEFAULT_LIMIT,
        help=f"Number of CSV rows to process (default: {DEFAULT_LIMIT})"
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=DEFAULT_BATCH_SIZE,
        help=f"Transactions per case (default: {DEFAULT_BATCH_SIZE})"
    )

    args = parser.parse_args()
    seed(limit=args.limit, batch_size=args.batch_size)