from main import (
    calculate_daily_traffic,
    calculate_daily_transactions,
    calculate_daily_conversion,
    calculate_hourly_traffic,
    calculate_hourly_transactions,
    calculate_hourly_conversion
)


# Sample customer traffic
customer_traffic = {
    "12-25-2026": {
        "10": 25,
        "11": 40,
        "12": 35,
        "13": 50
    },
    "12-26-2026": {
        "10": 30,
        "11": 45
    },
    "12-27-2026": {
        "10": 0
    }
}


# Sample transactions
transactions = [
    {
        "transaction_id": "TID0001",
        "date": "12-25-2026",
        "time": "10:15"
    },
    {
        "transaction_id": "TID0002",
        "date": "12-25-2026",
        "time": "10:35"
    },
    {
        "transaction_id": "TID0003",
        "date": "12-25-2026",
        "time": "11:20"
    },
    {
        "transaction_id": "TID0004",
        "date": "12-26-2026",
        "time": "10:45"
    }
]


# 1. Test daily customer traffic

assert calculate_daily_traffic(customer_traffic, "12-25-2026") == 150
assert calculate_daily_traffic(customer_traffic, "12-26-2026") == 75
assert calculate_daily_traffic(customer_traffic, "12-27-2026") == 0
assert calculate_daily_traffic(customer_traffic, "12-28-2026") is None
assert calculate_daily_traffic({}, "12-25-2026") is None

print("Daily customer traffic tests passed!")


# 2. Test daily transactions

assert calculate_daily_transactions(transactions, "12-25-2026") == 3
assert calculate_daily_transactions(transactions, "12-26-2026") == 1
assert calculate_daily_transactions(transactions, "12-27-2026") == 0
assert calculate_daily_transactions([], "12-25-2026") == 0

print("Daily transaction tests passed!")


# 3. Test daily conversion

assert calculate_daily_conversion(
    transactions, customer_traffic, "12-25-2026"
) == 2.0

assert round(calculate_daily_conversion(
    transactions, customer_traffic, "12-26-2026"
), 2) == 1.33

assert calculate_daily_conversion(
    transactions, customer_traffic, "12-27-2026"
) == 0

assert calculate_daily_conversion(
    transactions, customer_traffic, "12-28-2026"
) is None

assert calculate_daily_conversion(
    [], customer_traffic, "12-25-2026"
) == 0

print("Daily conversion tests passed!")


# 4. Test hourly customer traffic

assert calculate_hourly_traffic(
    customer_traffic, "12-25-2026", "10"
) == 25

assert calculate_hourly_traffic(
    customer_traffic, "12-25-2026", "11"
) == 40

assert calculate_hourly_traffic(
    customer_traffic, "12-27-2026", "10"
) == 0

assert calculate_hourly_traffic(
    customer_traffic, "12-25-2026", "20"
) is None

assert calculate_hourly_traffic(
    customer_traffic, "12-28-2026", "10"
) is None

print("Hourly customer traffic tests passed!")


# 5. Test hourly transactions

assert calculate_hourly_transactions(
    transactions, "12-25-2026", "10"
) == 2

assert calculate_hourly_transactions(
    transactions, "12-25-2026", "11"
) == 1

assert calculate_hourly_transactions(
    transactions, "12-25-2026", "12"
) == 0

assert calculate_hourly_transactions(
    transactions, "12-26-2026", "10"
) == 1

assert calculate_hourly_transactions(
    [], "12-25-2026", "10"
) == 0

print("Hourly transaction tests passed!")


# 6. Test hourly conversion

assert calculate_hourly_conversion(
    transactions, customer_traffic, "12-25-2026", "10"
) == 8.0

assert calculate_hourly_conversion(
    transactions, customer_traffic, "12-25-2026", "11"
) == 2.5

assert calculate_hourly_conversion(
    transactions, customer_traffic, "12-25-2026", "12"
) == 0

assert calculate_hourly_conversion(
    transactions, customer_traffic, "12-27-2026", "10"
) == 0

assert calculate_hourly_conversion(
    transactions, customer_traffic, "12-25-2026", "20"
) is None

assert calculate_hourly_conversion(
    transactions, customer_traffic, "12-28-2026", "10"
) is None

print("Hourly conversion tests passed!")


# 7. Test invalid conversion scenarios

invalid_traffic = {
    "12-25-2026": {
        "10": 1
    }
}

assert calculate_daily_conversion(
    transactions, invalid_traffic, "12-25-2026"
) is None

assert calculate_hourly_conversion(
    transactions, invalid_traffic, "12-25-2026", "10"
) is None

print("Invalid conversion tests passed!")



print("CUSTOMER TRAFFIC TESTS PASSED!".center(50))
