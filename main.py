
from datetime import datetime, timedelta
import math
import random
from database import (initialize_database,
                    save_employee,
                    load_employees,
                    save_employee_sales_goal,
                    save_transaction,
                    load_transactions,
                    save_customer_traffic,
                    load_customer_traffic,
                    save_store_sales_goal,
                    load_store_sales_goals

)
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
    if sales_goal is None:
        return None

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

    #store sales goal print
    if sales_goal is None:
        print("Store Sales Goal: Not Assigned")
    else:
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

def checkout(cart, transactions, tax_rate, employees):
    if len(cart) == 0:
        print("Cannot checkout with an empty cart!")
        return False

    display_cart(cart)

    subtotal = calculate_subtotal(cart)
    total_items = calculate_cart_quantity(cart)

    if len(employees) == 0:
        print("No employees registered!")
        print("Please register an employee before checkout.")
        return False

    employee_id = input("Enter employee ID: ").strip().upper()

    if employee_id not in employees:
        print("Employee ID not found!")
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
        "date": current_datetime.strftime("%m-%d-%Y"),
        "time": current_datetime.strftime("%H:%M"),
        "products": [product.copy() for product in cart],
        "total_items": total_items,
        "subtotal": subtotal,
        "discount": discount,
        "net_sales": net_sales,
        "tax": tax,
        "final_amount": final_amount
    }

    if not save_transaction(transaction):
        print("Failed to save transaction!")
        return False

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


def create_transaction(transactions, tax_rate, employees):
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
            completed = checkout(cart, transactions, tax_rate, employees)

            if completed:
                break

        elif choice == "0":
            print("Transaction cancelled!")
            break

        else:
            print("Invalid choice! Please try again.")

def manage_sales_transactions(transactions, tax_rate, employees):
    while True:
        display_sales_menu()

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            create_transaction(transactions, tax_rate, employees)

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
        if (transaction["date"] == date and transaction["time"][0:2] == hour):
            hourly_transaction_count += 1

    return hourly_transaction_count


# Calculate hourly conversion
def calculate_hourly_conversion(transactions, customer_traffic, date, hour):
    hourly_traffic = calculate_hourly_traffic(customer_traffic, date, hour)

    hourly_transactions = calculate_hourly_transactions(transactions, date, hour)

    if hourly_traffic is None:
        return None

    conversion = conversion_rate(hourly_transactions, hourly_traffic)

    return conversion



# Get a valid date from the user
def get_valid_date(prompt="Enter date"):
    while True:
        date = input(
            f"{prompt} (MM-DD-YYYY) or press Enter for today: "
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

    if date in customer_traffic and hour in customer_traffic[date]:

        old_traffic = customer_traffic[date][hour]

        print(f"Existing traffic: {old_traffic}")

        confirmation = input(
            "Replace existing traffic? (Y/N): "
        ).strip().lower()

        if confirmation != "y":
            print("Update cancelled.")
            return

    if save_customer_traffic(date, hour, traffic):

        if date not in customer_traffic:
            customer_traffic[date] = {}

        customer_traffic[date][hour] = traffic

        print("\nCustomer traffic updated successfully!")
        print(f"Date: {date}")
        print(f"Hour: {hour}:00")
        print(f"Customer traffic: {traffic}")

    else:
        print("Failed to save customer traffic!")

# Generate simulated customer traffic
def generate_demo_traffic(customer_traffic, transactions):
    date = get_valid_date()

    generated_hours = 0
    failed_hours = 0

    for hour in range(10, 21):
        hour_string = f"{hour:02d}"

        # Preserve existing traffic records
        if hour_string in customer_traffic.get(date, {}):
            continue

        hourly_transactions = calculate_hourly_transactions(
            transactions, date, hour_string
        )

        minimum_traffic = max(15, hourly_transactions)
        maximum_traffic = max(80, minimum_traffic)

        traffic = random.randint(
            minimum_traffic, maximum_traffic
        )

        if save_customer_traffic(date, hour_string, traffic):

            if date not in customer_traffic:
                customer_traffic[date] = {}

            customer_traffic[date][hour_string] = traffic

            generated_hours += 1

        else:
            failed_hours += 1

    print("\nDemo customer traffic generation completed!")
    print(f"Date: {date}")
    print(f"New hourly records: {generated_hours}")
    print(f"Failed hourly records: {failed_hours}")
    print("Existing traffic records were preserved.")
    print("Note: Generated traffic is simulated data.")
# Display daily customer traffic
def display_daily_traffic(customer_traffic):
    date = get_valid_date()

    total_traffic = calculate_daily_traffic(customer_traffic, date)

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

    daily_traffic = calculate_daily_traffic(customer_traffic, date)

    daily_transactions = calculate_daily_transactions(transactions, date)

    conversion = calculate_daily_conversion(transactions, customer_traffic, date)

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
        traffic = calculate_hourly_traffic(customer_traffic, date, hour)

        transaction_count = calculate_hourly_transactions(transactions, date, hour)

        conversion = calculate_hourly_conversion(transactions, customer_traffic, date, hour)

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


# Option 4 Employee Performance

def display_employee_menu():
    print("\n" + "=" * 60)
    print("EMPLOYEE PERFORMANCE".center(60))
    print("=" * 60)

    print("1. Register Employee")
    print("2. View All Employees")
    print("3. Set Employee Sales Goal")
    print("4. View All Employee Performance")
    print("5. Employee Sales Leaderboard")
    print("6. Return to Main Menu")

    print("-" * 60)

# Register a new employee

def register_employee(employees):
    employee_id = input("Enter employee ID: ").strip().upper()
    employee_name = input("Enter employee name: ").strip()

    if employee_id == "" or employee_name == "":
        print("Employee ID and name cannot be empty!")
        return

    if employee_id in employees:
        print("Employee ID already exists!")
        return

    if save_employee(employee_id, employee_name):
        employees[employee_id] = {
            "name": employee_name,
            "sales_goals": {}
        }

        print("\nEmployee registered successfully!")
        print(f"Employee ID: {employee_id}")
        print(f"Employee Name: {employee_name}")

    else:
        print("Failed to save employee to database!")

# Display all registered employees
def display_all_employees(employees):
    if len(employees) == 0:
        print("No employees registered!")
        return

    print("\n" + "=" * 50)
    print("REGISTERED EMPLOYEES".center(50))
    print("=" * 50)

    print(f"{'Employee ID':<20}{'Employee Name':<30}")
    print("-" * 50)

    for employee_id, employee in sorted(employees.items()):
        print(
            f"{employee_id:<20}"
            f"{employee['name']:<30}"
        )

    print("-" * 50)
    print(f"Total employees: {len(employees)}")

# Set or update an employee's daily sales goal
def set_employee_sales_goal(employees):
    if len(employees) == 0:
        print("No employees registered!")
        return

    display_all_employees(employees)

    employee_id = input("Enter employee ID: ").strip().upper()

    if employee_id not in employees:
        print("Employee not found!")
        return

    date = get_valid_date()

    try:
        sales_goal = float(input("Enter employee sales goal: $"))

    except ValueError:
        print("Please enter a valid number!")
        return

    if not math.isfinite(sales_goal) or round(sales_goal, 2) <= 0:
        print("Sales goal must be greater than zero!")
        return

    sales_goal = round(sales_goal, 2)

    if date in employees[employee_id]["sales_goals"]:
        old_goal = employees[employee_id]["sales_goals"][date]

        print(f"Existing sales goal: ${old_goal:.2f}")

        confirmation = input(
            "Replace existing goal? (Y/N): "
        ).strip().lower()

        if confirmation != "y":
            print("Goal update cancelled.")
            return

    if save_employee_sales_goal(employee_id, date, sales_goal):

        employees[employee_id]["sales_goals"][date] = sales_goal

        print("\nEmployee sales goal updated successfully!")
        print(f"Employee: {employees[employee_id]['name']}")
        print(f"Date: {date}")
        print(f"Sales goal: ${sales_goal:.2f}")

    else:
        print("Failed to save employee sales goal!")

# Get transactions for a specific employee and date
def get_employee_transactions(transactions, employee_id, date):
    employee_transactions = []

    for transaction in transactions:
        if (transaction["employee_id"].strip().upper() == employee_id and transaction["date"] == date):
            employee_transactions.append(transaction)

    return employee_transactions


# Calculate employee performance
def calculate_employee_performance(transactions, employees, employee_id, date):
    if employee_id not in employees:
        return None

    employee = employees[employee_id]

    employee_transactions = get_employee_transactions(transactions, employee_id, date)

    total_sales = calculate_total_net_sales(employee_transactions)

    total_transactions = len(employee_transactions)

    total_units = calculate_total_units_sold(employee_transactions)

    atv = average_transaction_value(total_sales, total_transactions)

    upt = units_per_transaction(total_units, total_transactions)

    sales_goal = employee["sales_goals"].get(date)

    if sales_goal is None:
        achievement = None
    else:
        achievement = goal_achievement(total_sales, sales_goal)

    performance = {
        "employee_id": employee_id,
        "name": employee["name"],
        "total_sales": total_sales,
        "total_transactions": total_transactions,
        "total_units": total_units,
        "atv": atv,
        "upt": upt,
        "sales_goal": sales_goal,
        "goal_achievement": achievement
    }

    return performance

# Calculate performance for all registered employees
def calculate_all_employee_performance(transactions, employees, date):
    all_performance = []

    for employee_id in employees:
        performance = calculate_employee_performance(transactions, employees, employee_id, date)

        all_performance.append(performance)

    return all_performance
# Display performance for all employees
def display_all_employee_performance(transactions, employees):
    if len(employees) == 0:
        print("No employees registered!")
        return

    date = get_valid_date()

    all_performance = calculate_all_employee_performance(transactions, employees, date)

    print("\n" + "=" * 115)
    print("EMPLOYEE PERFORMANCE REPORT".center(115))
    print("=" * 115)

    print(f"Date: {date}")
    print("-" * 115)

    print(
        f"{'ID':<12}"
        f"{'Name':<18}"
        f"{'Sales':>13}"
        f"{'Trans.':>8}"
        f"{'Units':>8}"
        f"{'ATV':>12}"
        f"{'UPT':>8}"
        f"{'Goal':>16}"
        f"{'Achieved':>20}"
    )

    print("-" * 115)

    for performance in all_performance:
        sales_goal = performance["sales_goal"]
        achievement = performance["goal_achievement"]
        atv = performance["atv"]
        upt = performance["upt"]

        if sales_goal is None:
            goal_display = "N/A"
        else:
            goal_display = f"${sales_goal:.2f}"

        if achievement is None:
            achievement_display = "N/A"
        else:
            achievement_display = f"{achievement:.2f}%"

        if atv is None:
            atv_display = "N/A"
        else:
            atv_display = f"${atv:.2f}"

        if upt is None:
            upt_display = "N/A"
        else:
            upt_display = f"{upt:.2f}"

        sales_display = f"${performance['total_sales']:.2f}"

        print(
            f"{performance['employee_id'][:12]:<12}"
            f"{performance['name'][:18]:<18}"
            f"{sales_display:>13}"
            f"{performance['total_transactions']:>8}"
            f"{performance['total_units']:>8}"
            f"{atv_display:>12}"
            f"{upt_display:>8}"
            f"{goal_display:>16}"
            f"{achievement_display:>20}"
        )

    print("-" * 115)

    total_employee_sales = 0

    for performance in all_performance:
        total_employee_sales += performance["total_sales"]

    print(f"Total registered employees: {len(employees)}")
    print(f"Total employee sales: ${total_employee_sales:.2f}")

    print("=" * 115)

# Calculate employee sales leaderboard
def calculate_employee_leaderboard(transactions, employees, date):
    all_performance = calculate_all_employee_performance(transactions, employees, date)

    leaderboard = sorted(all_performance,key=lambda employee: employee["total_sales"],reverse=True)

    return leaderboard


# Display employee sales leaderboard
def display_employee_leaderboard(transactions, employees):
    if len(employees) == 0:
        print("No employees registered!")
        return

    date = get_valid_date()

    leaderboard = calculate_employee_leaderboard(transactions, employees, date)

    print("\n" + "=" * 75)
    print("EMPLOYEE SALES LEADERBOARD".center(75))
    print("=" * 75)

    print(f"Date: {date}")
    print("-" * 75)

    print(
        f"{'Rank':<8}"
        f"{'ID':<15}"
        f"{'Employee':<22}"
        f"{'Sales':>15}"
        f"{'Transactions':>15}"
    )

    print("-" * 75)

    for rank, employee in enumerate(leaderboard, start=1):
        sales_display = f"${employee['total_sales']:.2f}"

        print(
            f"{rank:<8}"
            f"{employee['employee_id'][:15]:<15}"
            f"{employee['name'][:22]:<22}"
            f"{sales_display:>15}"
            f"{employee['total_transactions']:>15}"
        )

    print("=" * 75)

# Manage employee performance menu
def manage_employee_performance(transactions, employees):
    while True:
        display_employee_menu()

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            register_employee(employees)

        elif choice == "2":
            display_all_employees(employees)

        elif choice == "3":
            set_employee_sales_goal(employees)

        elif choice == "4":
            display_all_employee_performance(
                transactions, employees
            )

        elif choice == "5":
            display_employee_leaderboard(
                transactions, employees
            )

        elif choice == "6":
            break

        else:
            print("Invalid choice! Please try again.")

# option 5 Store sales goal


# Option 5: Store Sales Goals

def display_store_sales_goal_menu():
    print("\n" + "=" * 60)
    print("STORE SALES GOALS".center(60))
    print("=" * 60)

    print("1. Set Daily Store Sales Goal")
    print("2. View Daily Store Sales Goal")
    print("3. View Goal Achievement")
    print("4. View Remaining Sales to Goal")
    print("5. View Sales Goal History")
    print("0. Return to Main Menu")

    print("-" * 60)


# Set or update a daily store sales goal
def set_store_sales_goal(store_sales_goals):
    date = get_valid_date()

    try:
        sales_goal = float(input("Enter store sales goal: $"))

    except ValueError:
        print("Please enter a valid number!")
        return

    if not math.isfinite(sales_goal) or round(sales_goal, 2) <= 0:
        print("Sales goal must be greater than zero!")
        return

    sales_goal = round(sales_goal, 2)

    if date in store_sales_goals:
        old_goal = store_sales_goals[date]

        print(f"Existing sales goal: ${old_goal:.2f}")

        confirmation = input(
            "Replace existing goal? (Y/N): "
        ).strip().lower()

        if confirmation != "y":
            print("Goal update cancelled.")
            return

    if save_store_sales_goal(date, sales_goal):

        store_sales_goals[date] = sales_goal

        print("\nStore sales goal updated successfully!")
        print(f"Date: {date}")
        print(f"Store sales goal: ${sales_goal:.2f}")

    else:
        print("Failed to save store sales goal!")


# Retrieve the store sales goal for a specific date
def get_store_sales_goal(store_sales_goals, date):
    return store_sales_goals.get(date)

# Display the daily store sales goal
def display_daily_store_sales_goal(store_sales_goals):
    date = get_valid_date()

    sales_goal = get_store_sales_goal(store_sales_goals, date)

    if sales_goal is None:
        print("No sales goal assigned for this date!")
        return

    print("\n" + "=" * 50)
    print("DAILY STORE SALES GOAL".center(50))
    print("=" * 50)

    print(f"Date: {date}")
    print(f"Store sales goal: ${sales_goal:.2f}")

    print("=" * 50)

# Calculate total net sales for a specific date
def calculate_daily_net_sales(transactions, date):
    daily_transactions = []

    for transaction in transactions:
        if transaction["date"] == date:
            daily_transactions.append(transaction)

    return calculate_total_net_sales(daily_transactions)

# Calculate daily store goal achievement
def calculate_store_goal_achievement(
    transactions, store_sales_goals, date):
    sales_goal = get_store_sales_goal(store_sales_goals, date)

    if sales_goal is None:
        return None

    net_sales = calculate_daily_net_sales(transactions, date)

    return goal_achievement(net_sales, sales_goal)

# Display daily store goal achievement
def display_store_goal_achievement(transactions, store_sales_goals):
    date = get_valid_date()

    sales_goal = get_store_sales_goal(store_sales_goals, date)

    if sales_goal is None:
        print("No sales goal assigned for this date!")
        return

    net_sales = calculate_daily_net_sales(transactions, date)

    achievement = calculate_store_goal_achievement(transactions, store_sales_goals, date)

    print("\n" + "=" * 60)
    print("STORE GOAL ACHIEVEMENT".center(60))
    print("=" * 60)

    print(f"Date: {date}")
    print(f"Store sales goal: ${sales_goal:.2f}")
    print(f"Total net sales: ${net_sales:.2f}")
    print(f"Goal achievement: {achievement:.2f}%")

    if achievement >= 100:
        print("Status: Sales goal achieved!")

    else:
        print("Status: Sales goal not achieved yet.")

    print("=" * 60)
# Calculate remaining sales needed to achieve the goal
def calculate_remaining_store_sales(
    transactions, store_sales_goals, date):
    sales_goal = get_store_sales_goal(store_sales_goals, date)

    if sales_goal is None:
        return None

    net_sales = calculate_daily_net_sales(transactions, date)

    remaining_sales = max(0, sales_goal - net_sales)

    return round(remaining_sales, 2)


# Display remaining sales needed
def display_remaining_store_sales(transactions, store_sales_goals):
    date = get_valid_date()

    sales_goal = get_store_sales_goal(store_sales_goals, date)

    if sales_goal is None:
        print("No sales goal assigned for this date!")
        return

    net_sales = calculate_daily_net_sales(transactions, date)

    remaining_sales = calculate_remaining_store_sales(transactions, store_sales_goals, date)

    print("\n" + "=" * 60)
    print("REMAINING SALES TO GOAL".center(60))
    print("=" * 60)

    print(f"Date: {date}")
    print(f"Store sales goal: ${sales_goal:.2f}")
    print(f"Total net sales: ${net_sales:.2f}")
    print(f"Remaining sales: ${remaining_sales:.2f}")

    if remaining_sales == 0:
        exceeded_amount = net_sales - sales_goal

        print("Sales goal achieved!")
        print(f"Amount above goal: ${exceeded_amount:.2f}")

    print("=" * 60)

# Display store sales goal history
def display_store_sales_goal_history(transactions, store_sales_goals):
    if len(store_sales_goals) == 0:
        print("No store sales goals assigned!")
        return

    print("\n" + "=" * 80)
    print("STORE SALES GOAL HISTORY".center(80))
    print("=" * 80)

    print(
        f"{'Date':<15}"
        f"{'Sales Goal':>15}"
        f"{'Net Sales':>15}"
        f"{'Achievement':>15}"
        f"{'Status':>20}"
    )

    print("-" * 80)

    sorted_dates = sorted(store_sales_goals, key=lambda date: datetime.strptime(date, "%m-%d-%Y"),reverse=True)

    for date in sorted_dates:
        sales_goal = store_sales_goals[date]

        net_sales = calculate_daily_net_sales(transactions, date)

        achievement = goal_achievement(net_sales, sales_goal)

        if achievement >= 100:
            status = "Achieved"
        else:
            status = "Not Achieved"

        goal_display = f"${sales_goal:.2f}"
        sales_display = f"${net_sales:.2f}"
        achievement_display = f"{achievement:.2f}%"

        print(
            f"{date:<15}"
            f"{goal_display:>15}"
            f"{sales_display:>15}"
            f"{achievement_display:>15}"
            f"{status:>20}"
        )

    print("-" * 80)
    print(f"Total assigned goals: {len(store_sales_goals)}")
    print("=" * 80)


# Manage store sales goals menu
def manage_store_sales_goals(transactions, store_sales_goals):
    while True:
        display_store_sales_goal_menu()

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            set_store_sales_goal(store_sales_goals)

        elif choice == "2":
            display_daily_store_sales_goal(store_sales_goals)

        elif choice == "3":
            display_store_goal_achievement(transactions, store_sales_goals)

        elif choice == "4":
            display_remaining_store_sales(transactions, store_sales_goals)

        elif choice == "5":
            display_store_sales_goal_history(transactions, store_sales_goals)

        elif choice == "0":
            break

        else:
            print("Invalid choice! Please try again.")


#option 6 work

def display_reports_menu():
    print("\n" + "=" * 60)
    print("REPORTS AND ANALYTICS".center(60))
    print("=" * 60)

    print("1. Daily Sales Report")
    print("2. Weekly Sales Report")
    print("3. Monthly Sales Report")
    print("4. Custom Date Range Report")
    print("0. Return to Main Menu")

    print("-" * 60)

# Calculate sales report for a specific date
def calculate_daily_sales_report(transactions, customer_traffic, date):
    daily_transactions = []

    for transaction in transactions:
        if transaction["date"] == date:
            daily_transactions.append(transaction)

    total_sales = calculate_total_net_sales(daily_transactions)

    total_transactions = len(daily_transactions)

    total_units = calculate_total_units_sold(daily_transactions)

    atv = average_transaction_value(total_sales, total_transactions)

    upt = units_per_transaction(total_units, total_transactions)

    total_traffic = calculate_daily_traffic(customer_traffic, date)

    if total_traffic is None:
        conversion = None
    else:
        conversion = conversion_rate(total_transactions, total_traffic)

    report = {
        "date": date,
        "total_sales": total_sales,
        "total_transactions": total_transactions,
        "total_units": total_units,
        "atv": atv,
        "upt": upt,
        "customer_traffic": total_traffic,
        "conversion": conversion
    }

    return report

# Display daily sales report
def display_daily_sales_report(transactions, customer_traffic):
    date = get_valid_date()

    report = calculate_daily_sales_report(transactions, customer_traffic, date)

    print("\n" + "=" * 60)
    print("DAILY SALES REPORT".center(60))
    print("=" * 60)

    print(f"Date: {report['date']}")
    print("-" * 60)

    print(f"Total Net Sales: ${report['total_sales']:.2f}")
    print(f"Total Transactions: {report['total_transactions']}")
    print(f"Total Units Sold: {report['total_units']}")

    if report["atv"] is None:
        print("Average Transaction Value: N/A")
    else:
        print(f"Average Transaction Value: ${report['atv']:.2f}")

    if report["upt"] is None:
        print("Units Per Transaction: N/A")
    else:
        print(f"Units Per Transaction: {report['upt']:.2f}")

    if report["customer_traffic"] is None:
        print("Customer Traffic: N/A")
    else:
        print(f"Customer Traffic: {report['customer_traffic']}")

    if report["conversion"] is None:
        print("Conversion Rate: N/A")
    else:
        print(f"Conversion Rate: {report['conversion']:.2f}%")

    print("=" * 60)

# Calculate sales report for a date range
def calculate_period_sales_report(transactions, customer_traffic, start_date, end_date):
    period_transactions = []

    for transaction in transactions:
        transaction_date = datetime.strptime(transaction["date"], "%m-%d-%Y").date()

        if start_date <= transaction_date <= end_date:
            period_transactions.append(transaction)

    total_sales = calculate_total_net_sales(period_transactions)

    total_transactions = len(period_transactions)

    total_units = calculate_total_units_sold(period_transactions)

    atv = average_transaction_value(total_sales, total_transactions)

    upt = units_per_transaction(total_units, total_transactions)

    # Calculate total customer traffic for the period
    total_traffic = 0
    traffic_record_found = False

    current_date = start_date

    while current_date <= end_date:
        date_string = current_date.strftime("%m-%d-%Y")

        if date_string in customer_traffic:
            total_traffic += sum(customer_traffic[date_string].values())
            traffic_record_found = True

        current_date += timedelta(days=1)

    if not traffic_record_found:
        total_traffic = None

    if total_traffic is None:
        conversion = None
    else:
        conversion = conversion_rate(total_transactions, total_traffic)

    return {
        "start_date": start_date.strftime("%m-%d-%Y"),
        "end_date": end_date.strftime("%m-%d-%Y"),
        "total_sales": total_sales,
        "total_transactions": total_transactions,
        "total_units": total_units,
        "atv": atv,
        "upt": upt,
        "customer_traffic": total_traffic,
        "conversion": conversion
    }

# Display weekly, monthly, or custom sales report
def display_period_sales_report(
    transactions,
    customer_traffic,
    start_date,
    end_date,
    report_title
):
    report = calculate_period_sales_report(
        transactions,
        customer_traffic,
        start_date,
        end_date
    )

    print("\n" + "=" * 60)
    print(report_title.center(60))
    print("=" * 60)

    print(f"Start Date: {report['start_date']}")
    print(f"End Date:   {report['end_date']}")

    print("-" * 60)

    print(f"Total Net Sales: ${report['total_sales']:.2f}")
    print(f"Total Transactions: {report['total_transactions']}")
    print(f"Total Units Sold: {report['total_units']}")

    if report["atv"] is None:
        print("Average Transaction Value: N/A")
    else:
        print(f"Average Transaction Value: ${report['atv']:.2f}")

    if report["upt"] is None:
        print("Units Per Transaction: N/A")
    else:
        print(f"Units Per Transaction: {report['upt']:.2f}")

    if report["customer_traffic"] is None:
        print("Customer Traffic: N/A")
    else:
        print(f"Customer Traffic: {report['customer_traffic']}")

    if report["conversion"] is None:
        print("Conversion Rate: N/A")
    else:
        print(f"Conversion Rate: {report['conversion']:.2f}%")

    print("=" * 60)


# Display weekly sales report
def display_weekly_sales_report(transactions, customer_traffic):
    selected_date = get_valid_date()

    selected_date = datetime.strptime(selected_date, "%m-%d-%Y").date()

    # Sunday = 0, Monday = 1, ..., Saturday = 6
    days_since_sunday = (selected_date.weekday() + 1) % 7

    start_date = selected_date - timedelta(days=days_since_sunday)

    end_date = start_date + timedelta(days=6)

    display_period_sales_report(
        transactions,
        customer_traffic,
        start_date,
        end_date,
        "WEEKLY SALES REPORT"
    )

# Display monthly sales report
def display_monthly_sales_report(transactions, customer_traffic):
    selected_date = get_valid_date()

    selected_date = datetime.strptime(selected_date, "%m-%d-%Y").date()

    start_date = selected_date.replace(day=1)

    if selected_date.month == 12:
        next_month = selected_date.replace(
            year=selected_date.year + 1,
            month=1,
            day=1
        )
    else:
        next_month = selected_date.replace(
            month=selected_date.month + 1,
            day=1
        )

    end_date = next_month - timedelta(days=1)

    display_period_sales_report(
        transactions,
        customer_traffic,
        start_date,
        end_date,
        "MONTHLY SALES REPORT"
    )
# Display custom date range sales report
def display_custom_sales_report(transactions, customer_traffic):

    print("\n" + "=" * 60)
    print("CUSTOM DATE RANGE REPORT".center(60))
    print("=" * 60)

    start_date = get_valid_date("Enter start date")
    end_date = get_valid_date("Enter end date")

    start_date = datetime.strptime(
        start_date, "%m-%d-%Y"
    ).date()

    end_date = datetime.strptime(
        end_date, "%m-%d-%Y"
    ).date()

    if start_date > end_date:
        print("Start date cannot be after end date!")
        return

    display_period_sales_report(
        transactions,
        customer_traffic,
        start_date,
        end_date,
        "CUSTOM DATE RANGE REPORT"
    )

# Manage Reports and Analytics
def manage_reports(transactions, customer_traffic):
    while True:
        display_reports_menu()

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            display_daily_sales_report(transactions, customer_traffic)

        elif choice == "2":
            display_weekly_sales_report(transactions, customer_traffic)

        elif choice == "3":
            display_monthly_sales_report(transactions, customer_traffic)

        elif choice == "4":
            display_custom_sales_report(transactions, customer_traffic)

        elif choice == "0":
            break

        else:
            print("Invalid choice! Please try again.")

# option 7 AI assistnat

def display_ai_assistant_menu():
    print("\n" + "=" * 60)
    print("AI BUSINESS ASSISTANT".center(60))
    print("=" * 60)

    print("1. Daily Business Insights")
    print("2. Sales Performance Analysis")
    print("3. Employee Performance Insights")
    print("4. Sales Goal Recommendations")
    print("5. Ask a Business Question")
    print("0. Return to Main Menu")

    print("-" * 60)

# Generate daily business insights
def daily_business_insights(
    transactions, customer_traffic, store_sales_goals
):
    date = get_valid_date()

    report = calculate_daily_sales_report(
        transactions, customer_traffic, date
    )

    sales_goal = get_store_sales_goal(
        store_sales_goals, date
    )

    print("\n" + "=" * 60)
    print("DAILY BUSINESS INSIGHTS".center(60))
    print("=" * 60)

    print(f"Date: {date}")
    print(f"Total Sales: ${report['total_sales']:.2f}")
    print(f"Transactions: {report['total_transactions']}")

    print("-" * 60)
    print("BUSINESS ANALYSIS")

    if report["total_transactions"] == 0:
        print("No sales transactions recorded today.")
        print("Recommendation: Focus on generating sales.")

    if report["customer_traffic"] is None:
        print("Customer traffic data is unavailable.")

    elif report["customer_traffic"] == 0:
        print("No customer traffic recorded.")

    elif report["conversion"] is not None:
        print(f"Conversion Rate: {report['conversion']:.2f}%")

        if report["conversion"] < 10:
            print("Recommendation: Focus on improving conversion.")
        else:
            print("Store conversion performance looks positive.")

    if report["atv"] is not None and report["total_transactions"] > 0:
        print(f"Average Transaction Value: ${report['atv']:.2f}")

    if sales_goal is None:
        print("Store sales goal has not been assigned.")

    else:
        achievement = goal_achievement(
            report["total_sales"], sales_goal
        )

        remaining = max(0, sales_goal - report["total_sales"])

        print(f"Sales Goal: ${sales_goal:.2f}")
        print(f"Goal Achievement: {achievement:.2f}%")
        print(f"Remaining Sales: ${remaining:.2f}")

        if achievement >= 100:
            print("Recommendation: Sales goal achieved!")

        else:
            print("Recommendation: Continue focusing on sales growth.")

    print("=" * 60)

# Analyze sales performance
def sales_performance_analysis(transactions):

    date = get_valid_date()

    daily_transactions = []

    for transaction in transactions:
        if transaction["date"] == date:
            daily_transactions.append(transaction)

    if len(daily_transactions) == 0:
        print("No sales transactions available for this date.")
        return

    hourly_sales = {}

    for transaction in daily_transactions:
        hour = transaction["time"][0:2]

        if hour not in hourly_sales:
            hourly_sales[hour] = 0

        hourly_sales[hour] += transaction["net_sales"]

    best_hour = max(hourly_sales, key=hourly_sales.get)
    worst_hour = min(hourly_sales, key=hourly_sales.get)

    total_sales = calculate_total_net_sales(daily_transactions)

    print("\n" + "=" * 60)
    print("SALES PERFORMANCE ANALYSIS".center(60))
    print("=" * 60)

    print(f"Date: {date}")
    print(f"Total Net Sales: ${total_sales:.2f}")
    print(f"Total Transactions: {len(daily_transactions)}")

    print("-" * 60)
    print("HOURLY SALES PERFORMANCE")

    for hour, sales in (

            sorted(hourly_sales.items())):
        print(f"{hour}:00 - ${sales:.2f}")

    print("-" * 60)

    print(f"Best Performing Hour: {best_hour}:00")
    print(f"Sales: ${hourly_sales[best_hour]:.2f}")

    print(f"Worst Performing Hour: {worst_hour}:00")
    print(f"Sales: ${hourly_sales[worst_hour]:.2f}")

    print("=" * 60)

# Generate employee performance insights
def employee_performance_insights(
    transactions, employees
):

    if len(employees) == 0:
        print("No employees registered!")
        return

    date = get_valid_date()

    leaderboard = calculate_employee_leaderboard(
        transactions, employees, date
    )

    print("\n" + "=" * 60)
    print("EMPLOYEE PERFORMANCE INSIGHTS".center(60))
    print("=" * 60)

    if len(leaderboard) == 0:
        print("No employee performance data available.")
        return

    top_employee = leaderboard[0]

    print(f"Date: {date}")
    print(f"Total Employees: {len(employees)}")

    print("-" * 60)

    print("TOP PERFORMING EMPLOYEE")
    print(f"Name: {top_employee['name']}")
    print(f"Employee ID: {top_employee['employee_id']}")
    print(f"Total Sales: ${top_employee['total_sales']:.2f}")
    print(f"Transactions: {top_employee['total_transactions']}")

    print("-" * 60)

    if top_employee["total_sales"] > 0:
        print("Recommendation: Recognize the top-performing employee.")
    else:
        print("No employee sales recorded for this date.")

    print("=" * 60)

# Generate sales goal recommendations
def sales_goal_recommendations(
    transactions, store_sales_goals
):

    date = get_valid_date()

    sales_goal = get_store_sales_goal(
        store_sales_goals, date
    )

    if sales_goal is None:
        print("No sales goal assigned for this date!")
        print("Please set a store sales goal first.")
        return

    total_sales = calculate_daily_net_sales(
        transactions, date
    )

    achievement = goal_achievement(
        total_sales, sales_goal
    )

    remaining = calculate_remaining_store_sales(
        transactions, store_sales_goals, date
    )

    print("\n" + "=" * 60)
    print("SALES GOAL RECOMMENDATIONS".center(60))
    print("=" * 60)

    print(f"Date: {date}")
    print(f"Sales Goal: ${sales_goal:.2f}")
    print(f"Current Sales: ${total_sales:.2f}")
    print(f"Goal Achievement: {achievement:.2f}%")
    print(f"Remaining Sales: ${remaining:.2f}")

    print("-" * 60)

    if achievement >= 100:
        print("Congratulations! Your store achieved its sales goal.")
        print("Recommendation: Maintain current performance.")

    elif achievement >= 75:
        print("Your store is close to achieving its goal.")
        print("Recommendation: Focus on closing more sales.")

    elif achievement >= 40:
        print("Your store needs additional sales growth.")
        print("Recommendation: Focus on customer engagement.")

    else:
        print("Your store is significantly below its sales goal.")
        print("Recommendation: Focus on improving conversion and ATV.")

    print("=" * 60)


# Ask a business question

def ask_business_question(
    transactions,
    customer_traffic,
    employees,
    store_sales_goals
):

    print("\n" + "=" * 60)
    print("ASK YOUR BUSINESS ASSISTANT".center(60))
    print("=" * 60)

    question = input(
        "What would you like to know? "
    ).strip().lower()

    if question == "":
        print("Please enter a question.")
        return

    print("\nAnalyzing your question...")

    # Employee-related questions
    employee_keywords = [
        "employee", "staff", "worker", "workers",
        "salesperson", "salespeople", "associate",
        "team member", "top performer"
    ]

    # Sales goal-related questions
    goal_keywords = [
        "goal", "target", "quota", "remaining sales",
        "reach my goal", "meet my target"
    ]

    # Customer traffic and conversion questions
    traffic_keywords = [
        "traffic", "conversion", "customer",
        "customers", "visitors", "foot traffic"
    ]

    # Hourly sales questions
    hourly_keywords = [
        "hour", "hourly", "time", "busiest",
        "best hour", "slowest hour"
    ]

    # Identify the question category
    if any(word in question for word in employee_keywords):

        employee_performance_insights(
            transactions, employees
        )

    elif any(word in question for word in goal_keywords):

        sales_goal_recommendations(
            transactions, store_sales_goals
        )

    elif any(word in question for word in traffic_keywords):

        daily_business_insights(
            transactions,
            customer_traffic,
            store_sales_goals
        )

    elif any(word in question for word in hourly_keywords):

        sales_performance_analysis(transactions)

    elif "sales" in question or "performance" in question:

        sales_performance_analysis(transactions)

    else:

        print("\nI could not understand your question.")

        print("\nTry asking questions about:")
        print("- Sales performance")
        print("- Employee performance")
        print("- Sales goals")
        print("- Customer traffic")
        print("- Hourly sales")

    print("\nThank you for using the Business Assistant!")

# Manage AI Business Assistant
def manage_ai_business_assistant(
    transactions,
    customer_traffic,
    employees,
    store_sales_goals
):

    while True:
        display_ai_assistant_menu()

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            daily_business_insights(
                transactions,
                customer_traffic,
                store_sales_goals
            )

        elif choice == "2":
            sales_performance_analysis(transactions)

        elif choice == "3":
            employee_performance_insights(
                transactions, employees
            )

        elif choice == "4":
            sales_goal_recommendations(
                transactions, store_sales_goals
            )

        elif choice == "5":
            ask_business_question(
                transactions,
                customer_traffic,
                employees,
                store_sales_goals
            )

        elif choice == "0":
            break

        else:
            print("Invalid choice! Please try again.")



if __name__ == "__main__":
    print("=" * 50)
    print("RETAIL MANAGEMENT SYSTEM".center(50))
    print("=" * 50)
    print("Welcome to Retail Management!")

    initialize_database()

    transactions = load_transactions()
    customer_traffic = load_customer_traffic()
    employees = load_employees()
    store_sales_goals = load_store_sales_goals()
    tax_rate = 0.10


    while True:
        display_menu()
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            today = datetime.now().strftime("%m-%d-%Y")

            todays_transactions = []

            for transaction in transactions:
                if transaction["date"] == today:
                    todays_transactions.append(transaction)

            todays_traffic = calculate_daily_traffic(customer_traffic, today)

            todays_sales_goal = get_store_sales_goal(store_sales_goals, today)

            display_store_dashboard(todays_transactions, todays_traffic, todays_sales_goal)

        elif choice == "2":
            manage_sales_transactions(transactions, tax_rate, employees)

        elif choice == "3":
            manage_customer_traffic(transactions, customer_traffic)

        elif choice == "4":
            manage_employee_performance(transactions, employees)

        elif choice == "5":
            manage_store_sales_goals(transactions, store_sales_goals)

        elif choice == "6":
            manage_reports(transactions, customer_traffic)

        elif choice == "7":
            manage_ai_business_assistant(transactions, customer_traffic, employees, store_sales_goals)

        elif choice == "0":
            print("Thank you!")
            break
        else:
            print("\nInvalid input! Please select a valid option between 0 and 7.\n")


