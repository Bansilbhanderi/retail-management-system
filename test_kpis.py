from main import (
    conversion_rate,
    average_transaction_value,
    units_per_transaction,
    goal_achievement,
    hourly_sales_tracking,
    calculate_total_net_sales,
    calculate_total_units_sold
)

# 1. Test conversion rate
assert conversion_rate(20, 100) == 20
assert conversion_rate(0, 100) == 0
assert conversion_rate(0, 0) == 0
assert conversion_rate(100, 100) == 100
assert conversion_rate(120, 100) is None
assert conversion_rate(-5, 100) is None
assert conversion_rate(5, 0) is None

print("Conversion rate tests passed!")


# 2. Test Average Transaction Value (ATV)
assert average_transaction_value(800, 4) == 200
assert average_transaction_value(0, 0) == 0
assert average_transaction_value(0, 4) == 0
assert average_transaction_value(800, 0) is None
assert average_transaction_value(-100, 4) is None
assert average_transaction_value(800, -4) is None

print("ATV tests passed!")


# 3. Test Units Per Transaction (UPT)
assert units_per_transaction(10, 4) == 2.5
assert units_per_transaction(0, 0) == 0
assert units_per_transaction(4, 4) == 1
assert units_per_transaction(2, 4) is None
assert units_per_transaction(10, 0) is None
assert units_per_transaction(-10, 4) is None
assert units_per_transaction(10, -4) is None

print("UPT tests passed!")


# 4. Test store goal achievement
assert goal_achievement(800, 1000) == 80
assert goal_achievement(1000, 1000) == 100
assert goal_achievement(1500, 1000) == 150
assert goal_achievement(0, 1000) == 0
assert goal_achievement(800, 0) is None
assert goal_achievement(800, -1000) is None
assert goal_achievement(-800, 1000) is None

print("Store goal achievement tests passed!")


# Sample transaction data
transactions = [
    {"time": "10:15", "net_sales": 150, "total_items": 2},
    {"time": "10:35", "net_sales": 250, "total_items": 3},
    {"time": "11:20", "net_sales": 100, "total_items": 1},
    {"time": "11:45", "net_sales": 300, "total_items": 4}
]


# 5. Test hourly sales tracking
assert hourly_sales_tracking(transactions) == {
    "10": [150, 250],
    "11": [100, 300]
}

assert hourly_sales_tracking([]) == {}

print("Hourly sales tracking tests passed!")


# 6. Test total net sales
assert calculate_total_net_sales(transactions) == 800
assert calculate_total_net_sales([]) == 0

print("Total net sales tests passed!")


# 7. Test total units sold
assert calculate_total_units_sold(transactions) == 10
assert calculate_total_units_sold([]) == 0

print("Total units sold tests passed!")


