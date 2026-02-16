from datetime import date
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel


class Category(str, Enum):
    GROCERIES = "Groceries"
    DINING = "Dining"
    TRANSPORTATION = "Transportation"
    ENTERTAINMENT = "Entertainment"
    UTILITIES = "Utilities"
    SHOPPING = "Shopping"
    HEALTHCARE = "Healthcare"
    SUBSCRIPTIONS = "Subscriptions"
    INCOME = "Income"
    OTHER = "Other"


class Transaction(BaseModel):
    id: int
    date: date
    description: str
    amount: float
    category: Category
    is_anomaly: bool = False
    anomaly_reason: Optional[str] = None


class Subscription(BaseModel):
    merchant: str
    amount: float
    frequency: str
    monthly_cost: float
    annual_cost: float
    transaction_count: int


class CategorySummary(BaseModel):
    category: str
    total: float
    percentage: float
    count: int


class MonthlySummary(BaseModel):
    month: str
    total_income: float
    total_expenses: float
    net_savings: float
    categories: List[CategorySummary]
    top_merchants: List[dict]
    transaction_count: int


class UploadResponse(BaseModel):
    transactions: List[Transaction]
    summary: MonthlySummary
    subscriptions: List[Subscription]
    anomalies: List[Transaction]


class Budget(BaseModel):
    category: Category
    monthly_limit: float


class BudgetStatus(BaseModel):
    category: str
    monthly_limit: float
    spent: float
    remaining: float
    percentage_used: float
    is_over_budget: bool


class BudgetSummary(BaseModel):
    budgets: List[BudgetStatus]
    total_budgeted: float
    total_spent: float
    total_remaining: float
