import sys
import os

# Make sure project root is on path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.session import CaseStoreSession
from app.db.models.case import Case
from app.services.sar_generator import SARGenerator
from app.core.llm_config import llm_settings

def test_generation():
    print("========================================")
    print("Testing LLM SAR Generation")
    print(f"Provider Configured: {llm_settings.provider}")
    print("========================================\n")

    db = CaseStoreSession()
    
    try:
        # Fetch any random case from the database that has transactions
        case = db.query(Case).first()
        
        if not case:
            print("❌ No cases found in the database! Please run `python -m scripts.seed_data` first.")
            return

        print(f"✅ Found Case: {case.case_id}")
        print(f"   Customer: {case.customer.full_name} ({case.customer.customer_id})")
        
        # Initialize the generator
        generator = SARGenerator(db_session=db)
        
        print("\n⏳ Generating SAR Draft... (This might take a few seconds if calling OpenAI)")
        
        # Call generate_draft
        draft = generator.generate_draft(str(case.case_id))
        
        print("\n========================================")
        print("📝 GENERATED SAR DRAFT:")
        print("========================================")
        print(draft)
        print("========================================")

    except Exception as e:
        print(f"\n❌ Error during generation: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    test_generation()
