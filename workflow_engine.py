import datetime
from hedera import (
    Client, AccountId, Hbar, 
    TransferTransaction, ScheduleCreateTransaction
)

class MurabahaWorkflow:
    def __init__(self, client: Client, operator_id: str):
        self.client = client
        self.operator_id = AccountId.fromString(operator_id)

    # --- TASK 1: PROPOSAL GENERATOR ---
    def create_proposal(self, sender_id, receiver_id, amount_tinybars, memo):
        """Generates the inner transfer and wraps it in a Schedule."""
        transfer = (TransferTransaction()
            .add_hbar_transfer(AccountId.fromString(sender_id), Hbar.fromTinybars(-amount_tinybars))
            .add_hbar_transfer(AccountId.fromString(receiver_id), Hbar.fromTinybars(amount_tinybars)))
        return transfer

    # --- TASK 2: VETO / TTL LOGIC ---
    def schedule_with_ttl(self, inner_tx, payer_id, hours=4):
        """Wraps a transaction with a strict expiration window."""
        expiry = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=hours)
        
        scheduled_tx = (ScheduleCreateTransaction()
            .set_scheduled_transaction(inner_tx)
            .set_payer_account_id(AccountId.fromString(payer_id))
            .set_expiration_time(expiry)
            .set_wait_for_expiry(True)) # The 'Veto' toggle
            
        response = scheduled_tx.execute(self.client)
        return response.get_receipt(self.client).scheduleId

    # --- TASK 3: BATCHING ENGINE ---
    def generate_12_month_plan(self, sender_id, receiver_id, total_tinybars):
        """Loops Task 1 & 2 logic 12 times for a Murabaha agreement."""
        monthly_amount = total_tinybars // 12
        plan_ids = []
        
        for i in range(1, 13):
            memo = f"Installment {i}/12"
            inner = self.create_proposal(sender_id, receiver_id, monthly_amount, memo)
            # You can also add a 'scheduled_runtime' here for future execution
            s_id = self.schedule_with_ttl(inner, sender_id)
            plan_ids.append(s_id)
            
        return plan_ids