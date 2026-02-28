from datetime import datetime, timedelta

class FraudDetectionEngine:
    def __init__(self):
        self.SUSPICIOUS_THRESHOLD = 50

    def evaluate_transaction(self, current_txn, user_kyc, user_history):

        # Evaluates a single transaction against KYC data and historical behaviour.

        risk_score = 0
        triggered_rules = []
        logged_reasons = []

        # Parse data

        current_amount = current_txn.get('TransactionAmount', 0)
        current_user = current_txn.get('UserID')
        current_type = current_txn.get('TransactionType', '')
        current_time = datetime.fromisoformat(current_txn['TransactionTimestamp'].replace('Z', '+00:00'))

        # Account age calculation
        opening_date_str = user_kyc.get('AccountOpeningDate')
        if opening_date_str:
            opening_date = datetime.strptime(opening_date_str, '%Y-%m-%d')
            account_age_days = (current_time.replace(tzinfo=None) - opening_date).days
        else:
            account_age_days = 9999 # Default to old account if missing date.

        # KYC discrepancy rules

        annual_income = user_kyc.get('AnnualIncome', 0)

        # 1. Income Mismatch
        if annual_income > 0 and current_amount > (annual_income * 0.3):
            risk_score += 40
            triggered_rules.append("Income Mismatch")
            logged_reasons.append(f"Transaction amount (Rs. {current_amount}) exceeds 30% of declared annual income (Rs. {annual_income}).")
        elif annual_income == 0 and current_amount > 1000:
            risk_score += 50
            triggered_rules.append("High Value Transaction, No Income")
            logged_reasons.append(f"Unemployed user initiated a transaction of Rs. {current_amount}.")

        # 2. Mule Account Profile
        if current_type == 'Wire Transfer' and current_amount > 5000:
            loan_amt = user_kyc.get('OutstandingLoanAmount', 0)
            if user_kyc.get('SourceOfIncome') == 'Unemployed' or loan_amt > (annual_income * 2):
                risk_score += 60
                triggered_rules.append("Mule Profile Match")
                logged_reasons.append(f"High-value wire (Rs. {current_amount}) from an account with a high debt-to-income ratio or unemployed status.")

        # 3. New Account Bust-Out
        if current_type == 'Wire Transfer' and current_amount > 10000 and account_age_days < 30:
            risk_score += 70
            triggered_rules.append("New Account High Value Transaction")
            logged_reasons.append(f"Massive wire transfer on a newly opened account (Age: {account_age_days}days).")

        # Velocity and History Rules

        # 1. Structuring / Smurfing
        if 9000 <= current_amount <= 9999:
            smurf_count = 1
            for past_txn in user_history:
                if past_txn['TransactionID'] == current_txn['TransactionID']: continue

                past_amount = past_txn.get('TransactionAmount', 0)
                if past_txn.get('ReceiverID') == current_txn.get('ReceiverID') and (9000 <= past_amount <= 9999):
                    past_time = datetime.fromisoformat(past_txn['TransactionTimestamp'].replace('Z', '+00:00'))
                    if past_time <= current_time and (current_time - past_time) <= timedelta(hours=72):
                        smurf_count += 1

            if smurf_count >= 3:
                risk_score += 80
                triggered_rules.append("Structuring (Smurfing)")
                logged_reasons.append(f"Detect {smurf_count} high valued transactions to the same receiver within 72 hours.")

        # High-Frequency Bursts
        burst_count = 1
        for past_txn in user_history:
            if past_txn['TransactionID'] == current_txn['TransactionID']: continue
            if past_txn.get('UserID') == current_user:
                past_time = datetime.fromisoformat(past_txn['TransactionTimestamp'].replace('Z', '+00:00'))
                if past_time <= current_time and (current_time - past_time) <= timedelta(hours=24):
                    burst_count += 1

        if burst_count >= 10:
            risk_score += 60
            triggered_rules.append("High-Frequency Burst")
            logged_reasons.append(f"User initiated {burst_count} transactions within 24 hours.")

        # Rapid Pass-Through (Money Mule)
        for past_txn in user_history:
            if past_txn.get('ReceiverID') == current_user:
                past_time = datetime.fromisoformat(past_txn['TransactionTimestamp'].replace('Z', '+00:00'))
                if past_time <= current_time and (current_time - past_time) <= timedelta(hours=12):
                    received_amt = past_txn.get('TransactionAmount', 0)
                    if(received_amt * 0.90) <= current_amount <= received_amt:
                        risk_score += 90
                        triggered_rules.append("Rapid Pass-through")
                        logged_reasons.append(f"Received Rs. {received_amt} and wired out Rs. {current_amount} within 12 hours.")


        # Location Discrepancies (Impossible Travel)
        current_loc = current_txn.get('TransactionLocation', 'Unknown')
        for past_txn in user_history:
            past_loc = past_txn.get('TransactionLocation', 'Unknown')
            if current_loc != "Unknown" and past_loc != "Unknown" and current_loc != past_loc:
                past_time = datetime.fromisoformat(past_txn['TransactionTimestamp'].replace('Z', '+00:00'))
                time_diff_hours = abs((current_time - past_time).total_seconds()) / 3600
                if time_diff_hours < 10:
                    risk_score += 85
                    triggered_rules.append("impossible Travel")
                    logged_reasons.append(f"Transactions in '{current_loc}' and '{past_loc}' occured only {time_diff_hours: .1f} hours apart.")
                    break

        # Format Output
        is_suspicious = risk_score >= self.SUSPICIOUS_THRESHOLD
        
        return {
            "TransactionID": current_txn['TransactionID'],
            "UserID": current_user,
            "FraudRiskScore": risk_score,
            "TriggeredRuleIndicators": triggered_rules,
            "FlagStatus": "suspicious" if is_suspicious else "non-suspicious",
            "LoggedReasoning": " | ".join(logged_reasons) if logged_reasons else "Normal activity."
        }



