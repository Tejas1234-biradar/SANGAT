from sqlalchemy.orm import Session
from app.db.models.customer import CustomerProfile
from app.db.models.transaction import Transaction
from app.db.models.case import Case, CaseStatus
from app.services.llm.factory import get_llm_provider
from app.core.prompts import SAR_SYSTEM_PROMPT, SAR_GENERATION_TEMPLATE
from app.core.llm_config import llm_settings

class SARGenerator:
    """
    Coordinates gathering data from the DB, formatting it, and calling the LLM
    to generate a SAR Draft.
    """
    def __init__(self, db_session: Session):
        self.db = db_session
        self.llm_provider = get_llm_provider()

    def _fetch_case_data(self, case_id: str) -> Case:
        """
        Fetch the Case, Customer, and Transactions.
        """
        case = self.db.query(Case).filter(Case.case_id == case_id).first()
        if not case:
            raise ValueError(f"Case with ID {case_id} not found.")
        return case

    def _format_transactions(self, case: Case) -> str:
        """
        Format the transactions linked to the case into a readable string for the LLM.
        """
        if not case.case_transactions:
            return "No transactions flagged for this case."

        lines = []
        for case_tx in case.case_transactions:
            tx = case_tx.transaction
            line = f"- [{tx.timestamp}] {tx.type} of {tx.currency} {tx.amount} (Source: {tx.source_account} -> Destination: {tx.destination_account})"
            if tx.is_flagged:
                line += " (FLAGGED)"
            lines.append(line)
        return "\n".join(lines)

    def generate_draft(self, case_id: str) -> str:
        """
        Generate a SAR draft using the LLM.
        """
        # 1. Fetch data
        case = self._fetch_case_data(case_id)
        customer = case.customer

        # 2. Format context
        transactions_summary = self._format_transactions(case)

        user_prompt = SAR_GENERATION_TEMPLATE.format(
            customer_id=customer.customer_id,
            full_name=customer.full_name or "Unknown",
            occupation=customer.occupation or "Unknown",
            risk_category=customer.risk_category.value if customer.risk_category else "Unknown",
            country=customer.country or "Unknown",
            transactions_summary=transactions_summary
        )

        # 3. Call LLM
        sar_draft = self.llm_provider.generate_text(
            system_prompt=SAR_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            max_tokens=llm_settings.max_tokens,
            temperature=llm_settings.temperature
        )

        # 4. Save to DB (Optional based on current schema, updating status)
        case.status = CaseStatus.draft_generated
        self.db.commit()

        # NOTE: If we have a dedicated table/column for the SAR text, insert it here.
        # For now, returning the string.

        return sar_draft
