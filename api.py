from datetime import datetime, timedelta
from calendar import monthrange
import math
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from contextlib import asynccontextmanager
from pydantic import StrictInt
from uuid import uuid4
import random


from database import (
    initialize_database,
    load_employees,
    load_transactions,
    load_customer_traffic,
    load_store_sales_goals,
    save_employee,
    save_employee_sales_goal,
    save_store_sales_goal,
    save_customer_traffic,
    save_transaction
)


from main import (
    calculate_total_net_sales,
    calculate_total_units_sold,
    calculate_daily_traffic,
    conversion_rate,
    average_transaction_value,
    units_per_transaction,
    goal_achievement,
    hourly_sales_tracking,
    calculate_employee_performance,
    calculate_all_employee_performance,
    calculate_employee_leaderboard,
    calculate_daily_sales_report,
    calculate_period_sales_report,
    get_store_sales_goal,
    calculate_daily_net_sales,
    calculate_remaining_store_sales,
    calculate_daily_transactions,
    calculate_daily_conversion,
    calculate_hourly_traffic,
    calculate_hourly_transactions,
    calculate_hourly_conversion
    )

@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield


app = FastAPI(
    title="Retail Management System API",
    description="Backend API for retail management and analytics",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/")
def home():
    return {
        "application": "Retail Management System",
        "status": "Running",
        "version": "1.0.0"
    }

@app.get("/employees")
def get_employees():

    employees = load_employees()

    return {
        "total_employees": len(employees),
        "employees": employees

    }
# Pydantic model- to validate variables

class EmployeeCreate(BaseModel):
    employee_id: str
    name: str
class EmployeeSalesGoal(BaseModel):
    sales_goal: float
class StoreSalesGoal(BaseModel):
    sales_goal: float
class CustomerTraffic(BaseModel):
    traffic: StrictInt
class TransactionProduct(BaseModel):
    name: str
    unit_price: float
    quantity: StrictInt

# Request model for AI Business Assistant

class BusinessQuestion(BaseModel):
    question: str
    date: str


class TransactionCreate(BaseModel):
    employee_id: str
    products: list[TransactionProduct]
    discount: float = 0.0

# Employee POST endpoint

@app.post("/employees", status_code=201)
def register_employee(employee: EmployeeCreate):

    employee_id = employee.employee_id.strip().upper()
    name = employee.name.strip()

    if not employee_id or not name:
        raise HTTPException(
            status_code=400,
            detail="Employee ID and name cannot be empty."
        )

    employees = load_employees()

    if employee_id in employees:
        raise HTTPException(
            status_code=409,
            detail="Employee ID already exists."
        )

    if not save_employee(employee_id, name):

        if employee_id in load_employees():
            raise HTTPException(
                status_code=409,
                detail="Employee ID already exists."
            )

        raise HTTPException(
            status_code=500,
            detail="Failed to save employee."
        )

    return {
        "message": "Employee registered successfully.",
        "employee": {
            "employee_id": employee_id,
            "name": name,
            "sales_goals": {}
        }
    }

#set employees sales goal

@app.put("/employees/{employee_id}/sales-goals/{date}")
def set_employee_sales_goal(
    employee_id: str,
    date: str,
    goal: EmployeeSalesGoal
):


    employee_id = employee_id.strip().upper()

    # Check whether employee exists
    employees = load_employees()

    if employee_id not in employees:
        raise HTTPException(
            status_code=404,
            detail="Employee not found."
        )

    # Validate date
    try:
        parsed_date = datetime.strptime(date, "%m-%d-%Y")

        if parsed_date.strftime("%m-%d-%Y") != date:
            raise ValueError

    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid date. Use MM-DD-YYYY format."
        )

    # Validate sales goal
    sales_goal = round(goal.sales_goal, 2)

    if not math.isfinite(sales_goal) or sales_goal <= 0:
        raise HTTPException(
            status_code=400,
            detail="Sales goal must be a positive finite number."
        )

    # Save or update employee sales goal
    if not save_employee_sales_goal(
        employee_id,
        date,
        sales_goal
    ):
        raise HTTPException(
            status_code=500,
            detail="Failed to save employee sales goal."
        )

    # Return successful response
    return {
        "message": "Employee sales goal saved successfully.",
        "employee_id": employee_id,
        "employee_name": employees[employee_id]["name"],
        "date": date,
        "sales_goal": sales_goal
    }

@app.get("/transactions")
def get_transactions():
    transactions = load_transactions()

    return {
        "total_transactions": len(transactions),
        "transactions": transactions
    }

# Transaction checkout POST endpoint

@app.post("/transactions", status_code=201)
def create_transaction(data: TransactionCreate):

    # Validate employee
    employee_id = data.employee_id.strip().upper()
    employees = load_employees()

    if employee_id not in employees:
        raise HTTPException(
            status_code=404,
            detail="Employee not found."
        )

    # Validate shopping cart
    if not data.products:
        raise HTTPException(
            status_code=400,
            detail="Cannot checkout with an empty cart."
        )

    # Initialize transaction variables
    products = []
    subtotal = 0.0
    total_items = 0
    tax_rate = 0.10

    # Validate and process each product
    for product in data.products:

        name = product.name.strip()
        unit_price = round(product.unit_price, 2)
        quantity = product.quantity

        if not name:
            raise HTTPException(
                status_code=400,
                detail="Product name cannot be empty."
            )

        if not math.isfinite(unit_price) or unit_price <= 0:
            raise HTTPException(
                status_code=400,
                detail="Product price must be positive and finite."
            )

        if quantity <= 0:
            raise HTTPException(
                status_code=400,
                detail="Product quantity must be positive."
            )

        subtotal += unit_price * quantity
        total_items += quantity

        products.append({
            "name": name,
            "unit_price": unit_price,
            "quantity": quantity
        })

    # Calculate subtotal
    subtotal = round(subtotal, 2)

    if not math.isfinite(subtotal):
        raise HTTPException(
            status_code=400,
            detail="Transaction subtotal is too large."
        )

    # Validate discount
    discount = data.discount

    if (
        not math.isfinite(discount)
        or discount < 0
        or discount > subtotal
    ):
        raise HTTPException(
            status_code=400,
            detail="Discount must be between zero and subtotal."
        )

    discount = round(discount, 2)

    # Calculate transaction amounts
    net_sales = round(subtotal - discount, 2)
    tax = round(net_sales * tax_rate, 2)
    final_amount = round(net_sales + tax, 2)

    if not math.isfinite(final_amount):
        raise HTTPException(
            status_code=400,
            detail="Final amount is too large."
        )

    # Generate transaction ID, date and time
    transaction_id = f"TXN-{uuid4().hex.upper()}"
    current_datetime = datetime.now()

    # Create transaction dictionary
    transaction = {
        "transaction_id": transaction_id,
        "employee_id": employee_id,
        "date": current_datetime.strftime("%m-%d-%Y"),
        "time": current_datetime.strftime("%H:%M"),
        "products": products,
        "total_items": total_items,
        "subtotal": subtotal,
        "discount": discount,
        "net_sales": net_sales,
        "tax": tax,
        "final_amount": final_amount
    }

    # Save transaction to SQLite
    if not save_transaction(transaction):
        raise HTTPException(
            status_code=500,
            detail="Failed to save transaction."
        )

    # Return transaction receipt
    return {
        "message": "Transaction completed successfully.",
        "employee_name": employees[employee_id]["name"],
        "transaction": transaction
    }

@app.get("/customer-traffic")
def get_customer_traffic():
    customer_traffic = load_customer_traffic()

    return {
        "customer_traffic": customer_traffic
    }
@app.put("/customer-traffic/{date}/{hour}")
def set_customer_traffic(
    date: str,
    hour: str,
    data: CustomerTraffic
):

    # Validate date
    try:
        parsed_date = datetime.strptime(date, "%m-%d-%Y")

        if parsed_date.strftime("%m-%d-%Y") != date:
            raise ValueError

    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid date. Use MM-DD-YYYY format."
        )

    # Validate hour
    valid_hours = []

    for h in range(24):
        valid_hours.append(f"{h:02d}")

    if hour not in valid_hours:
        raise HTTPException(
            status_code=400,
            detail="Invalid hour. Use 00 to 23."
        )

    # Validate customer traffic
    traffic = data.traffic

    if traffic < 0:
        raise HTTPException(
            status_code=400,
            detail="Customer traffic cannot be negative."
        )

    # Load existing transactions
    transactions = load_transactions()

    # Count transactions for the selected date and hour
    hourly_transactions = 0

    for transaction in transactions:

        if (
            transaction["date"] == date
            and transaction["time"][:2] == hour
        ):
            hourly_transactions += 1

    # Validate traffic against transaction count
    if traffic < hourly_transactions:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Customer traffic cannot be less than "
                f"the transaction count ({hourly_transactions})."
            )
        )

    # Save or update customer traffic
    if not save_customer_traffic(date, hour, traffic):
        raise HTTPException(
            status_code=500,
            detail="Failed to save customer traffic."
        )

    # Return successful response
    return {
        "message": "Customer traffic saved successfully.",
        "date": date,
        "hour": hour,
        "customer_traffic": traffic,
        "hourly_transactions": hourly_transactions
    }

@app.get("/store-sales-goals")
def get_store_sales_goals():
    store_sales_goals = load_store_sales_goals()

    return {
        "store_sales_goals": store_sales_goals
    }

@app.put("/store-sales-goals/{date}")
def set_store_sales_goal(date: str, goal: StoreSalesGoal):

    # Validate date
    try:
        parsed_date = datetime.strptime(date, "%m-%d-%Y")

        if parsed_date.strftime("%m-%d-%Y") != date:
            raise ValueError

    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid date. Use MM-DD-YYYY format."
        )

    # Validate sales goal
    sales_goal = round(goal.sales_goal, 2)

    if not math.isfinite(sales_goal) or sales_goal <= 0:
        raise HTTPException(
            status_code=400,
            detail="Sales goal must be a positive finite number."
        )

    # Save or update store sales goal
    if not save_store_sales_goal(date, sales_goal):
        raise HTTPException(
            status_code=500,
            detail="Failed to save store sales goal."
        )

    # Return successful response
    return {
        "message": "Store sales goal saved successfully.",
        "date": date,
        "sales_goal": sales_goal
    }


# Store Dashboard GET endpoint

@app.get("/dashboard/{date}")
def get_store_dashboard(date: str):

    # Validate date
    try:
        valid_date = datetime.strptime(date, "%m-%d-%Y")

        if valid_date.strftime("%m-%d-%Y") != date:
            raise ValueError

    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid date. Use MM-DD-YYYY format."
        )

    # Load data from SQLite database
    transactions = load_transactions()
    customer_traffic = load_customer_traffic()
    store_sales_goals = load_store_sales_goals()

    # Get transactions for the selected date
    daily_transactions = []

    for transaction in transactions:
        if transaction["date"] == date:
            daily_transactions.append(transaction)

    # Calculate total net sales
    total_net_sales = calculate_total_net_sales(
        daily_transactions
    )

    # Calculate total transactions
    total_transactions = len(daily_transactions)

    # Calculate total units sold
    total_units = calculate_total_units_sold(
        daily_transactions
    )

    # Calculate daily customer traffic
    daily_traffic = calculate_daily_traffic(
        customer_traffic, date
    )

    # Calculate conversion rate
    if daily_traffic is None:
        conversion = None
    else:
        conversion = conversion_rate(
            total_transactions, daily_traffic
        )

    # Calculate average transaction value
    atv = average_transaction_value(
        total_net_sales, total_transactions
    )

    # Calculate units per transaction
    upt = units_per_transaction(
        total_units, total_transactions
    )

    # Get store sales goal
    sales_goal = store_sales_goals.get(date)

    # Calculate goal achievement
    achievement = goal_achievement(
        total_net_sales, sales_goal
    )

    # Calculate hourly sales
    hourly_sales = hourly_sales_tracking(
        daily_transactions
    )

    hourly_totals = {}

    for hour, sales in sorted(hourly_sales.items()):
        hourly_totals[hour] = round(sum(sales), 2)

    # Return dashboard data
    return {
        "date": date,
        "total_net_sales": round(total_net_sales, 2),
        "total_transactions": total_transactions,
        "total_units_sold": total_units,
        "customer_traffic": daily_traffic,
        "conversion_rate": round(conversion, 2) if conversion is not None else None,
        "atv": round(atv, 2) if atv is not None else None,
        "upt": round(upt, 2) if upt is not None else None,
        "store_sales_goal": sales_goal,
        "goal_achievement": round(achievement, 2) if achievement is not None else None,
        "hourly_sales": hourly_totals
    }


# All Employee Performance GET endpoint

@app.get("/employees/performance/{date}")
def get_all_employee_performance(date: str):

    # Validate date
    try:
        valid_date = datetime.strptime(date, "%m-%d-%Y")

        if valid_date.strftime("%m-%d-%Y") != date:
            raise ValueError

    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid date. Use MM-DD-YYYY format."
        )

    # Load data from SQLite
    transactions = load_transactions()
    employees = load_employees()

    # Calculate performance using existing function
    performance = calculate_all_employee_performance(
        transactions, employees, date
    )

    # Return employee performance
    return {
        "date": date,
        "total_employees": len(employees),
        "employee_performance": performance
    }

# Individual Employee Performance GET endpoint

@app.get("/employees/{employee_id}/performance/{date}")
def get_employee_performance(employee_id: str, date: str):

    # Normalize employee ID
    employee_id = employee_id.strip().upper()

    # Validate date
    try:
        valid_date = datetime.strptime(date, "%m-%d-%Y")

        if valid_date.strftime("%m-%d-%Y") != date:
            raise ValueError

    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid date. Use MM-DD-YYYY format."
        )

    # Load data from SQLite
    transactions = load_transactions()
    employees = load_employees()

    # Check whether employee exists
    if employee_id not in employees:
        raise HTTPException(
            status_code=404,
            detail="Employee not found."
        )

    # Calculate individual employee performance
    performance = calculate_employee_performance(
        transactions, employees, employee_id, date
    )

    # Return individual employee performance
    return {
        "date": date,
        "employee_performance": performance
    }

# Employee Leaderboard GET endpoint

@app.get("/employees/leaderboard/{date}")
def get_employee_leaderboard(date: str):

    # Validate date
    try:
        valid_date = datetime.strptime(date, "%m-%d-%Y")

        if valid_date.strftime("%m-%d-%Y") != date:
            raise ValueError

    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid date. Use MM-DD-YYYY format."
        )

    # Load data from SQLite
    transactions = load_transactions()
    employees = load_employees()

    # Calculate leaderboard using existing function
    leaderboard = calculate_employee_leaderboard(
        transactions, employees, date
    )

    # Assign rank to each employee
    ranked_employees = []

    for rank, employee in enumerate(leaderboard, start=1):

        ranked_employees.append({
            "rank": rank,
            **employee
        })

    # Return employee leaderboard
    return {
        "date": date,
        "total_employees": len(employees),
        "leaderboard": ranked_employees
    }


# Validate date for report endpoints(so dont need to write 4times same code)

def validate_report_date(date: str):

    try:
        valid_date = datetime.strptime(date, "%m-%d-%Y")

        if valid_date.strftime("%m-%d-%Y") != date:
            raise ValueError

        return valid_date.date()

    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid date. Use MM-DD-YYYY format."
        )


# Daily Sales Report GET endpoint

@app.get("/reports/daily/{date}")
def get_daily_sales_report(date: str):

    # Validate date
    validate_report_date(date)

    # Load data from SQLite
    transactions = load_transactions()
    customer_traffic = load_customer_traffic()

    # Calculate daily report using existing function
    report = calculate_daily_sales_report(
        transactions,
        customer_traffic,
        date
    )

    # Return daily sales report
    return {
        "report_type": "Daily Sales Report",
        **report
    }

# Weekly Sales Report GET endpoint

@app.get("/reports/weekly/{date}")
def get_weekly_sales_report(date: str):

    # Validate and convert date
    selected_date = validate_report_date(date)

    # Calculate the number of days since Sunday
    days_since_sunday = (selected_date.weekday() + 1) % 7

    # Calculate the start and end of the week
    start_date = selected_date - timedelta(
        days=days_since_sunday
    )

    end_date = start_date + timedelta(days=6)

    # Load data from SQLite
    transactions = load_transactions()
    customer_traffic = load_customer_traffic()

    # Calculate weekly sales report
    report = calculate_period_sales_report(
        transactions,
        customer_traffic,
        start_date,
        end_date
    )

    # Return weekly sales report
    return {
        "report_type": "Weekly Sales Report",
        **report
    }

# Monthly Sales Report GET endpoint

@app.get("/reports/monthly/{date}")
def get_monthly_sales_report(date: str):

    # Validate and convert date
    selected_date = validate_report_date(date)

    # Calculate the first day of the month
    start_date = selected_date.replace(day=1)

    # Find the number of days in the selected month
    last_day = monthrange(
        selected_date.year,
        selected_date.month
    )[1]

    # Calculate the last day of the month
    end_date = selected_date.replace(day=last_day)

    # Load data from SQLite
    transactions = load_transactions()
    customer_traffic = load_customer_traffic()

    # Calculate monthly sales report
    report = calculate_period_sales_report(
        transactions,
        customer_traffic,
        start_date,
        end_date
    )

    # Return monthly sales report
    return {
        "report_type": "Monthly Sales Report",
        **report
    }

# Custom Date Range Report GET endpoint

@app.get("/reports/custom")
def get_custom_sales_report(
    start_date: str,
    end_date: str
):

    # Validate both dates
    start = validate_report_date(start_date)
    end = validate_report_date(end_date)

    # Ensure start date is not after end date
    if start > end:
        raise HTTPException(
            status_code=400,
            detail="Start date cannot be after end date."
        )

    # Load data from SQLite
    transactions = load_transactions()
    customer_traffic = load_customer_traffic()

    # Calculate custom date range report
    report = calculate_period_sales_report(
        transactions,
        customer_traffic,
        start,
        end
    )

    # Return custom sales report
    return {
        "report_type": "Custom Date Range Report",
        **report
    }

# Daily Business Insights GET endpoint

@app.get("/ai/daily-insights/{date}")
def get_daily_business_insights(date: str):

    # Validate date using existing API helper
    validate_report_date(date)

    # Load data from SQLite
    transactions = load_transactions()
    customer_traffic = load_customer_traffic()
    store_sales_goals = load_store_sales_goals()

    # Calculate daily sales report
    report = calculate_daily_sales_report(
        transactions, customer_traffic, date
    )

    # Get assigned store sales goal
    sales_goal = get_store_sales_goal(
        store_sales_goals, date
    )

    # Store generated insights and recommendations
    insights = []
    recommendations = []

    # Analyze transaction performance
    if report["total_transactions"] == 0:
        insights.append(
            "No sales transactions recorded for this date."
        )

        recommendations.append(
            "Focus on generating sales."
        )

    # Analyze customer traffic and conversion
    if report["customer_traffic"] is None:
        insights.append(
            "Customer traffic data is unavailable."
        )

    elif report["customer_traffic"] == 0:
        insights.append(
            "No customer traffic recorded."
        )

    elif report["conversion"] is not None:

        if report["conversion"] < 10:
            recommendations.append(
                "Focus on improving customer conversion."
            )

        else:
            insights.append(
                "Store conversion performance looks positive."
            )

    else:
        insights.append(
            "Conversion rate could not be calculated."
        )

    # Analyze store sales goal
    achievement = None
    remaining = None

    if sales_goal is None:
        insights.append(
            "Store sales goal has not been assigned."
        )

    else:
        achievement = goal_achievement(
            report["total_sales"], sales_goal
        )

        remaining = calculate_remaining_store_sales(
            transactions, store_sales_goals, date
        )

        if achievement is not None:

            if achievement >= 100:
                recommendations.append(
                    "Sales goal achieved! Maintain performance."
                )

            else:
                recommendations.append(
                    "Continue focusing on sales growth."
                )

    # Return business insights
    return {
        "date": date,
        "report": report,
        "sales_goal": sales_goal,
        "goal_achievement": achievement,
        "remaining_sales": remaining,
        "insights": insights,
        "recommendations": recommendations
    }
# Sales Performance Analysis GET endpoint

@app.get("/ai/sales-analysis/{date}")
def get_sales_performance_analysis(date: str):

    # Validate date
    validate_report_date(date)

    # Load transactions from SQLite
    transactions = load_transactions()

    # Filter transactions for selected date
    daily_transactions = []

    for transaction in transactions:

        if transaction["date"] == date:
            daily_transactions.append(transaction)

    # Calculate total net sales
    total_sales = calculate_total_net_sales(
        daily_transactions
    )

    # Reuse existing hourly sales function
    hourly_sales = hourly_sales_tracking(
        daily_transactions
    )

    # Calculate total sales for each hour
    hourly_totals = {}

    for hour, sales in sorted(hourly_sales.items()):
        hourly_totals[hour] = round(sum(sales), 2)

    # Initialize best and worst performing hours
    best_hour = None
    worst_hour = None
    insights = []

    # Analyze hourly sales performance
    if hourly_totals:

        best_hour = max(
            hourly_totals, key=hourly_totals.get
        )

        worst_hour = min(
            hourly_totals, key=hourly_totals.get
        )

        insights.append(
            f"Highest recorded sales occurred at {best_hour}:00."
        )

        insights.append(
            f"Lowest recorded sales occurred at {worst_hour}:00."
        )

    else:
        insights.append(
            "No sales transactions available for this date."
        )

    # Return sales performance analysis
    return {
        "date": date,
        "total_sales": round(total_sales, 2),
        "total_transactions": len(daily_transactions),
        "hourly_sales": hourly_totals,
        "best_hour": best_hour,
        "worst_hour": worst_hour,
        "insights": insights
    }
# Employee Performance Insights GET endpoint

@app.get("/ai/employee-insights/{date}")
def get_employee_performance_insights(date: str):

    # Validate date
    validate_report_date(date)

    # Load data from SQLite
    transactions = load_transactions()
    employees = load_employees()

    # Reuse existing employee leaderboard function
    leaderboard = calculate_employee_leaderboard(
        transactions, employees, date
    )

    # Initialize employee insights
    top_employee = None
    insights = []
    recommendations = []

    # Check whether employees are registered
    if not leaderboard:
        insights.append(
            "No employees registered."
        )

    # Check whether employees have generated sales
    elif leaderboard[0]["total_sales"] <= 0:
        insights.append(
            "No employee sales recorded for this date."
        )

    else:

        # First employee has the highest sales
        top_employee = leaderboard[0]

        insights.append(
            f"{top_employee['name']} is a top-performing employee."
        )

        recommendations.append(
            "Recognize the top-performing employee."
        )

    # Return employee performance insights
    return {
        "date": date,
        "total_employees": len(employees),
        "top_employee": top_employee,
        "insights": insights,
        "recommendations": recommendations
    }
# Sales Goal Recommendations GET endpoint

@app.get("/ai/goal-recommendations/{date}")
def get_sales_goal_recommendations(date: str):

    # Validate date
    validate_report_date(date)

    # Load data from SQLite
    transactions = load_transactions()
    store_sales_goals = load_store_sales_goals()

    # Get assigned store sales goal
    sales_goal = get_store_sales_goal(
        store_sales_goals, date
    )

    # Calculate daily net sales
    total_sales = calculate_daily_net_sales(
        transactions, date
    )

    # Calculate goal achievement
    achievement = goal_achievement(
        total_sales, sales_goal
    )

    # Calculate remaining sales
    remaining = calculate_remaining_store_sales(
        transactions, store_sales_goals, date
    )

    # Generate recommendations based on performance
    if sales_goal is None:

        status = "No sales goal assigned."

        recommendation = (
            "Please assign a store sales goal first."
        )

    elif achievement is None:

        status = "Unable to calculate goal achievement."

        recommendation = (
            "Verify the recorded sales and sales goal."
        )

    elif achievement >= 100:

        status = "Sales goal achieved!"

        recommendation = (
            "Maintain current performance."
        )

    elif achievement >= 75:

        status = "Store is close to achieving its goal."

        recommendation = (
            "Focus on closing more sales."
        )

    elif achievement >= 40:

        status = "Store needs additional sales growth."

        recommendation = (
            "Focus on customer engagement."
        )

    else:

        status = "Store is significantly below its goal."

        recommendation = (
            "Focus on improving conversion and ATV."
        )

    # Return sales goal recommendations
    return {
        "date": date,
        "total_sales": round(total_sales, 2),
        "sales_goal": sales_goal,
        "goal_achievement": achievement,
        "remaining_sales": remaining,
        "status": status,
        "recommendation": recommendation
    }

# Ask a Business Question POST endpoint

@app.post("/ai/ask")
def ask_ai_business_question(request: BusinessQuestion):

    # Normalize the question
    question = request.question.strip().lower()

    # Get selected date
    date = request.date

    # Validate date
    validate_report_date(date)

    # Check for empty question
    if not question:

        raise HTTPException(
            status_code=400,
            detail="Please enter a business question."
        )

    # Employee-related keywords
    employee_keywords = [
        "employee", "staff", "worker", "workers",
        "salesperson", "salespeople", "associate",
        "team member", "top performer"
    ]

    # Sales goal-related keywords
    goal_keywords = [
        "goal", "target", "quota", "remaining sales",
        "reach my goal", "meet my target"
    ]

    # Customer traffic-related keywords
    traffic_keywords = [
        "traffic", "conversion", "customer",
        "customers", "visitors", "foot traffic"
    ]

    # Hourly sales-related keywords
    hourly_keywords = [
        "hour", "hourly", "time", "busiest",
        "best hour", "slowest hour"
    ]

    # Identify employee-related questions
    if any(word in question for word in employee_keywords):

        category = "Employee Performance"

        answer = get_employee_performance_insights(date)

    # Identify sales goal-related questions
    elif any(word in question for word in goal_keywords):

        category = "Sales Goals"

        answer = get_sales_goal_recommendations(date)

    # Identify customer traffic-related questions
    elif any(word in question for word in traffic_keywords):

        category = "Customer Traffic and Conversion"

        answer = get_daily_business_insights(date)

    # Identify hourly sales-related questions
    elif any(word in question for word in hourly_keywords):

        category = "Hourly Sales"

        answer = get_sales_performance_analysis(date)

    # Identify general sales questions
    elif "sales" in question or "performance" in question:

        category = "Sales Performance"

        answer = get_sales_performance_analysis(date)

    # Handle unsupported questions
    else:

        category = "Unknown"

        answer = {
            "message": "I could not understand your question.",
            "supported_topics": [
                "Sales performance",
                "Employee performance",
                "Sales goals",
                "Customer traffic",
                "Hourly sales"
            ]
        }

    # Return the assistant's response
    return {
        "question": request.question.strip(),
        "date": date,
        "category": category,
        "answer": answer
    }

# Transaction Receipt GET endpoint

@app.get("/transactions/{transaction_id}")
def get_transaction_receipt(transaction_id: str):

    # Normalize transaction ID
    transaction_id = transaction_id.strip().upper()

    # Load transactions from SQLite
    transactions = load_transactions()

    # Search for the requested transaction
    for transaction in transactions:

        if transaction["transaction_id"] == transaction_id:

            # Return complete transaction information
            return {
                "transaction": transaction
            }

    # Handle transaction not found
    raise HTTPException(
        status_code=404,
        detail="Transaction not found."
    )

# Daily Customer Traffic and Conversion GET endpoint

@app.get("/customer-traffic/{date}")
def get_daily_customer_traffic(date: str):

    # Validate date
    validate_report_date(date)

    # Load data from SQLite
    transactions = load_transactions()
    customer_traffic = load_customer_traffic()

    # Calculate daily customer traffic
    daily_traffic = calculate_daily_traffic(
        customer_traffic, date
    )

    # Calculate daily transaction count
    daily_transactions = calculate_daily_transactions(
        transactions, date
    )

    # Calculate daily conversion rate
    conversion = calculate_daily_conversion(
        transactions, customer_traffic, date
    )

    # Get recorded hourly traffic
    hourly_traffic = customer_traffic.get(date, {})

    # Return daily traffic and conversion information
    return {
        "date": date,
        "customer_traffic": daily_traffic,
        "total_transactions": daily_transactions,
        "conversion_rate": conversion,
        "recorded_hours": len(hourly_traffic),
        "hourly_traffic": hourly_traffic
    }

# Hourly Customer Traffic and Conversion GET endpoint

@app.get("/customer-traffic/{date}/hourly")
def get_hourly_customer_traffic(date: str):

    # Validate date
    validate_report_date(date)

    # Load data from SQLite
    transactions = load_transactions()
    customer_traffic = load_customer_traffic()

    # Collect hours with recorded customer traffic
    hours = set(customer_traffic.get(date, {}).keys())

    # Include hours with recorded transactions
    for transaction in transactions:

        if transaction["date"] == date:

            hours.add(transaction["time"][0:2])

    # Store hourly performance information
    hourly_report = []

    # Calculate performance for each recorded hour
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

        # Add hourly information to the report
        hourly_report.append({
            "hour": hour,
            "customer_traffic": traffic,
            "total_transactions": transaction_count,
            "conversion_rate": conversion
        })

    # Return hourly traffic and conversion report
    return {
        "date": date,
        "recorded_hours": len(hourly_report),
        "hourly_report": hourly_report
    }

# Generate Demo Customer Traffic POST endpoint

@app.post("/customer-traffic/{date}/generate")
def generate_demo_customer_traffic(date: str):

    # Validate date
    validate_report_date(date)

    # Load existing data from SQLite
    transactions = load_transactions()
    customer_traffic = load_customer_traffic()

    # Get existing traffic for selected date
    existing_traffic = customer_traffic.get(date, {})

    # Store newly generated traffic
    generated_traffic = {}

    # Generate traffic from 10 AM through 8 PM
    for hour in range(10, 21):

        hour_string = f"{hour:02d}"

        # Preserve existing traffic records
        if hour_string in existing_traffic:
            continue

        # Calculate existing hourly transactions
        hourly_transactions = calculate_hourly_transactions(
            transactions, date, hour_string
        )

        # Ensure traffic is not below transaction count
        minimum_traffic = max(15, hourly_transactions)
        maximum_traffic = max(80, minimum_traffic)

        # Generate random customer traffic
        traffic = random.randint(
            minimum_traffic, maximum_traffic
        )

        # Save generated traffic to SQLite
        saved = save_customer_traffic(
            date, hour_string, traffic
        )

        # Handle database failure
        if not saved:

            raise HTTPException(
                status_code=500,
                detail="Failed to save demo customer traffic."
            )

        # Store successfully generated record
        generated_traffic[hour_string] = traffic

    # Return generation results
    return {
        "message": "Demo customer traffic generation completed.",
        "date": date,
        "generated_hours": len(generated_traffic),
        "generated_traffic": generated_traffic,
        "simulated": True,
        "note": "Existing traffic records were preserved."
    }
# Store Sales Goal History GET endpoint

@app.get("/store-sales-goals/history")
def get_store_sales_goal_history():

    # Load data from SQLite
    transactions = load_transactions()
    store_sales_goals = load_store_sales_goals()

    # Sort dates from newest to oldest
    sorted_dates = sorted(
        store_sales_goals,
        key=lambda date: datetime.strptime(
            date, "%m-%d-%Y"
        ),
        reverse=True
    )

    # Store sales goal history
    history = []

    # Calculate performance for each assigned goal
    for date in sorted_dates:

        sales_goal = get_store_sales_goal(
            store_sales_goals, date
        )

        total_sales = calculate_daily_net_sales(
            transactions, date
        )

        achievement = goal_achievement(
            total_sales, sales_goal
        )

        remaining = calculate_remaining_store_sales(
            transactions, store_sales_goals, date
        )

        # Determine goal status
        if achievement is None:
            status = "Unavailable"

        elif achievement >= 100:
            status = "Achieved"

        else:
            status = "Not Achieved"

        # Add record to goal history
        history.append({
            "date": date,
            "sales_goal": sales_goal,
            "total_sales": round(total_sales, 2),
            "goal_achievement": achievement,
            "remaining_sales": remaining,
            "status": status
        })

    # Return complete store goal history
    return {
        "total_goals": len(history),
        "history": history
    }
# Individual Store Sales Goal GET endpoint

@app.get("/store-sales-goals/{date}")
def get_daily_store_sales_goal(date: str):

    # Validate date
    validate_report_date(date)

    # Load data from SQLite
    transactions = load_transactions()
    store_sales_goals = load_store_sales_goals()

    # Get assigned store sales goal
    sales_goal = get_store_sales_goal(
        store_sales_goals, date
    )

    # Calculate daily net sales
    total_sales = calculate_daily_net_sales(
        transactions, date
    )

    # Calculate goal achievement
    achievement = goal_achievement(
        total_sales, sales_goal
    )

    # Calculate remaining sales
    remaining = calculate_remaining_store_sales(
        transactions, store_sales_goals, date
    )

    # Determine goal status
    if sales_goal is None:
        status = "Not Assigned"

    elif achievement is None:
        status = "Unavailable"

    elif achievement >= 100:
        status = "Achieved"

    else:
        status = "Not Achieved"

    # Return daily store sales goal performance
    return {
        "date": date,
        "sales_goal": sales_goal,
        "total_sales": round(total_sales, 2),
        "goal_achievement": achievement,
        "remaining_sales": remaining,
        "status": status
    }