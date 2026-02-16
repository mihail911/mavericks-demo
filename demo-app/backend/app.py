import io
from collections import defaultdict
from datetime import datetime
from typing import Dict, List

import pandas as pd
from anomaly_detector import detect_anomalies, get_anomalies
from categorizer import categorize_transaction
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from models import (
    Budget,
    BudgetStatus,
    BudgetSummary,
    Category,
    CategorySummary,
    MonthlySummary,
    Subscription,
    Transaction,
    UploadResponse,
)

app = FastAPI(title="Personal Finance Categorizer API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

transactions_store: List[Transaction] = []
budgets_store: Dict[Category, float] = {}


def parse_csv(content: bytes) -> List[Transaction]:
    df = pd.read_csv(io.BytesIO(content))

    required_columns = ["date", "description", "amount"]
    for col in required_columns:
        if col not in df.columns:
            raise ValueError(f"Missing required column: {col}")

    transactions = []
    for idx, row in df.iterrows():
        try:
            date_val = pd.to_datetime(row["date"]).date()
        except Exception:
            date_val = datetime.now().date()

        amount = float(row["amount"])
        description = str(row["description"])
        category = categorize_transaction(description, amount)

        txn = Transaction(
            id=idx,
            date=date_val,
            description=description,
            amount=amount,
            category=category,
        )
        transactions.append(txn)

    return transactions


def detect_subscriptions(
    transactions: List[Transaction],
) -> List[Subscription]:
    merchant_transactions: Dict[str, List[Transaction]] = defaultdict(list)

    for txn in transactions:
        if txn.amount > 0:
            merchant_key = txn.description.upper().split()[0]
            merchant_transactions[merchant_key].append(txn)

    subscriptions = []
    for merchant, txns in merchant_transactions.items():
        if len(txns) < 2:
            continue

        amounts = [t.amount for t in txns]
        avg_amount = sum(amounts) / len(amounts)
        amount_variance = max(amounts) - min(amounts)

        if amount_variance <= avg_amount * 0.1:
            dates = sorted([t.date for t in txns])
            if len(dates) >= 2:
                gaps = []
                for i in range(len(dates) - 1):
                    gaps.append((dates[i + 1] - dates[i]).days)
                avg_gap = sum(gaps) / len(gaps)

                if 25 <= avg_gap <= 35:
                    frequency = "Monthly"
                    monthly_cost = avg_amount
                elif 6 <= avg_gap <= 8:
                    frequency = "Weekly"
                    monthly_cost = avg_amount * 4
                elif 13 <= avg_gap <= 16:
                    frequency = "Bi-weekly"
                    monthly_cost = avg_amount * 2
                elif 355 <= avg_gap <= 375:
                    frequency = "Annual"
                    monthly_cost = avg_amount / 12
                else:
                    continue

                subscriptions.append(
                    Subscription(
                        merchant=merchant,
                        amount=avg_amount,
                        frequency=frequency,
                        monthly_cost=round(monthly_cost, 2),
                        annual_cost=round(monthly_cost * 12, 2),
                        transaction_count=len(txns),
                    )
                )

    return subscriptions


def calculate_summary(transactions: List[Transaction]) -> MonthlySummary:
    if not transactions:
        return MonthlySummary(
            month="N/A",
            total_income=0,
            total_expenses=0,
            net_savings=0,
            categories=[],
            top_merchants=[],
            transaction_count=0,
        )

    total_income = sum(abs(t.amount) for t in transactions if t.amount < 0)
    total_expenses = sum(t.amount for t in transactions if t.amount > 0)

    category_totals: Dict[Category, float] = defaultdict(float)
    category_counts: Dict[Category, int] = defaultdict(int)

    for txn in transactions:
        if txn.amount > 0:
            category_totals[txn.category] += txn.amount
            category_counts[txn.category] += 1

    categories = []
    sorted_cats = sorted(category_totals.items(), key=lambda x: -x[1])
    for cat, total in sorted_cats:
        if total_expenses > 0:
            percentage = total / total_expenses * 100
        else:
            percentage = 0
        categories.append(
            CategorySummary(
                category=cat.value,
                total=round(total, 2),
                percentage=round(percentage, 1),
                count=category_counts[cat],
            )
        )

    merchant_totals: Dict[str, float] = defaultdict(float)
    for txn in transactions:
        if txn.amount > 0:
            merchant_key = txn.description.split()[0]
            merchant_totals[merchant_key] += txn.amount

    sorted_merchants = sorted(
        merchant_totals.items(),
        key=lambda x: -x[1],
    )[:5]
    top_merchants = []
    for name, total in sorted_merchants:
        top_merchants.append({"name": name, "total": round(total, 2)})

    dates = [t.date for t in transactions]
    if dates:
        most_common_month = max(set(d.strftime("%Y-%m") for d in dates))
    else:
        most_common_month = "N/A"

    return MonthlySummary(
        month=most_common_month,
        total_income=round(total_income, 2),
        total_expenses=round(total_expenses, 2),
        net_savings=round(total_income - total_expenses, 2),
        categories=categories,
        top_merchants=top_merchants,
        transaction_count=len(transactions),
    )


@app.post("/api/upload", response_model=UploadResponse)
async def upload_csv(file: UploadFile = File(...)):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="File must be a CSV")

    try:
        content = await file.read()
        transactions = parse_csv(content)
    except Exception as e:
        detail = f"Error parsing CSV: {str(e)}"
        raise HTTPException(status_code=400, detail=detail)

    transactions = detect_anomalies(transactions)

    global transactions_store
    transactions_store = transactions

    subscriptions = detect_subscriptions(transactions)
    summary = calculate_summary(transactions)
    anomalies = get_anomalies(transactions)

    return UploadResponse(
        transactions=transactions,
        summary=summary,
        subscriptions=subscriptions,
        anomalies=anomalies,
    )


@app.get("/api/transactions", response_model=List[Transaction])
async def get_transactions():
    return transactions_store


@app.get("/api/subscriptions", response_model=List[Subscription])
async def get_subscriptions():
    return detect_subscriptions(transactions_store)


@app.get("/api/summary", response_model=MonthlySummary)
async def get_summary():
    return calculate_summary(transactions_store)


@app.get("/api/anomalies", response_model=List[Transaction])
async def get_anomalies_endpoint():
    return get_anomalies(transactions_store)


@app.get("/api/health")
async def health_check():
    return {"status": "healthy"}


def calculate_budget_status() -> BudgetSummary:
    category_spending: Dict[Category, float] = defaultdict(float)
    for txn in transactions_store:
        if txn.amount > 0:
            category_spending[txn.category] += txn.amount

    budget_statuses = []
    for category, limit in budgets_store.items():
        spent = category_spending.get(category, 0)
        remaining = limit - spent
        percentage = (spent / limit * 100) if limit > 0 else 0

        budget_statuses.append(
            BudgetStatus(
                category=category.value,
                monthly_limit=round(limit, 2),
                spent=round(spent, 2),
                remaining=round(remaining, 2),
                percentage_used=round(percentage, 1),
                is_over_budget=spent > limit,
            )
        )

    budget_statuses.sort(key=lambda x: -x.percentage_used)

    total_budgeted = sum(budgets_store.values())
    total_spent = sum(s.spent for s in budget_statuses)
    total_remaining = total_budgeted - total_spent

    return BudgetSummary(
        budgets=budget_statuses,
        total_budgeted=round(total_budgeted, 2),
        total_spent=round(total_spent, 2),
        total_remaining=round(total_remaining, 2),
    )


@app.get("/api/budgets", response_model=BudgetSummary)
async def get_budgets():
    return calculate_budget_status()


@app.post("/api/budgets", response_model=BudgetSummary)
async def set_budgets(budgets: List[Budget]):
    global budgets_store
    budgets_store = {}
    for budget in budgets:
        if budget.monthly_limit > 0:
            budgets_store[budget.category] = budget.monthly_limit
    return calculate_budget_status()


@app.put("/api/budgets/{category}", response_model=BudgetSummary)
async def update_budget(category: str, budget: Budget):
    try:
        cat = Category(category)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid category: {category}")

    if budget.monthly_limit > 0:
        budgets_store[cat] = budget.monthly_limit
    elif cat in budgets_store:
        del budgets_store[cat]

    return calculate_budget_status()


@app.delete("/api/budgets/{category}", response_model=BudgetSummary)
async def delete_budget(category: str):
    try:
        cat = Category(category)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid category: {category}")

    if cat in budgets_store:
        del budgets_store[cat]

    return calculate_budget_status()


@app.get("/api/categories")
async def get_categories():
    return [{"value": c.value, "name": c.value} for c in Category if c != Category.INCOME]
