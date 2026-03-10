from app.models import Expense, ExpenseSplit, Category
from app.extensions import db
from app.services.balance_service import BalanceService

class ExpenseService:
    @staticmethod
    def _calculate_splits(total_amount, split_type, splits_data):
        """
        Helper to calculate the raw numeric split amount per user based on split_type.
        `splits_data` is a list of dicts: [{'user_id': id, 'value': val}, ...]
        Value means: exact amount, percentage (0-100), or shares (integer).
        """
        calculated = []
        
        if split_type == 'EQUAL':
            num_users = len(splits_data)
            per_person = round(total_amount / num_users, 2)
            # Handle rounding error on the first/last person if necessary, but keep it simple for now
            diff = total_amount - (per_person * num_users)
            
            for i, data in enumerate(splits_data):
                amt = per_person
                if i == 0:
                    amt += diff # Give remainder to first person
                calculated.append({
                    'user_id': data['user_id'],
                    'amount_owed': round(amt, 2),
                    'percentage': None,
                    'shares': None
                })
                
        elif split_type == 'EXACT':
            # Value is the exact amount owed
            total_calc = sum(float(d['value']) for d in splits_data)
            if round(total_calc, 2) != round(total_amount, 2):
                raise ValueError("Exact amounts do not sum to total amount")
            
            for data in splits_data:
                calculated.append({
                    'user_id': data['user_id'],
                    'amount_owed': float(data['value']),
                    'percentage': None,
                    'shares': None
                })
                
        elif split_type == 'PERCENTAGE':
            total_pct = sum(float(d['value']) for d in splits_data)
            if round(total_pct, 2) != 100.00:
                raise ValueError("Percentages do not sum to 100")
                
            for data in splits_data:
                pct = float(data['value'])
                amt = (pct / 100.0) * total_amount
                calculated.append({
                    'user_id': data['user_id'],
                    'amount_owed': round(amt, 2),
                    'percentage': pct,
                    'shares': None
                })
                
        elif split_type == 'SHARES':
            total_shares = sum(int(d['value']) for d in splits_data)
            for data in splits_data:
                shares = int(data['value'])
                amt = (shares / total_shares) * total_amount
                calculated.append({
                    'user_id': data['user_id'],
                    'amount_owed': round(amt, 2),
                    'percentage': None,
                    'shares': shares
                })
                
        else:
            raise ValueError(f"Invalid split_type: {split_type}")
            
        return calculated

    @staticmethod
    def create_expense(data):
        payer_id = data.get('payer_id')
        group_id = data.get('group_id')
        category_name = data.get('category_name')
        description = data.get('description')
        amount = float(data.get('amount'))
        split_type = data.get('split_type', 'EQUAL')
        splits_data = data.get('splits', []) # list of dicts: [{'user_id': 'id', 'value': 100}]
        
        # Handle Category
        category_id = None
        if category_name:
            cat = Category.query.filter_by(name=category_name).first()
            if not cat:
                cat = Category(name=category_name)
                db.session.add(cat)
                db.session.flush()
            category_id = cat.id

        try:
            calculated_splits = ExpenseService._calculate_splits(amount, split_type, splits_data)
        except ValueError as e:
            return None, str(e)

        expense = Expense(
            group_id=group_id,
            payer_id=payer_id,
            category_id=category_id,
            description=description,
            amount=amount,
            split_type=split_type
        )
        db.session.add(expense)
        db.session.flush()

        for split_info in calculated_splits:
            split = ExpenseSplit(
                expense_id=expense.id,
                user_id=split_info['user_id'],
                amount_owed=split_info['amount_owed'],
                percentage=split_info['percentage'],
                shares=split_info['shares']
            )
            db.session.add(split)
            
        # Update Balances directly within the same transaction Context
        # BalanceService.update_balance needs to be able to access the splits, but they aren't fully flushed into the obj.
        db.session.flush()
        BalanceService.update_balance(expense)

        try:
            db.session.commit()
            return expense, "Expense created successfully"
        except Exception as e:
            db.session.rollback()
            return None, str(e)
