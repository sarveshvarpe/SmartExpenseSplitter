from app.models import Balance
from app.extensions import db
from app.utils.minimizer import minimize_cash_flow
from sqlalchemy import or_

class BalanceService:
    @staticmethod
    def update_balance(expense):
        """
        Updates the balances table based on a new expense.
        For an expense, the payer is owed money by each person who has a split.
        """
        payer_id = expense.payer_id
        group_id = expense.group_id

        for split in expense.splits:
            if split.user_id == payer_id:
                # Payer doesn't owe themselves
                continue

            debtor_id = split.user_id
            creditor_id = payer_id
            amount = split.amount_owed

            # Check if there's already a balance row between these two in this group
            # We enforce user_from owes user_to
            
            # Scenario A: Debtor already owes Creditor
            balance_a = Balance.query.filter_by(
                user_id_from=debtor_id, 
                user_id_to=creditor_id, 
                group_id=group_id
            ).first()

            if balance_a:
                balance_a.amount += amount
                db.session.add(balance_a)
                continue
            
            # Scenario B: Creditor already owes Debtor
            balance_b = Balance.query.filter_by(
                user_id_from=creditor_id, 
                user_id_to=debtor_id, 
                group_id=group_id
            ).first()

            if balance_b:
                if balance_b.amount >= amount:
                    balance_b.amount -= amount
                    db.session.add(balance_b)
                else:
                    # Debtor now owes Creditor the difference
                    diff = amount - balance_b.amount
                    db.session.delete(balance_b)
                    
                    new_balance = Balance(
                        user_id_from=debtor_id,
                        user_id_to=creditor_id,
                        group_id=group_id,
                        amount=diff
                    )
                    db.session.add(new_balance)
                continue
            
            # Scenario C: No existing balance
            new_balance = Balance(
                user_id_from=debtor_id,
                user_id_to=creditor_id,
                group_id=group_id,
                amount=amount
            )
            db.session.add(new_balance)

        # We do not commit here. The ExpenseService will commit the transaction.

    @staticmethod
    def get_balances_for_user(user_id, group_id=None):
        """
        Returns what the user owes and is owed.
        """
        query_owes = Balance.query.filter_by(user_id_from=user_id, amount__gt=0)
        query_owed = Balance.query.filter_by(user_id_to=user_id, amount__gt=0)

        if group_id:
            query_owes = query_owes.filter_by(group_id=group_id)
            query_owed = query_owed.filter_by(group_id=group_id)

        user_owes = query_owes.all()
        user_is_owed = query_owed.all()

        return {"user_owes": user_owes, "user_is_owed": user_is_owed}

    @staticmethod
    def optimize_group_balances(group_id):
        """
        Runs the minimization algorithm on all balances within a group,
        and rewrites the Balance table for this group.
        """
        # Get all balances for the group
        balances = Balance.query.filter_by(group_id=group_id).all()
        
        # Prepare list for minimizer
        transactions_input = []
        for b in balances:
            transactions_input.append((b.user_id_from, b.user_id_to, float(b.amount)))
            
        optimized_txns = minimize_cash_flow(transactions_input)
        
        # Delete old balances
        for b in balances:
            db.session.delete(b)
            
        # Insert optimized balances
        for u_from, u_to, float_amt in optimized_txns:
            if float_amt > 0:
                new_bal = Balance(
                    user_id_from=u_from,
                    user_id_to=u_to,
                    group_id=group_id,
                    amount=float_amt
                )
                db.session.add(new_bal)
                
        try:
            db.session.commit()
            return True, "Balances optimized successfully"
        except Exception as e:
            db.session.rollback()
            return False, str(e)
