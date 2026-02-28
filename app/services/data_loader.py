import json
from fraud_detection_engine import FraudDetectionEngine

def load_data(): 
    with open('mock_kyc.json') as f:
        kyc_data = {u['UserID']: u for u in json.load(f)}

    with open('mock_transactions.json') as f:
        transactions = json.load(f)

    return kyc_data, transactions

def save_to_json(data, filename="fraud_results.json"):
    """Saves the flagged results to a JSON file."""
    with open(filename, 'w') as f:
        json.dump(data, f, indent=4)
    print(f"✅ Saved JSON report to {filename}")

def main():
    kyc_data, transactions = load_data()

    # Initialize the fraud engine
    engine = FraudDetectionEngine()
    all_results = []

    # Process transactions
    for txn in transactions:
        user_id = txn.get('UserId')
        user_kyc = kyc_data.get(user_id)

        if not user_kyc:
            continue

        # Filter history for this user only
        user_history = [t for t in transactions if t.get('UserID') == user_id or t.get('ReceiverID') == user_id]

        # Run the engine
        result = engine.evaluate_transaction(txn, user_kyc, user_history)

        # Only save if flagged suspicious 
        if result["FlagStatus"] == "suspicious":
                all_results.append(result)

    # Output the findings
    print(json.dumps(all_results, indent=4))

    if all_results:
        # Save the files!
        save_to_json(all_results)
    else:
        print("Your data looks perfectly clean. No fraud detected.")


if __name__ == "__main__":
    main()