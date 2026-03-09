import os
from dotenv import load_dotenv
from hedera import Client, AccountId, PrivateKey
from workflow_engine import MurabahaWorkflow

def main():
    # 1. Load environment variables
    load_dotenv()
    operator_id = os.getenv("OPERATOR_ID")
    operator_key = os.getenv("OPERATOR_KEY")
    sender_id = os.getenv("SENDER_ID")
    receiver_id = os.getenv("RECEIVER_ID")

    # 2. Initialize Hedera Client
    client = Client.forTestnet()
    client.setOperator(
        AccountId.fromString(operator_id), 
        PrivateKey.fromString(operator_key)
    )

    # 3. Initialize your Workflow Module
    workflow = MurabahaWorkflow(client, operator_id)

    # 4. Example: Start a Murabaha Purchase of 1200 HBAR
    # 1200 HBAR = 120,000,000,000 Tinybars
    total_purchase = 1200 * 100_000_000 
    
    print("--- Starting Task 3: Batching 12 Installments ---")
    try:
        schedule_ids = workflow.generate_12_month_plan(
            sender_id, 
            receiver_id, 
            total_purchase
        )
        
        print("\nSUCCESS: 12 Installments have been proposed.")
        for idx, s_id in enumerate(schedule_ids):
            print(f"Installment {idx+1}: ScheduleID {s_id}")
            
        print("\nNOTE: These will expire in 4 hours (Task 2 Veto) if not signed.")
        
    except Exception as e:
        print(f"Workflow Error: {e}")

if __name__ == "__main__":
    main()