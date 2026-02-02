import statistics
from collections import defaultdict
from typing import Dict, List

from models import Category, Transaction


def detect_anomalies(transactions: List[Transaction]) -> List[Transaction]:
    if len(transactions) < 3:
        return transactions

    category_amounts: Dict[Category, List[float]] = defaultdict(list)
    for txn in transactions:
        if txn.amount > 0:
            category_amounts[txn.category].append(txn.amount)

    category_stats: Dict[Category, Dict] = {}
    for category, amounts in category_amounts.items():
        if len(amounts) >= 2:
            mean = statistics.mean(amounts)
            stdev = statistics.stdev(amounts) if len(amounts) > 1 else 0
            category_stats[category] = {
                "mean": mean,
                "stdev": stdev,
                "threshold": mean + (2 * stdev) if stdev > 0 else mean * 2,
            }

    daily_spending: Dict[str, float] = defaultdict(float)
    for txn in transactions:
        if txn.amount > 0:
            date_str = txn.date.isoformat()
            daily_spending[date_str] += txn.amount

    daily_amounts = list(daily_spending.values())
    if len(daily_amounts) >= 2:
        daily_mean = statistics.mean(daily_amounts)
        if len(daily_amounts) > 1:
            daily_stdev = statistics.stdev(daily_amounts)
        else:
            daily_stdev = 0
        if daily_stdev > 0:
            daily_threshold = daily_mean + (2 * daily_stdev)
        else:
            daily_threshold = daily_mean * 3
    else:
        daily_threshold = float("inf")

    for txn in transactions:
        if txn.amount <= 0:
            continue

        if txn.category in category_stats:
            stats = category_stats[txn.category]
            if txn.amount > stats["threshold"] and stats["stdev"] > 0:
                txn.is_anomaly = True
                txn.anomaly_reason = (
                    f"Amount ${txn.amount:.2f} is unusually high "
                    f"for {txn.category.value} (avg: ${stats['mean']:.2f})"
                )
                continue

        date_str = txn.date.isoformat()
        if daily_spending[date_str] > daily_threshold:
            if not txn.is_anomaly:
                txn.is_anomaly = True
                daily_total = daily_spending[date_str]
                daily_avg = statistics.mean(daily_amounts)
                txn.anomaly_reason = (
                    f"Part of high spending day "
                    f"(${daily_total:.2f} total, avg: ${daily_avg:.2f})"
                )

    return transactions


def get_anomalies(transactions: List[Transaction]) -> List[Transaction]:
    return [txn for txn in transactions if txn.is_anomaly]
