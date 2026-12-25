


def display_menu():
    print("1. Store Dashboard")
    print("2. Sales and Transactions")
    print("3. Customer Traffic and Conversion")
    print("4. Employee Performance")
    print("5. Store Sales Goals")
    print("6. Reports and Analytics")
    print("7. Historical Comparison")
    print("8. What-if Simulator")
    print("9. AI Business Assistant")
    print("0. Exit")




def conversion_rate(transactions, customer_traffic):
    if customer_traffic < 0 or transactions < 0 or transactions > customer_traffic:
        return None
    elif customer_traffic == 0:
        return 0
    else:
        conversion = (transactions / customer_traffic) * 100
    return conversion


def average_transaction_value(net_sales, total_transactions):
    if total_transactions < 0 or net_sales < 0:
        return None
    elif net_sales > 0 and total_transactions == 0:
        return None
    elif total_transactions == 0:
        return 0
    else:
        atv = net_sales / total_transactions
    return atv


def units_per_transaction(total_units_sold, total_transactions):
    if total_transactions < 0 or total_units_sold < 0 or total_transactions > total_units_sold:
        return None
    elif total_units_sold > 0 and total_transactions == 0:
        return None
    elif total_transactions == 0:
        return 0
    else:
        upt = total_units_sold / total_transactions
    return upt


def goal_achievement(net_sales, sales_goal):
    if sales_goal <= 0 or net_sales < 0:
        return None
    return (net_sales / sales_goal) * 100

def hourly_sales_tracking(transactions):
    hourly_sales = {}

    for transaction in transactions:
        hour = transaction["time"][0:2]
        sale = transaction["net_sales"]

        if hour not in hourly_sales:
            hourly_sales[hour] = []

        hourly_sales[hour].append(sale)

    return hourly_sales

def display_hourly_sales(transactions):
    hourly_sales = hourly_sales_tracking(transactions)

    for hour, sales in hourly_sales.items():
        total_sales = sum(sales)
        print(f"{hour}:00 - Sales: ${total_sales:.2f}")


def calculate_total_net_sales(transactions):
    total_net_sales = 0

    for transaction in transactions:
        total_net_sales += transaction["net_sales"]
    return total_net_sales

def calculate_total_units_sold(transactions):
    total_units_sold = 0

    for transaction in transactions:
        total_units_sold += transaction["total_items"]

    return total_units_sold
# Display all function together in display menu

def display_store_dashboard(transactions, customer_traffic, sales_goal):
    total_net_sales = calculate_total_net_sales(transactions)
    total_transactions = len(transactions)

#ATV
    atv = average_transaction_value(total_net_sales, total_transactions)

#UPT
    total_units = calculate_total_units_sold(transactions)
    upt = units_per_transaction(total_units, total_transactions)

#Conversion
    conversion = conversion_rate(total_transactions, customer_traffic)

#Goal
    goal_percentage = goal_achievement(total_net_sales, sales_goal)



    print(f"Total Net Sales: ${total_net_sales:.2f}")
    print(f"Total Transactions: {total_transactions}")
    print(f"ATV: ${atv:.2f}")
    print(f"UPT: {upt:.2f}")
    print((f"Conversion: {conversion:.2f}%"))
    print(f"Customer Traffic: {customer_traffic}")
    print(f"Goal Achievement: {goal_percentage:.2f}%")
    print("\nHourly Sales")
    print("-" * 50)
    display_hourly_sales(transactions)

#test data

if __name__ == "__main__":
    print("=" * 50)
    print("RETAIL MANAGEMENT SYSTEM".center(50))
    print("=" * 50)
    print("Welcome to Retail Management!")


    transactions = [
        {"time": "10:15", "net_sales": 150, "total_items": 2},
        {"time": "10:35", "net_sales": 250, "total_items": 3},
        {"time": "11:20", "net_sales": 100, "total_items": 1},
        {"time": "11:45", "net_sales": 300, "total_items": 4}
    ]
    customer_traffic = 20
    sales_goal = 1000





    while True:
        display_menu()
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            display_store_dashboard(transactions, customer_traffic, sales_goal)


        elif choice == "2":
            pass
        elif choice == "3":
            pass
        elif choice == "4":
            pass
        elif choice == "5":
            pass
        elif choice == "6":
            pass
        elif choice == "7":
            pass
        elif choice == "8":
            pass
        elif choice == "9":
            pass
        elif choice == "0":
            print("Thank you!")
            break
        else:
            print("\nInvalid input! Please select a valid option between 0 and 9.\n")


