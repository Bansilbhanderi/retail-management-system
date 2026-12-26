
from datetime import datetime
import math
import random

def display_menu():
    print("1. Store Dashboard")
    print("2. Sales and Transactions")
    print("3. Customer Traffic and Conversion")
    print("4. Employee Performance")
    print("5. Store Sales Goals")
    print("6. Reports and Analytics")
    print("7. AI Business Assistant")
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

    for hour, sales in sorted(hourly_sales.items()):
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
    if customer_traffic is None:
        conversion = None
    else:
        conversion = conversion_rate(total_transactions, customer_traffic)

#Goal
    goal_percentage = goal_achievement(total_net_sales, sales_goal)



    print(f"Total Net Sales: ${total_net_sales:.2f}")
    print(f"Total Transactions: {total_transactions}")

    #ATV print
    if atv is None:
        print("ATV: N/A")
    else:
        print(f"ATV: ${atv:.2f}")

    #UPT print
    if upt is None:
        print("UPT: N/A")
    else:
        print(f"UPT: {upt:.2f}")


    #Conversion print
    if conversion is None:
        print("Conversion: N/A")
    else:
        print(f"Conversion: {conversion:.2f}%")

    #customer traffic print
    if customer_traffic is None:
        print("Customer Traffic: N/A")
    else:
        print(f"Customer Traffic: {customer_traffic}")


    #goal print
    if goal_percentage is None:
        print("Goal Achievement: N/A")
    else:
        print(f"Goal Achievement: {goal_percentage:.2f}%")


    print("\nHourly Sales")
    print("-" * 50)
    print(f"Total Units Sold: {total_units}")
    print(f"Store Sales Goal: ${sales_goal:.2f}")
    display_hourly_sales(transactions)

# sales and transaction

def display_sales_menu():
    print("\n" + "=" * 50)
    print("SALES AND TRANSACTIONS".center(50))
    print("=" * 50)
    print("1. Create New Transaction")
    print("2. View Transaction History")
    print("3. View Transaction Receipt")
    print("0. Return to Main Menu")
    print("-" * 50)

def display_transaction_menu():
    print("\n" + "=" * 50)
    print("NEW TRANSACTION".center(50))
    print("=" * 50)
    print("1. Add Product")
    print("2. Remove Product")
    print("3. View Cart")
    print("4. Proceed to Checkout")
    print("0. Cancel Transaction")
    print("-" * 50)




# Add product to cart

def add_product(cart):
    product_name = input("Enter product name: ").strip()

    try:
        unit_price = float(input("Enter unit price: "))
        quantity = int(input("Enter quantity: "))

    except ValueError:
        print("Invalid input! Please enter valid numbers.")
        return

    if (
        product_name == ""
        or not math.isfinite(unit_price)
        or unit_price < 0
        or quantity <= 0
    ):
        print("Invalid product information!")
        return

    product = {
        "name": product_name,
        "unit_price": round(unit_price, 2),
        "quantity": quantity
    }

    cart.append(product)

    print(f"{product_name} added successfully!")

# Calculation of subtotal

def calculate_subtotal(cart):
    subtotal = 0

    for product in cart:
        subtotal += product["unit_price"] * product["quantity"]

    return round(subtotal, 2)


# Calculate total items in the cart

def calculate_cart_quantity(cart):
    total_items = 0

    for product in cart:
        total_items += product["quantity"]

    return total_items

#  Display shopping cart

def display_cart(cart):
    if len(cart) == 0:
        print("\nYour cart is empty!")
        return

    print("\n" + "=" * 65)
    print("SHOPPING CART".center(65))
    print("=" * 65)

    print(f"{'No.':<5}{'Product':<25}{'Price':>10}"
          f"{'Qty':>8}{'Total':>12}")

    print("-" * 65)

    for index, product in enumerate(cart, start=1):
        name = product["name"]
        price = product["unit_price"]
        quantity = product["quantity"]
        total = price * quantity

        print(f"{index:<5}{name[:25]:<25}{price:>10.2f}"
              f"{quantity:>8}{total:>12.2f}")

    print("-" * 65)
    print(f"Total items: {calculate_cart_quantity(cart)}")
    print(f"Subtotal: ${calculate_subtotal(cart):.2f}")
    print("=" * 65)


# function to remove product from cart

def remove_product(cart):
    if len(cart) == 0:
        print("Your cart is empty!")
        return

    display_cart(cart)

    try:
        product_number = int(
            input("Enter product number to remove: ")
        )

    except ValueError:
        print("Please enter a valid product number!")
        return

    if product_number < 1 or product_number > len(cart):
        print("Invalid product number!")
        return

    removed_product = cart.pop(product_number - 1)

    print(f"{removed_product['name']} removed successfully!")


# Generate unique transaction ID

def generate_transaction_id(transactions):
    existing_ids = set()

    for transaction in transactions:
        existing_ids.add(transaction["transaction_id"])

    transaction_number = len(transactions) + 1

    while True:
        transaction_id = f"TID{transaction_number:04d}"

        if transaction_id not in existing_ids:
            return transaction_id

        transaction_number += 1

# Complete transaction checkout

def checkout(cart, transactions, tax_rate):
    if len(cart) == 0:
        print("Cannot checkout with an empty cart!")
        return False

    display_cart(cart)

    subtotal = calculate_subtotal(cart)
    total_items = calculate_cart_quantity(cart)

    employee_id = input("Enter employee ID: ").strip()

    if employee_id == "":
        print("Employee ID cannot be empty!")
        return False

    try:
        discount = float(input("Enter discount amount ($): "))

    except ValueError:
        print("Invalid discount amount!")
        return False

    if (
        not math.isfinite(discount)
        or discount < 0
        or discount > subtotal
    ):
        print("Discount must be between zero and subtotal!")
        return False

    discount = round(discount, 2)

    net_sales = round(subtotal - discount, 2)
    tax = round(net_sales * tax_rate, 2)
    final_amount = round(net_sales + tax, 2)

    print("\n" + "=" * 50)
    print("PAYMENT SUMMARY".center(50))
    print("=" * 50)

    print(f"Total items:       {total_items}")
    print(f"Subtotal:          ${subtotal:.2f}")
    print(f"Discount:          ${discount:.2f}")
    print(f"Net sales:         ${net_sales:.2f}")
    print(f"Tax ({tax_rate * 100:.2f}%):      ${tax:.2f}")
    print(f"Final payment:     ${final_amount:.2f}")

    confirmation = input(
        "Confirm transaction? (Y/N): "
    ).strip().lower()

    if confirmation != "y":
        print("Checkout cancelled. Returning to cart.")
        return False

    current_datetime = datetime.now()

    transaction = {
        "transaction_id": generate_transaction_id(transactions),
        "employee_id": employee_id,
        "date": current_datetime.strftime("%m-%d-%y"),
        "time": current_datetime.strftime("%H:%M"),
        "products": [product.copy() for product in cart],
        "total_items": total_items,
        "subtotal": subtotal,
        "discount": discount,
        "net_sales": net_sales,
        "tax": tax,
        "final_amount": final_amount
    }

    transactions.append(transaction)

    print("\nTransaction completed successfully!")

    display_receipt(transaction)

    return True

#Display transaction receipt

def display_receipt(transaction):
    print("\n" + "=" * 50)
    print("RETAIL MANAGEMENT SYSTEM".center(50))
    print("SALES RECEIPT".center(50))
    print("=" * 50)

    print(f"Transaction ID: {transaction['transaction_id']}")
    print(f"Employee ID: {transaction['employee_id']}")
    print(f"Date: {transaction['date']}")
    print(f"Time: {transaction['time']}")

    print("-" * 50)

    for product in transaction["products"]:
        name = product["name"]
        quantity = product["quantity"]
        price = product["unit_price"]
        total = quantity * price

        print(name)
        print(f"  {quantity} x ${price:.2f} = ${total:.2f}")

    print("-" * 50)

    print(f"Total items:   {transaction['total_items']}")
    print(f"Subtotal:      ${transaction['subtotal']:.2f}")
    print(f"Discount:      ${transaction['discount']:.2f}")
    print(f"Net sales:     ${transaction['net_sales']:.2f}")
    print(f"Tax:           ${transaction['tax']:.2f}")
    print(f"Total payment: ${transaction['final_amount']:.2f}")

    print("=" * 50)
    print("Thank you for shopping!".center(50))
    print("=" * 50)

# To view transaction history

def display_transaction_history(transactions):
    if len(transactions) == 0:
        print("No transactions found!")
        return

    print("\n" + "=" * 80)
    print("TRANSACTION HISTORY".center(80))
    print("=" * 80)

    print(f"{'ID':<12}{'Date':<14}{'Time':<10}"
          f"{'Employee':<15}{'Items':>8}{'Net Sales':>15}")

    print("-" * 80)

    for transaction in transactions:
        print(
            f"{transaction['transaction_id']:<12}"
            f"{transaction['date']:<14}"
            f"{transaction['time']:<10}"
            f"{transaction['employee_id']:<15}"
            f"{transaction['total_items']:>8}"
            f"{transaction['net_sales']:>15.2f}"
        )

    print("-" * 80)

    print(f"Total transactions: {len(transactions)}")

    total_sales = calculate_total_net_sales(transactions)

    print(f"Total net sales: ${total_sales:.2f}")


# Search for transaction receipt

def search_transaction_receipt(transactions):
    transaction_id = input(
        "Enter transaction ID: "
    ).strip().upper()

    for transaction in transactions:
        if transaction["transaction_id"] == transaction_id:
            display_receipt(transaction)
            return

    print("Transaction not found!")


def create_transaction(transactions, tax_rate):
    cart = []

    while True:
        display_transaction_menu()

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            add_product(cart)

        elif choice == "2":
            remove_product(cart)

        elif choice == "3":
            display_cart(cart)

        elif choice == "4":
            completed = checkout(cart, transactions, tax_rate)

            if completed:
                break

        elif choice == "0":
            print("Transaction cancelled!")
            break

        else:
            print("Invalid choice! Please try again.")

def manage_sales_transactions(transactions, tax_rate):
    while True:
        display_sales_menu()

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            create_transaction(transactions, tax_rate)

        elif choice == "2":
            display_transaction_history(transactions)

        elif choice == "3":
            search_transaction_receipt(transactions)

        elif choice == "0":
            break

        else:
            print("Invalid choice! Please try again.")


# option 3 work



# Display customer traffic menu
def display_customer_traffic_menu():
    print("\n" + "=" * 60)
    print("CUSTOMER TRAFFIC AND CONVERSION".center(60))
    print("=" * 60)

    print("1. View Daily Customer Traffic")
    print("2. View Daily Conversion")
    print("3. View Hourly Traffic and Conversion")
    print("4. Enter or Update Hourly Traffic")
    print("5. Generate Demo Customer Traffic")
    print("0. Return to Main Menu")

    print("-" * 60)

# Traffic calculation
def calculate_daily_traffic(customer_traffic, date):
    if date not in customer_traffic:
        return None

    daily_traffic = customer_traffic[date]

    total_traffic = sum(daily_traffic.values())
    return total_traffic

#Daily transaction count

def calculate_daily_transactions(transactions, date):
    daily_transaction_count = 0

    for transaction in transactions:
        if transaction["date"] == date:
            daily_transaction_count += 1

    return daily_transaction_count



# Daily conversion
def calculate_daily_conversion(transactions, customer_traffic, date):
    daily_traffic = calculate_daily_traffic(customer_traffic, date)
    daily_transactions = calculate_daily_transactions(transactions, date)

    if daily_traffic is None:
        return None
    conversion = conversion_rate(daily_transactions,daily_traffic)

    return conversion



# Calculate hourly customer traffic
def calculate_hourly_traffic(customer_traffic, date, hour):
    if date not in customer_traffic:
        return None

    if hour not in customer_traffic[date]:
        return None

    return customer_traffic[date][hour]


# Calculate hourly transaction count
def calculate_hourly_transactions(transactions, date, hour):
    hourly_transaction_count = 0

    for transaction in transactions:
        if (
            transaction["date"] == date
            and transaction["time"][0:2] == hour
        ):
            hourly_transaction_count += 1

    return hourly_transaction_count


# Calculate hourly conversion
def calculate_hourly_conversion(transactions, customer_traffic, date, hour):
    hourly_traffic = calculate_hourly_traffic(
        customer_traffic, date, hour
    )

    hourly_transactions = calculate_hourly_transactions(
        transactions, date, hour
    )

    if hourly_traffic is None:
        return None

    conversion = conversion_rate(hourly_transactions, hourly_traffic)

    return conversion



# Get a valid date from the user
def get_valid_date():
    while True:
        date = input(
            "Enter date (MM-DD-YYYY) or press Enter for today: "
        ).strip()

        if date == "":
            return datetime.now().strftime("%m-%d-%Y")

        try:
            valid_date = datetime.strptime(date, "%m-%d-%Y")
            return valid_date.strftime("%m-%d-%Y")

        except ValueError:
            print("Invalid date! Please try again.")

# Get a valid hour from the user
def get_valid_hour():
    while True:
        try:
            hour = int(input("Enter hour (0-23): "))

            if 0 <= hour <= 23:
                return f"{hour:02d}"

            print("Hour must be between 0 and 23.")

        except ValueError:
            print("Please enter a valid number.")


# Enter or update hourly customer traffic
def update_customer_traffic(customer_traffic, transactions):
    date = get_valid_date()
    hour = get_valid_hour()

    try:
        traffic = int(input("Enter number of customers: "))

    except ValueError:
        print("Please enter a valid whole number.")
        return

    if traffic < 0:
        print("Customer traffic cannot be negative!")
        return

    hourly_transactions = calculate_hourly_transactions(
        transactions, date, hour
    )

    if traffic < hourly_transactions:
        print("Traffic cannot be less than transaction count!")
        return

    if date not in customer_traffic:
        customer_traffic[date] = {}

    if hour in customer_traffic[date]:
        old_traffic = customer_traffic[date][hour]

        print(f"Existing traffic: {old_traffic}")

        confirmation = input(
            "Replace existing traffic? (Y/N): "
        ).strip().lower()

        if confirmation != "y":
            print("Update cancelled.")
            return

    customer_traffic[date][hour] = traffic

    print("\nCustomer traffic updated successfully!")
    print(f"Date: {date}")
    print(f"Hour: {hour}:00")
    print(f"Customer traffic: {traffic}")

# Generate simulated customer traffic
def generate_demo_traffic(customer_traffic, transactions):
    date = get_valid_date()

    if date not in customer_traffic:
        customer_traffic[date] = {}

    generated_hours = 0

    for hour in range(10, 21):
        hour_string = f"{hour:02d}"

        # Preserve existing traffic records
        if hour_string in customer_traffic[date]:
            continue

        hourly_transactions = calculate_hourly_transactions(
            transactions, date, hour_string
        )

        minimum_traffic = max(15, hourly_transactions)
        maximum_traffic = max(80, minimum_traffic)

        traffic = random.randint(
            minimum_traffic, maximum_traffic
        )

        customer_traffic[date][hour_string] = traffic
        generated_hours += 1

    print("\nDemo customer traffic generation completed!")
    print(f"Date: {date}")
    print(f"New hourly records: {generated_hours}")
    print("Existing traffic records were preserved.")
    print("Note: Generated traffic is simulated data.")

# Display daily customer traffic
def display_daily_traffic(customer_traffic):
    date = get_valid_date()

    total_traffic = calculate_daily_traffic(
        customer_traffic, date
    )

    if total_traffic is None:
        print("No customer traffic data available for this date.")
        return

    print("\n" + "=" * 50)
    print("DAILY CUSTOMER TRAFFIC".center(50))
    print("=" * 50)

    print(f"Date: {date}")
    print(f"Total customer traffic: {total_traffic}")
    print(f"Recorded hours: {len(customer_traffic[date])}")

    print("-" * 50)

    for hour, traffic in sorted(customer_traffic[date].items()):
        print(f"{hour}:00 - {traffic} customers")

    print("=" * 50)

# Display daily conversion
def display_daily_conversion(transactions, customer_traffic):
    date = get_valid_date()

    daily_traffic = calculate_daily_traffic(
        customer_traffic, date
    )

    daily_transactions = calculate_daily_transactions(
        transactions, date
    )

    conversion = calculate_daily_conversion(
        transactions, customer_traffic, date
    )

    print("\n" + "=" * 50)
    print("DAILY CONVERSION REPORT".center(50))
    print("=" * 50)

    print(f"Date: {date}")
    print(f"Total transactions: {daily_transactions}")

    if daily_traffic is None:
        print("Customer traffic: N/A")
    else:
        print(f"Customer traffic: {daily_traffic}")

    if conversion is None:
        print("Conversion rate: N/A")
    else:
        print(f"Conversion rate: {conversion:.2f}%")

    print("Note: Results depend on recorded traffic coverage.")
    print("=" * 50)

# Display hourly traffic and conversion report
def display_hourly_conversion(transactions, customer_traffic):
    date = get_valid_date()

    hours = set()

    if date in customer_traffic:
        for hour in customer_traffic[date]:
            hours.add(hour)

    for transaction in transactions:
        if transaction["date"] == date:
            hours.add(transaction["time"][0:2])

    if len(hours) == 0:
        print("No traffic or transaction data available.")
        return

    print("\n" + "=" * 65)
    print("HOURLY TRAFFIC AND CONVERSION".center(65))
    print("=" * 65)

    print(f"Date: {date}")
    print("-" * 65)

    print(
        f"{'Hour':<12}"
        f"{'Customers':>15}"
        f"{'Transactions':>18}"
        f"{'Conversion':>20}"
    )

    print("-" * 65)

    for hour in sorted(hours):
        traffic = calculate_hourly_traffic(
            customer_traffic, date, hour
        )

        transaction_count = calculate_hourly_transactions(
            transactions, date, hour
        )

        conversion = calculate_hourly_conversion(
            transactions, customer_traffic, date, hour
        )

        if traffic is None:
            traffic_display = "N/A"
        else:
            traffic_display = str(traffic)

        if conversion is None:
            conversion_display = "N/A"
        else:
            conversion_display = f"{conversion:.2f}%"

        print(
            f'{hour + ":00":<12}'
            f"{traffic_display:>15}"
            f"{transaction_count:>18}"
            f"{conversion_display:>20}"
        )

    print("=" * 65)

# Manage customer traffic and conversion
def manage_customer_traffic(transactions, customer_traffic):
    while True:
        display_customer_traffic_menu()

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            display_daily_traffic(customer_traffic)

        elif choice == "2":
            display_daily_conversion(transactions, customer_traffic)

        elif choice == "3":
            display_hourly_conversion(transactions, customer_traffic)

        elif choice == "4":
            update_customer_traffic(customer_traffic, transactions)


        elif choice == "5":
            generate_demo_traffic(customer_traffic, transactions)

        elif choice == "0":
            break

        else:
            print("Invalid choice! Please try again.")

if __name__ == "__main__":
    print("=" * 50)
    print("RETAIL MANAGEMENT SYSTEM".center(50))
    print("=" * 50)
    print("Welcome to Retail Management!")


    transactions = []
    customer_traffic = {}
    sales_goal = 1000
    tax_rate = 0.10




    while True:
        display_menu()
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            today = datetime.now().strftime("%m-%d-%y")

            todays_transactions = []

            for transaction in transactions:
                if transaction["date"] == today:
                    todays_transactions.append(transaction)

            todays_traffic = calculate_daily_traffic(customer_traffic, today)

            display_store_dashboard(todays_transactions, todays_traffic, sales_goal)

        elif choice == "2":
            manage_sales_transactions(transactions, tax_rate)

        elif choice == "3":
            manage_customer_traffic(transactions, customer_traffic)


        elif choice == "4":
            pass
        elif choice == "5":
            pass
        elif choice == "6":
            pass
        elif choice == "7":
            pass
        elif choice == "0":
            print("Thank you!")
            break
        else:
            print("\nInvalid input! Please select a valid option between 0 and 7.\n")


