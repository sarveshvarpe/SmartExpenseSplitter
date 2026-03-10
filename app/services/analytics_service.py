from app.models import Expense, ExpenseSplit, Category
from app.extensions import db
from sqlalchemy import func
from datetime import datetime, timedelta

class AnalyticsService:
    @staticmethod
    def get_monthly_spending(user_id, months_back=6):
        """
        Returns total spending per month for the user.
        """
        # We need to query ExpenseSplit joined with Expense
        # Where user_id is the user, and sum the amount_owed over months
        start_date = datetime.utcnow() - timedelta(days=30 * months_back)
        
        result = db.session.query(
            func.date_trunc('month', Expense.date).label('month'),
            func.sum(ExpenseSplit.amount_owed).label('total')
        ).join(ExpenseSplit, Expense.id == ExpenseSplit.expense_id)\
         .filter(ExpenseSplit.user_id == user_id)\
         .filter(Expense.date >= start_date)\
         .group_by(func.date_trunc('month', Expense.date))\
         .order_by(func.date_trunc('month', Expense.date).asc())\
         .all()
         
        # Format for Chart.js: {labels: ['Jan', 'Feb'], data: [100, 200]}
        labels = []
        data = []
        for row in result:
            labels.append(row.month.strftime('%b %Y'))
            data.append(float(row.total))
            
        return {"labels": labels, "data": data}

    @staticmethod
    def get_category_spending(user_id):
        """
        Returns total spending per category for the user.
        """
        result = db.session.query(
            Category.name,
            func.sum(ExpenseSplit.amount_owed).label('total')
        ).join(Expense, Expense.category_id == Category.id)\
         .join(ExpenseSplit, Expense.id == ExpenseSplit.expense_id)\
         .filter(ExpenseSplit.user_id == user_id)\
         .group_by(Category.name)\
         .all()
         
        labels = []
        data = []
        for row in result:
            labels.append(row.name)
            data.append(float(row.total))
            
        return {"labels": labels, "data": data}
