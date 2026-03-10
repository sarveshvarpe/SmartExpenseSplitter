from collections import defaultdict
import heapq

def minimize_cash_flow(transactions):
    """
    Minimizes the number of transactions required to settle up balances.
    
    Args:
        transactions: List of tuples (user_from, user_to, amount)
                      Meaning: user_from owes user_to `amount`.
    
    Returns:
        List of optimized tuples (user_from, user_to, amount)
    """
    # 1. Calculate net balance for each person
    net_balances = defaultdict(float)
    
    for u_from, u_to, amount in transactions:
        amount = float(amount)
        net_balances[u_from] -= amount
        net_balances[u_to] += amount

    # 2. Separate into debtors and creditors
    # Max-heaps logic for python, using lists since python has min heap
    # We will store (-amount, user_id) for max-heap behavior of absolute amounts
    debtors = []   # People who owe money (negative net balance)
    creditors = [] # People who are owed money (positive net balance)

    for user, balance in net_balances.items():
        if balance < -0.005:  # Tolerance for floating point
            heapq.heappush(debtors, (balance, user))  # Actually storing negative value => min heap will pop the most negative first (person who owes most)
        elif balance > 0.005:
            heapq.heappush(creditors, (-balance, user)) # Store negative to pop the largest positive first

    optimized_transactions = []

    # 3. Greedily match the largest debtor with the largest creditor
    while debtors and creditors:
        debt_amt, debtor = heapq.heappop(debtors)
        cred_amt, creditor = heapq.heappop(creditors)

        # Since debt_amt is negative and cred_amt is negative
        # Debt amount absolute value is -debt_amt
        # Cred amount absolute value is -cred_amt
        
        abs_debt = -debt_amt
        abs_cred = -cred_amt

        settled_amt = min(abs_debt, abs_cred)

        optimized_transactions.append((debtor, creditor, round(settled_amt, 2)))

        # Update remaining balances and push back to heap if not fully settled
        remaining_debt = abs_debt - settled_amt
        remaining_cred = abs_cred - settled_amt

        if remaining_debt > 0.005:
            heapq.heappush(debtors, (-remaining_debt, debtor))
        if remaining_cred > 0.005:
            heapq.heappush(creditors, (-remaining_cred, creditor))

    return optimized_transactions

# Example:
# A owes B 300
# A owes C 200
# Expected optimization: A pays B 500, B pays C 200 (wait, that implies net. A owes 500 total. B is owed 300. C is owed 200.
# The algorithm matches A (debtor 500) with B (creditor 300). A pays 300. Remaining A debt is 200.
# Matches A (remaining debtor 200) with C (creditor 200). A pays C 200.
# Result: A pays B 300, A pays C 200. Wait, this example has exactly 2 txns, no minimization possible.
#
# Let's say:
# A owes B 100
# B owes C 100
# A -> -100, B -> 0, C -> 100
# Result: A pays C 100.
