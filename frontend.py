import streamlit as sl
import requests
import pandas as pd
from datetime import date, datetime
from urllib.parse import quote
import os
from pathlib import Path


# Retrieve backend URL from environment variables
# Use the local FastAPI server as the default
BASE_URL = os.getenv(
    "BACKEND_URL",
    "http://127.0.0.1:3125"
)


# Configure the Streamlit application
sl.set_page_config(
    page_title="Retail Management System",
    page_icon="🏪",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load custom application styling
def load_custom_css():

    # Locate the CSS file inside the assets folder
    css_path = (
        Path(__file__).resolve().parent
        / "assets"
        / "style.css"
    )

    # Check whether the CSS file exists
    if css_path.exists():

        # Read the CSS file
        with open(css_path, "r", encoding="utf-8") as css_file:

            custom_css = css_file.read()

        # Apply the CSS styling to Streamlit
        sl.markdown(
            f"<style>{custom_css}</style>",
            unsafe_allow_html=True
        )


# Apply custom styling to the application
load_custom_css()

# Initialize shopping cart in Streamlit Session State
if "cart" not in sl.session_state:

    sl.session_state["cart"] = []

# Store the most recently completed transaction
if "last_transaction" not in sl.session_state:

    sl.session_state["last_transaction"] = None

# Store the previously searched receipt
if "searched_receipt" not in sl.session_state:

    sl.session_state["searched_receipt"] = None


# Store the last answer from the AI Business Assistant
if "ai_last_answer" not in sl.session_state:

    sl.session_state["ai_last_answer"] = None


# Send a GET request to the FastAPI backend
def get_api_data(endpoint):

    try:
        response = requests.get(
            f"{BASE_URL}{endpoint}",
            timeout=10
        )

        # Check for unsuccessful HTTP responses
        response.raise_for_status()

        # Convert JSON response into Python data
        return response.json()

    except requests.exceptions.RequestException as error:

        sl.error(f"Unable to retrieve data: {error}")

        return None

# Send data to FastAPI using a POST or PUT request
def send_api_data(method, endpoint, data, action):

    try:

        # Send JSON data to the backend
        response = requests.request(
            method,
            f"{BASE_URL}{endpoint}",
            json=data,
            timeout=10
        )

        # Check for HTTP errors
        response.raise_for_status()

        # Return the backend response
        return response.json()

    except requests.exceptions.HTTPError as error:

        # Retrieve the backend error message
        try:

            error_message = response.json().get(
                "detail",
                str(error)
            )

        except (ValueError, AttributeError):

            error_message = str(error)

        # Display the error message
        sl.error(f"{action.capitalize()} failed: {error_message}")

        if response.status_code >= 500 and action == "transaction":

            sl.warning(
                "Check transaction history before retrying."
            )

        return None

    except requests.exceptions.RequestException as error:

        # Handle connection errors and timeouts
        sl.error(f"Unable to confirm {action}: {error}.")

        if action == "transaction":

            sl.warning("Check transaction history before retrying.")

        else:

            sl.warning(
                "Check the saved records before retrying a write."
            )

        return None


# Send data to FastAPI using a POST request
def post_api_data(endpoint, data, action="transaction"):

    return send_api_data(
        "POST", endpoint, data, action
    )


# Send data to FastAPI using a PUT request
def put_api_data(endpoint, data):

    return send_api_data(
        "PUT", endpoint, data, "update"
    )


# Format currency values
def format_currency(value):

    if value is None:
        return "N/A"

    return f"${value:,.2f}"


# Format percentage values
def format_percentage(value):

    if value is None:
        return "N/A"

    return f"{value:.2f}%"


# Format numerical values
def format_number(value, decimals=0):

    if value is None:
        return "N/A"

    return f"{value:,.{decimals}f}"





# Display the Store Dashboard page
def show_store_dashboard():

    sl.header("Store Dashboard")

    sl.write("Monitor your daily store performance.")

    # Allow the user to select a dashboard date
    selected_date = sl.date_input(
        "Select dashboard date",
        value=date.today()
    )

    # Convert date into the format required by FastAPI
    formatted_date = selected_date.strftime("%m-%d-%Y")

    # Retrieve dashboard information from the backend
    dashboard = get_api_data(
        f"/dashboard/{formatted_date}"
    )

    # Stop displaying the dashboard if the request fails
    if dashboard is None:
        return

    sl.divider()

    # First row of performance metrics
    col1, col2, col3 = sl.columns(3)

    col1.metric(
        "Total Net Sales",
        format_currency(dashboard["total_net_sales"])
    )

    col2.metric(
        "Total Transactions",
        format_number(dashboard["total_transactions"])
    )

    col3.metric(
        "Total Units Sold",
        format_number(dashboard["total_units_sold"])
    )

    # Second row of performance metrics
    col4, col5, col6 = sl.columns(3)

    col4.metric(
        "Customer Traffic",
        format_number(dashboard["customer_traffic"])
    )

    col5.metric(
        "Conversion Rate",
        format_percentage(dashboard["conversion_rate"])
    )

    col6.metric(
        "Average Transaction Value (ATV)",
        format_currency(dashboard["atv"])
    )

    # Third row of performance metrics
    col7, col8, col9 = sl.columns(3)

    col7.metric(
        "Units Per Transaction (UPT)",
        format_number(dashboard["upt"], 2)
    )

    col8.metric(
        "Store Sales Goal",
        format_currency(dashboard["store_sales_goal"])
    )

    col9.metric(
        "Goal Achievement",
        format_percentage(dashboard["goal_achievement"])
    )

    sl.divider()

    # Display store sales goal progress
    sl.subheader("Store Sales Goal Progress")

    achievement = dashboard["goal_achievement"]

    if achievement is None:

        sl.info("No store sales goal assigned for this date.")

    else:

        # Streamlit progress bars accept values from 0.0 to 1.0
        progress = min(max(achievement / 100, 0.0), 1.0)

        sl.progress(progress)

        sl.write(
            f"Goal achievement: {achievement:.2f}%"
        )

        if achievement >= 100:

            sl.success("Store sales goal achieved!")

    sl.divider()

    # Display hourly sales performance
    sl.subheader("Hourly Sales Performance")

    hourly_sales = dashboard["hourly_sales"]

    if not hourly_sales:

        sl.info("No hourly sales recorded for this date.")

    else:

        # Convert hourly sales dictionary into chart data
        chart_data = pd.DataFrame(
            [
                {
                    "Hour": f"{hour}:00",
                    "Net Sales": sales
                }
                for hour, sales in sorted(hourly_sales.items())
            ]
        )

        # Display hourly sales bar chart
        sl.bar_chart(
            chart_data,
            x="Hour",
            y="Net Sales"
        )

        # Display hourly sales table
        sl.dataframe(
            chart_data,
            hide_index=True
        )
# Display product entry form
def show_add_product():

    sl.divider()

    sl.subheader("Add Product")

    # Create a form for entering product information
    with sl.form(
        key="add_product_form",
        clear_on_submit=True
    ):

        # Enter product name
        product_name = sl.text_input(
            "Product Name",
            placeholder="Enter product name"
        )

        col1, col2 = sl.columns(2)

        # Enter product price
        with col1:

            unit_price = sl.number_input(
                "Unit Price ($)",
                min_value=0.0,
                value=0.0,
                step=0.01,
                format="%.2f"
            )

        # Enter product quantity
        with col2:

            quantity = sl.number_input(
                "Quantity",
                min_value=1,
                value=1,
                step=1
            )

        # Create form submission button
        add_product = sl.form_submit_button(
            "Add to Cart"
        )

    # Process product information when submitted
    if add_product:

        product_name = product_name.strip()

        if not product_name:

            sl.error("Product name cannot be empty.")

        elif unit_price <= 0:

            sl.error("Unit price must be greater than zero.")

        elif quantity <= 0:

            sl.error("Quantity must be greater than zero.")

        else:

            # Create product dictionary
            product = {
                "name": product_name,
                "unit_price": unit_price,
                "quantity": quantity
            }

            # Add product to shopping cart
            sl.session_state["cart"].append(product)

            # Display confirmation message
            sl.success(
                f"{product_name} added to cart successfully."
            )

# Display and manage shopping cart contents
def show_shopping_cart():

    sl.divider()

    sl.subheader("Shopping Cart")

    # Retrieve shopping cart from Session State
    cart = sl.session_state["cart"]

    # Check if the shopping cart is empty
    if not cart:

        sl.info("Your shopping cart is empty.")

        # Stop executing this function
        return

    # Display number of product entries
    sl.caption(f"Product entries: {len(cart)}")

    # Initialize shopping cart totals
    subtotal = 0
    total_units = 0

    # Create column headings
    col1, col2, col3, col4, col5 = sl.columns(
        [3, 2, 1, 2, 2]
    )

    col1.markdown("**Product**")
    col2.markdown("**Unit Price**")
    col3.markdown("**Qty**")
    col4.markdown("**Total**")
    col5.markdown("**Action**")

    sl.divider()

    # Process each product and its index
    for index, product in enumerate(cart):

        # Calculate total price for this product
        product_total = (
            product["unit_price"] * product["quantity"]
        )

        # Update shopping cart totals
        subtotal += product_total
        total_units += product["quantity"]

        # Create columns for each product
        col1, col2, col3, col4, col5 = sl.columns(
            [3, 2, 1, 2, 2]
        )

        # Display product information
        col1.write(product["name"])

        col2.write(
            format_currency(product["unit_price"])
        )

        col3.write(product["quantity"])

        col4.write(
            format_currency(product_total)
        )

        # Create a unique Remove button for each product
        if col5.button(
            "Remove",
            key=f"remove_product_{index}"
        ):

            # Remove the selected product
            cart.pop(index)

            # Restart the script to update the interface
            sl.rerun()

    sl.divider()

    # Create columns for shopping cart totals
    col1, col2 = sl.columns(2)

    # Display total number of units
    col1.metric(
        "Total Units",
        total_units
    )

    # Display shopping cart subtotal
    col2.metric(
        "Subtotal",
        format_currency(subtotal)
    )

    sl.divider()

    # Ask for confirmation before clearing the cart
    confirm_clear = sl.checkbox(
        "Confirm clearing the entire cart",
        key="confirm_clear_cart"
    )

    # Disable the button until confirmation is selected
    if sl.button(
        "Clear Shopping Cart",
        key="clear_shopping_cart",
        disabled=not confirm_clear
    ):

        # Remove all products from the shopping cart
        cart.clear()

        # Restart the script to update the interface
        sl.rerun()

# Display discount and checkout section
def show_checkout(selected_employee_id):

    # Retrieve shopping cart from Session State
    cart = sl.session_state["cart"]

    # Prevent checkout if the shopping cart is empty
    if not cart:
        return

    sl.divider()

    sl.subheader("Checkout")

    # Calculate subtotal for frontend preview
    subtotal = 0.0

    for product in cart:

        subtotal += (
            round(product["unit_price"], 2)
            * product["quantity"]
        )

    subtotal = round(subtotal, 2)

    # Display shopping cart subtotal
    sl.write(
        f"Subtotal: {format_currency(subtotal)}"
    )

    # Accept discount amount
    discount = sl.number_input(
        "Discount Amount ($)",
        min_value=0.0,
        value=0.0,
        step=0.01,
        format="%.2f",
        key="transaction_discount"
    )

    # Validate discount against current subtotal
    if discount > subtotal:

        sl.error(
            "Discount cannot exceed the subtotal."
        )

        return

    # Calculate estimated transaction amounts
    # These calculations are for frontend display only
    net_sales = round(subtotal - discount, 2)

    tax_rate = 0.10

    tax = round(net_sales * tax_rate, 2)

    final_amount = round(net_sales + tax, 2)

    # Display estimated transaction summary
    sl.caption("Estimated transaction summary")

    col1, col2 = sl.columns(2)

    col1.metric(
        "Subtotal",
        format_currency(subtotal)
    )

    col2.metric(
        "Discount",
        format_currency(discount)
    )

    col3, col4 = sl.columns(2)

    col3.metric(
        "Net Sales",
        format_currency(net_sales)
    )

    col4.metric(
        "Sales Tax (10%)",
        format_currency(tax)
    )

    sl.metric(
        "Final Amount",
        format_currency(final_amount)
    )

    sl.divider()

    # Require confirmation before completing transaction
    confirm_checkout = sl.checkbox(
        "Confirm transaction details",
        key="confirm_checkout"
    )

    # Create checkout button
    if sl.button(
        "Complete Transaction",
        key="complete_transaction",
        type="primary",
        disabled=not confirm_checkout
    ):

        # Prepare transaction data for FastAPI
        transaction_data = {
            "employee_id": selected_employee_id,
            "products": cart,
            "discount": round(discount, 2)
        }

        # Submit transaction to FastAPI
        with sl.spinner("Processing transaction..."):

            result = post_api_data(
                "/transactions",
                transaction_data
            )

        # Check if the transaction was successful
        if result is not None:

            # Preserve the completed transaction response
            sl.session_state["last_transaction"] = result

            # Clear cart after successful checkout
            cart.clear()

            # Refresh the frontend
            sl.rerun()

# Generate a downloadable text receipt
def generate_receipt_text(transaction, employee_name):

    # Create a list to store receipt lines
    receipt_lines = []

    # Add receipt heading
    receipt_lines.append("=" * 45)
    receipt_lines.append("RETAIL MANAGEMENT SYSTEM".center(45))
    receipt_lines.append("SALES RECEIPT".center(45))
    receipt_lines.append("=" * 45)

    # Add transaction information
    receipt_lines.append(
        f"Transaction ID: {transaction['transaction_id']}"
    )

    receipt_lines.append(
        f"Date: {transaction['date']}"
    )

    receipt_lines.append(
        f"Time: {transaction['time']}"
    )

    receipt_lines.append(
        f"Employee: {employee_name}"
    )

    receipt_lines.append(
        f"Employee ID: {transaction['employee_id']}"
    )

    receipt_lines.append("-" * 45)

    # Add purchased products
    for product in transaction["products"]:

        # Calculate individual product total for display
        product_total = (
            product["unit_price"] * product["quantity"]
        )

        receipt_lines.append(product["name"])

        receipt_lines.append(
            f"  {product['quantity']} x "
            f"{format_currency(product['unit_price'])}"
            f" = {format_currency(product_total)}"
        )

    receipt_lines.append("-" * 45)

    # Add actual transaction totals from FastAPI
    receipt_lines.append(
        f"Total Items: {transaction['total_items']}"
    )

    receipt_lines.append(
        f"Subtotal: "
        f"{format_currency(transaction['subtotal'])}"
    )

    receipt_lines.append(
        f"Discount: "
        f"{format_currency(transaction['discount'])}"
    )

    receipt_lines.append(
        f"Net Sales: "
        f"{format_currency(transaction['net_sales'])}"
    )

    receipt_lines.append(
        f"Sales Tax: "
        f"{format_currency(transaction['tax'])}"
    )

    receipt_lines.append("=" * 45)

    receipt_lines.append(
        f"TOTAL: "
        f"{format_currency(transaction['final_amount'])}"
    )

    receipt_lines.append("=" * 45)

    # Add receipt footer
    receipt_lines.append(
        "Thank you for your purchase!".center(45)
    )

    receipt_lines.append(
        "Please visit us again.".center(45)
    )

    # Combine all receipt lines into one string
    return "\n".join(receipt_lines)

# Display a completed transaction receipt
def show_receipt(
    transaction,
    employee_name,
    key_prefix="latest"
):

    # Create a bordered receipt container
    with sl.container(border=True):

        # Display receipt heading
        sl.subheader("Retail Management System")

        sl.markdown("**SALES RECEIPT**")

        sl.divider()

        # Display transaction information
        sl.write(
            f"Transaction ID: "
            f"{transaction['transaction_id']}"
        )

        col1, col2 = sl.columns(2)

        col1.write(
            f"Date: {transaction['date']}"
        )

        col2.write(
            f"Time: {transaction['time']}"
        )

        sl.write(
            f"Employee: {employee_name}"
        )

        sl.write(
            f"Employee ID: {transaction['employee_id']}"
        )

        sl.divider()

        # Display purchased products
        sl.markdown("**Purchased Products**")

        receipt_data = []

        # Process each purchased product
        for product in transaction["products"]:

            # Calculate individual product total for display
            product_total = (
                product["unit_price"] * product["quantity"]
            )

            # Add product information to receipt table
            receipt_data.append({
                "Product": product["name"],
                "Unit Price": format_currency(
                    product["unit_price"]
                ),
                "Quantity": product["quantity"],
                "Total": format_currency(product_total)
            })

        # Convert receipt data into a DataFrame
        receipt_df = pd.DataFrame(receipt_data)

        # Display receipt product table
        sl.dataframe(
            receipt_df,
            hide_index=True
        )

        sl.divider()

        # Display actual totals returned by FastAPI
        sl.write(
            f"Total Items: {transaction['total_items']}"
        )

        sl.write(
            f"Subtotal: "
            f"{format_currency(transaction['subtotal'])}"
        )

        sl.write(
            f"Discount: "
            f"{format_currency(transaction['discount'])}"
        )

        sl.write(
            f"Net Sales: "
            f"{format_currency(transaction['net_sales'])}"
        )

        sl.write(
            f"Sales Tax: "
            f"{format_currency(transaction['tax'])}"
        )

        sl.divider()

        # Display final transaction amount
        sl.metric(
            "Total Amount",
            format_currency(
                transaction["final_amount"]
            )
        )

        sl.divider()

        # Display receipt footer
        sl.markdown("**Thank you for your purchase!**")

        sl.caption("Please visit us again.")

    # Generate downloadable receipt text
    receipt_text = generate_receipt_text(
        transaction,
        employee_name
    )

    # Create receipt filename
    receipt_filename = (
        f"Receipt_{transaction['transaction_id']}.txt"
    )

    # Display receipt download button with a unique key
    sl.download_button(
        label="Download Receipt",
        data=receipt_text,
        file_name=receipt_filename,
        mime="text/plain",
        key=(
            f"{key_prefix}_download_receipt_"
            f"{transaction['transaction_id']}"
        )
    )

# Display the most recently completed transaction
def show_transaction_confirmation():

    # Retrieve completed transaction response
    result = sl.session_state["last_transaction"]

    # Check if a transaction has been completed
    if result is None:
        return

    # Extract completed transaction information
    transaction = result["transaction"]

    # Extract employee name
    employee_name = result["employee_name"]

    sl.divider()

    # Display backend success message
    sl.success(result["message"])

    sl.subheader("Last Completed Transaction")

    # Display complete transaction receipt
    show_receipt(
        transaction,
        employee_name
    )

    # Allow employee to dismiss the completed receipt
    if sl.button(
        "Close Receipt",
        key="close_last_receipt"
    ):

        # Remove receipt from temporary Session State
        sl.session_state["last_transaction"] = None

        # Refresh application
        sl.rerun()

# Display saved transaction history
def show_transaction_history():

    sl.subheader("Transaction History")

    sl.write(
        "View, search, and filter completed transactions."
    )

    # Retrieve saved transactions from FastAPI
    transaction_data = get_api_data("/transactions")

    # Check if API request was successful
    if transaction_data is None:
        return

    # Extract transaction list
    transactions = transaction_data["transactions"]

    # Check if any transactions exist
    if not transactions:

        sl.info("No transactions have been recorded.")

        return

    # Retrieve registered employee information
    employee_data = get_api_data("/employees")

    # Use employee IDs as a fallback if employee data
    # cannot be retrieved
    employees = {}

    if employee_data is not None:

        employees = employee_data["employees"]

    # Create transaction history display data
    history_data = []

    # Process each saved transaction
    for transaction in transactions:

        # Retrieve employee ID
        employee_id = transaction["employee_id"]

        # Retrieve employee name
        employee_name = employees.get(
            employee_id, {}
        ).get("name", "Unknown Employee")

        # Convert transaction date into a date object
        transaction_date = datetime.strptime(
            transaction["date"],
            "%m-%d-%Y"
        ).date()

        # Add transaction information to display list
        history_data.append({
            "Transaction ID": transaction["transaction_id"],
            "Date": transaction_date,
            "Time": transaction["time"],
            "Employee ID": employee_id,
            "Employee": employee_name,
            "Total Items": transaction["total_items"],
            "Subtotal": transaction["subtotal"],
            "Discount": transaction["discount"],
            "Net Sales": transaction["net_sales"],
            "Tax": transaction["tax"],
            "Final Amount": transaction["final_amount"]
        })

    # Convert transaction history into a DataFrame
    history_df = pd.DataFrame(history_data)

    # Display search and filter section
    sl.divider()

    sl.markdown("**Search and Filter Transactions**")

    # Search transactions by transaction ID
    search_id = sl.text_input(
        "Search Transaction ID",
        placeholder="Enter full or partial transaction ID",
        key="history_search_id"
    )

    # Retrieve unique employee IDs from transactions
    employee_ids = sorted(
        history_df["Employee ID"].unique().tolist()
    )

    # Create employee filter options
    employee_options = [None] + employee_ids

    # Display employee filter
    selected_employee = sl.selectbox(
        "Filter by Employee",
        options=employee_options,
        format_func=lambda employee_id: (
            "All Employees"
            if employee_id is None
            else (
                f"{employees.get(employee_id, {}).get('name', 'Unknown Employee')}"
                f" ({employee_id})"
            )
        ),
        key="history_employee_filter"
    )

    # Find earliest and latest transaction dates
    earliest_date = history_df["Date"].min()
    latest_date = history_df["Date"].max()

    # Create two columns for date filters
    col1, col2 = sl.columns(2)

    # Select starting date
    start_date = col1.date_input(
        "Start Date",
        value=earliest_date,
        key="history_start_date"
    )

    # Select ending date
    end_date = col2.date_input(
        "End Date",
        value=latest_date,
        key="history_end_date"
    )

    # Validate date range
    if start_date > end_date:

        sl.error(
            "Start date cannot be after end date."
        )

        return

    # Create a separate DataFrame for filtering
    filtered_df = history_df.copy()

    # Filter by transaction ID
    if search_id.strip():

        filtered_df = filtered_df[
            filtered_df["Transaction ID"].str.contains(
                search_id.strip(),
                case=False,
                regex=False,
                na=False
            )
        ]

    # Filter by selected employee
    if selected_employee is not None:

        filtered_df = filtered_df[
            filtered_df["Employee ID"] == selected_employee
        ]

    # Filter transactions by selected date range
    filtered_df = filtered_df[
        (filtered_df["Date"] >= start_date)
        &
        (filtered_df["Date"] <= end_date)
    ]

    # Sort transactions from newest to oldest
    filtered_df = filtered_df.sort_values(
        by=["Date", "Time"],
        ascending=False
    )

    sl.divider()

    # Display filtered transaction summary
    sl.subheader("Transaction Summary")

    # Calculate summary values
    total_transactions = len(filtered_df)

    total_units = filtered_df["Total Items"].sum()

    total_net_sales = filtered_df["Net Sales"].sum()

    total_final_amount = filtered_df["Final Amount"].sum()

    # Create summary metric columns
    col1, col2, col3, col4 = sl.columns(4)

    col1.metric(
        "Total Transactions",
        total_transactions
    )

    col2.metric(
        "Total Units Sold",
        format_number(total_units)
    )

    col3.metric(
        "Total Net Sales",
        format_currency(total_net_sales)
    )

    col4.metric(
        "Total Final Amount",
        format_currency(total_final_amount)
    )

    sl.divider()

    # Display transaction history table
    sl.subheader("Saved Transactions")

    sl.caption(
        f"Showing {len(filtered_df)} "
        f"of {len(history_df)} transactions."
    )

    # Check if any transactions match the filters
    if filtered_df.empty:

        sl.info("No matching transactions found.")

        return

    # Create a separate copy for table display
    display_df = filtered_df.copy()

    # Format dates for display
    display_df["Date"] = display_df["Date"].apply(
        lambda transaction_date: transaction_date.strftime(
            "%m-%d-%Y"
        )
    )

    # Display transaction history table
    sl.dataframe(
        display_df,
        hide_index=True,
        column_config={
            "Subtotal": sl.column_config.NumberColumn(
                format="$%.2f"
            ),
            "Discount": sl.column_config.NumberColumn(
                format="$%.2f"
            ),
            "Net Sales": sl.column_config.NumberColumn(
                format="$%.2f"
            ),
            "Tax": sl.column_config.NumberColumn(
                format="$%.2f"
            ),
            "Final Amount": sl.column_config.NumberColumn(
                format="$%.2f"
            )
        }
    )

    # Convert filtered transactions into CSV format
    csv_data = display_df.to_csv(
        index=False
    ).encode("utf-8-sig")

    # Allow users to download filtered transactions
    sl.download_button(
        label="Download Transaction History",
        data=csv_data,
        file_name=(
            f"Transaction_History_"
            f"{start_date}_{end_date}.csv"
        ),
        mime="text/csv",
        key="download_transaction_history"
    )


# Search and display previously saved transaction receipts
def show_receipt_search():

    sl.subheader("Search Previous Receipt")

    sl.write(
        "Retrieve and download previously completed "
        "transaction receipts."
    )

    sl.caption(
        "You can find transaction IDs in the "
        "Transaction History tab."
    )

    # Create a receipt search form
    with sl.form(key="receipt_search_form"):

        # Accept transaction ID
        transaction_id = sl.text_input(
            "Transaction ID",
            placeholder="Enter complete transaction ID",
            key="receipt_search_id"
        )

        # Create search button
        search_receipt = sl.form_submit_button(
            "Search Receipt"
        )

    # Process the search request
    if search_receipt:

        # Remove the previously searched receipt
        sl.session_state["searched_receipt"] = None

        # Normalize transaction ID
        transaction_id = transaction_id.strip().upper()

        # Validate transaction ID
        if not transaction_id:

            sl.warning(
                "Please enter a transaction ID."
            )

        # Reject characters that are not used in our IDs
        elif not all(
            character.isascii()
            and (
                character.isalnum()
                or character == "-"
            )
            for character in transaction_id
        ):

            sl.warning(
                "Please enter a valid transaction ID."
            )

        else:

            # Retrieve transaction from FastAPI
            with sl.spinner("Searching for receipt..."):

                result = get_api_data(
                    f"/transactions/{transaction_id}"
                )

            # Check if transaction was found
            if result is not None:

                # Extract saved transaction information
                transaction = result["transaction"]

                # Retrieve employee information
                employee_data = get_api_data(
                    "/employees"
                )

                # Default employee name
                employee_name = "Unknown Employee"

                # Find employee name if data is available
                if employee_data is not None:

                    employees = employee_data["employees"]

                    employee_id = transaction["employee_id"]

                    employee_name = employees.get(
                        employee_id, {}
                    ).get(
                        "name",
                        "Unknown Employee"
                    )

                # Preserve retrieved receipt in Session State
                sl.session_state["searched_receipt"] = {
                    "transaction": transaction,
                    "employee_name": employee_name
                }

    # Retrieve previously searched receipt
    receipt = sl.session_state["searched_receipt"]

    # Display receipt if a successful search exists
    if receipt is not None:

        sl.divider()

        sl.success(
            "Transaction found successfully."
        )

        # Reuse existing graphical receipt function
        show_receipt(
            receipt["transaction"],
            receipt["employee_name"],
            key_prefix="historical"
        )

        # Allow user to close the searched receipt
        if sl.button(
            "Close Receipt",
            key="close_searched_receipt"
        ):

            # Clear only the searched receipt
            sl.session_state["searched_receipt"] = None

            # Refresh frontend
            sl.rerun()




# Display the Sales and Transactions page
def show_sales_transactions():

    # Display the page heading
    sl.header("Sales and Transactions")

    sl.write(
        "Manage store transactions, checkout, and receipts."
    )

    # Create three navigation tabs
    tab1, tab2, tab3 = sl.tabs([
        "New Transaction",
        "Transaction History",
        "View Receipt"
    ])

    # Tab 1: Create a new transaction
    with tab1:

        sl.subheader("Create New Transaction")

        employee_data = get_api_data("/employees")

        if employee_data is not None:
            employees = employee_data["employees"]

            # Check if any employees are registered
            if not employees:

                sl.warning(
                    "No employees registered. "
                    "Please register an employee first."
                )

            else:

                # Create a list of employee IDs
                employee_ids = list(employees.keys())

                # Display employee names and IDs in a dropdown
                selected_employee_id = sl.selectbox(
                    "Select Employee",
                    options=employee_ids,
                    format_func=lambda employee_id: (
                        f"{employees[employee_id]['name']} "
                        f"({employee_id})"
                    ),
                    index=None,
                    placeholder="Choose an employee",
                    key="transaction_employee"
                )

                # Check if an employee has been selected
                if selected_employee_id is not None:

                    # Retrieve the selected employee's name
                    selected_employee_name = employees[
                        selected_employee_id
                    ]["name"]

                    # Display selected employee information
                    sl.success(
                        f"Selected employee: "
                        f"{selected_employee_name}"
                    )

                    sl.write(
                        f"Employee ID: {selected_employee_id}"
                    )

                    show_add_product()
                    show_shopping_cart()
                    show_checkout(selected_employee_id)

                else:

                    sl.info(
                        "Please select an employee to continue."
                    )
            # Display completed transaction confirmation
            show_transaction_confirmation()

    # Tab 2: Transaction history
    with tab2:
        show_transaction_history()

    # Tab 3: View previous transaction receipts
    with tab3:
        show_receipt_search()





# ============================================================
# CUSTOMER TRAFFIC AND CONVERSION
# ============================================================

# Display hourly customer traffic entry and update form
def show_traffic_entry(formatted_date, hourly_traffic):

    sl.subheader("Record or Update Hourly Traffic")

    # Display success after the form has refreshed its saved values
    if "traffic_save_message" in sl.session_state:

        sl.success(sl.session_state.pop("traffic_save_message"))

    # Use the same 00-23 hour format required by FastAPI
    hour = sl.selectbox(
        "Select Hour",
        options=[f"{hour:02d}" for hour in range(24)],
        format_func=lambda hour: f"{hour}:00",
        key="traffic_entry_hour"
    )

    # Check whether this hour already has a traffic record
    existing_traffic = hourly_traffic.get(hour)

    if existing_traffic is None:

        sl.caption("No traffic has been recorded for this hour.")

    else:

        sl.info(
            f"Existing traffic: {format_number(existing_traffic)}. "
            "Saving will replace this hour's recorded count."
        )

    # Include the date, hour and saved count in the widget key
    # so the form loads the correct value when the selection changes.
    with sl.form(
        key="hourly_traffic_form",
        clear_on_submit=True
    ):

        traffic = sl.number_input(
            "Customer Count",
            min_value=0,
            value=existing_traffic if existing_traffic is not None else 0,
            step=1,
            key=f"traffic_count_{formatted_date}_{hour}_{existing_traffic}"
        )

        confirm_update = True

        if existing_traffic is not None:

            confirm_update = sl.checkbox(
                "Confirm replacement of the existing count",
                key="confirm_traffic_update"
            )

        save_traffic = sl.form_submit_button("Save Customer Traffic")

    # Send the selected date, hour and count to FastAPI
    if save_traffic:

        if not confirm_update:

            sl.warning("Please confirm the update before saving.")

        else:

            result = put_api_data(
                f"/customer-traffic/{formatted_date}/{hour}",
                {"traffic": int(traffic)}
            )

            # FastAPI validates traffic against recorded transactions
            if result is not None:

                # Refresh all traffic data and form defaults after saving
                sl.session_state["traffic_save_message"] = (
                    f"{result['message']} Saved {result['customer_traffic']} "
                    f"customers for {result['hour']}:00 on {result['date']}."
                )

                sl.rerun()


# Display demo customer traffic generation form
def show_generate_demo_traffic(formatted_date):

    sl.divider()

    sl.subheader("Generate Demo Customer Traffic")

    if "demo_traffic_message" in sl.session_state:

        sl.success(sl.session_state.pop("demo_traffic_message"))

    sl.warning(
        "For portfolio testing only. This generates simulated traffic "
        "for missing hours from 10:00 to 20:00 and saves it to SQLite. "
        "Existing traffic records are preserved."
    )

    # Require confirmation before creating simulated records
    with sl.form(
        key="generate_demo_traffic_form",
        clear_on_submit=True
    ):

        confirm_demo = sl.checkbox(
            "I understand these are simulated records."
        )

        generate = sl.form_submit_button("Generate Demo Traffic")

    if generate:

        if not confirm_demo:

            sl.warning("Please confirm before generating demo traffic.")

        else:

            # Reuse the existing backend demo generation endpoint
            result = post_api_data(
                f"/customer-traffic/{formatted_date}/generate",
                {},
                action="demo traffic generation"
            )

            if result is not None:

                sl.session_state["demo_traffic_message"] = (
                    f"{result['message']} "
                    f"New simulated hours: {result['generated_hours']}. "
                    f"{result['note']}"
                )

                sl.rerun()


# Display daily traffic summary and hourly conversion information
def show_daily_traffic_summary(formatted_date):

    sl.subheader("Daily Traffic and Conversion")

    # Retrieve totals already calculated by FastAPI
    daily = get_api_data(
        f"/customer-traffic/{formatted_date}"
    )

    if daily is not None:

        col1, col2, col3, col4 = sl.columns(4)

        col1.metric(
            "Customer Traffic",
            format_number(daily["customer_traffic"])
        )

        col2.metric(
            "Total Transactions",
            format_number(daily["total_transactions"])
        )

        col3.metric(
            "Conversion Rate",
            format_percentage(daily["conversion_rate"])
        )

        col4.metric(
            "Hours with Traffic",
            format_number(daily["recorded_hours"])
        )

        if daily["customer_traffic"] is None:

            sl.info("No customer traffic has been recorded for this date.")

        elif daily["conversion_rate"] is None:

            sl.warning(
                "Conversion is unavailable. Check that traffic "
                "records are complete and consistent with sales."
            )

        sl.caption(
            "Daily conversion uses recorded traffic. "
            "Missing hours can affect the result."
        )

    sl.divider()

    sl.subheader("Hourly Traffic and Conversion")

    # Retrieve hourly calculations from the existing API
    hourly = get_api_data(
        f"/customer-traffic/{formatted_date}/hourly"
    )

    if hourly is None:
        return

    hourly_report = hourly["hourly_report"]

    if not hourly_report:

        sl.info("No hourly traffic or transactions recorded for this date.")

        return

    # Convert backend results into chart and table data
    hourly_data = []

    for record in hourly_report:

        hourly_data.append({
            "Hour": f"{record['hour']}:00",
            "Customer Traffic": record["customer_traffic"],
            "Transactions": record["total_transactions"],
            "Conversion Rate (%)": record["conversion_rate"]
        })

    hourly_df = pd.DataFrame(hourly_data).sort_values("Hour")

    # Ensure chart columns stay numeric even when all values are missing
    hourly_df["Customer Traffic"] = pd.to_numeric(
        hourly_df["Customer Traffic"]
    )

    hourly_df["Conversion Rate (%)"] = pd.to_numeric(
        hourly_df["Conversion Rate (%)"]
    )

    # Display traffic and transactions on the same count scale
    sl.bar_chart(
        hourly_df,
        x="Hour",
        y=["Customer Traffic", "Transactions"]
    )

    # Display hourly conversion separately on a percentage scale
    if hourly_df["Conversion Rate (%)"].notna().any():

        sl.subheader("Hourly Conversion Rate")

        sl.line_chart(
            hourly_df,
            x="Hour",
            y="Conversion Rate (%)"
        )

    else:

        sl.info("No valid hourly conversion rates are available.")

    # Keep missing information distinct from zero
    sl.dataframe(
        hourly_df,
        hide_index=True,
        column_config={
            "Conversion Rate (%)": sl.column_config.NumberColumn(
                format="%.2f"
            )
        }
    )

    sl.caption("Blank values indicate unavailable traffic or conversion.")

    # Download the hourly report without recalculating conversion
    sl.download_button(
        label="Download Hourly Traffic Report",
        data=hourly_df.to_csv(index=False).encode("utf-8-sig"),
        file_name=f"Hourly_Traffic_{formatted_date}.csv",
        mime="text/csv",
        key="download_hourly_traffic"
    )


# Display historical customer traffic records
def show_customer_traffic_history(customer_traffic):

    sl.subheader("Customer Traffic History")

    history_data = []

    # Convert date/hour dictionaries into rows
    for recorded_date, hours in customer_traffic.items():

        for hour, traffic in hours.items():

            history_data.append({
                "Date": datetime.strptime(
                    recorded_date, "%m-%d-%Y"
                ).date(),
                "Hour": f"{hour}:00",
                "Customer Traffic": traffic
            })

    if not history_data:

        sl.info("No customer traffic records are available.")

        return

    history_df = pd.DataFrame(history_data)

    history_df = history_df.sort_values(
        by=["Date", "Hour"],
        ascending=[False, True]
    )

    history_df["Date"] = history_df["Date"].apply(
        lambda recorded_date: recorded_date.strftime("%m-%d-%Y")
    )

    sl.dataframe(history_df, hide_index=True)

    sl.download_button(
        label="Download Traffic History",
        data=history_df.to_csv(index=False).encode("utf-8-sig"),
        file_name="Customer_Traffic_History.csv",
        mime="text/csv",
        key="download_traffic_history"
    )


# Display the Customer Traffic and Conversion page
def show_customer_traffic_conversion():

    sl.header("Customer Traffic and Conversion")

    sl.write(
        "Record customer traffic and monitor daily and hourly conversion."
    )

    # Use one selected date across traffic entry and analysis
    selected_date = sl.date_input(
        "Select Traffic Date",
        value=date.today(),
        key="traffic_date"
    )

    formatted_date = selected_date.strftime("%m-%d-%Y")

    # Retrieve existing customer traffic
    traffic_data = get_api_data("/customer-traffic")

    if traffic_data is None:
        return

    customer_traffic = traffic_data["customer_traffic"]

    # Create three navigation tabs
    tab1, tab2, tab3 = sl.tabs([
        "Record Traffic",
        "Daily and Hourly Analysis",
        "Traffic History"
    ])

    # Process all writes before retrieving the daily report
    with tab1:

        show_traffic_entry(
            formatted_date,
            customer_traffic.get(formatted_date, {})
        )

        show_generate_demo_traffic(formatted_date)

    # Display daily and hourly conversion
    with tab2:

        show_daily_traffic_summary(formatted_date)

    # Display historical traffic
    with tab3:

        show_customer_traffic_history(customer_traffic)


# ============================================================
# EMPLOYEE PERFORMANCE
# ============================================================

# Display employee registration form
def show_employee_registration():

    sl.subheader("Register Employee")

    with sl.form(
        key="register_employee_form",
        clear_on_submit=True
    ):

        employee_id = sl.text_input("Employee ID")

        employee_name = sl.text_input("Employee Name")

        register = sl.form_submit_button("Register Employee")

    if register:

        # Remove unnecessary spaces before submitting
        employee_id = employee_id.strip().upper()

        employee_name = employee_name.strip()

        if not employee_id or not employee_name:

            sl.error("Employee ID and name cannot be empty.")

        elif not all(
            character.isascii()
            and (character.isalnum() or character in "-_")
            for character in employee_id
        ):

            sl.error(
                "Employee IDs may contain letters, numbers, "
                "hyphens and underscores."
            )

        else:

            # FastAPI checks for duplicate employees and saves the record
            result = post_api_data(
                "/employees",
                {
                    "employee_id": employee_id,
                    "name": employee_name
                },
                action="employee registration"
            )

            if result is not None:

                sl.success(result["message"])


# Create a reusable employee dropdown
def select_registered_employee(employees, widget_key):

    if not employees:

        sl.info("No employees registered. Register an employee first.")

        return None

    # Display names and IDs but return only the employee ID
    return sl.selectbox(
        "Select Employee",
        options=sorted(employees.keys()),
        format_func=lambda employee_id: (
            f"{employees[employee_id]['name']} ({employee_id})"
        ),
        index=None,
        placeholder="Choose an employee",
        key=widget_key
    )


# Display employee sales goal form
def show_employee_goal_form(employees, formatted_date):

    sl.subheader("Set or Update Employee Sales Goal")

    if "employee_goal_message" in sl.session_state:

        sl.success(sl.session_state.pop("employee_goal_message"))

    selected_employee_id = select_registered_employee(
        employees,
        "employee_goal_selection"
    )

    if selected_employee_id is None:
        return False

    existing_goal = employees[selected_employee_id]["sales_goals"].get(
        formatted_date
    )

    sl.write(
        f"Current goal: {format_currency(existing_goal)}"
    )

    with sl.form(
        key="employee_sales_goal_form",
        clear_on_submit=True
    ):

        sales_goal = sl.number_input(
            "Employee Sales Goal ($)",
            min_value=0.0,
            value=float(existing_goal) if existing_goal is not None else 0.0,
            step=0.01,
            format="%.2f",
            key=(
                f"employee_goal_{selected_employee_id}_"
                f"{formatted_date}_{existing_goal}"
            )
        )

        save_goal = sl.form_submit_button("Save Employee Sales Goal")

    if save_goal:

        if sales_goal <= 0:

            sl.error("Sales goal must be greater than zero.")

        else:

            # Encode the employee ID for use in a URL path
            employee_path = quote(selected_employee_id, safe="")

            # FastAPI validates and saves the daily employee target
            result = put_api_data(
                f"/employees/{employee_path}/sales-goals/{formatted_date}",
                {"sales_goal": sales_goal}
            )

            if result is not None:

                sl.session_state["employee_goal_message"] = (
                    f"{result['message']} "
                    f"Saved goal: {format_currency(result['sales_goal'])}"
                )

                sl.rerun()


# Display all registered employees and their selected day's goals
def show_registered_employees(employees, formatted_date):

    sl.subheader("Registered Employees")

    sl.metric("Total Registered Employees", len(employees))

    if not employees:

        sl.info("No employees registered.")

        return

    employee_rows = []

    for employee_id, employee in sorted(employees.items()):

        employee_rows.append({
            "Employee ID": employee_id,
            "Employee": employee["name"],
            "Sales Goal": employee["sales_goals"].get(formatted_date),
            "Total Goals Assigned": len(employee["sales_goals"])
        })

    sl.dataframe(
        pd.DataFrame(employee_rows),
        hide_index=True,
        column_config={
            "Sales Goal": sl.column_config.NumberColumn(format="$%.2f")
        }
    )


# Convert employee performance results into table rows
def create_employee_performance_table(performance):

    employee_rows = []

    for employee in performance:

        # Use the actual performance values returned by FastAPI
        row = {}

        if "rank" in employee:

            row["Rank"] = employee["rank"]

        row.update({
            "Employee ID": employee["employee_id"],
            "Employee": employee["name"],
            "Net Sales": employee["total_sales"],
            "Transactions": employee["total_transactions"],
            "Units Sold": employee["total_units"],
            "ATV": employee["atv"],
            "UPT": employee["upt"],
            "Sales Goal": employee["sales_goal"],
            "Goal Achievement (%)": employee["goal_achievement"]
        })

        employee_rows.append(row)

    return pd.DataFrame(employee_rows)


# Display a reusable employee performance table
def show_employee_performance_table(performance, key_prefix, formatted_date):

    if not performance:

        sl.info("No employee performance data is available.")

        return

    performance_df = create_employee_performance_table(performance)

    sl.dataframe(
        performance_df,
        hide_index=True,
        column_config={
            "Net Sales": sl.column_config.NumberColumn(format="$%.2f"),
            "ATV": sl.column_config.NumberColumn(format="$%.2f"),
            "UPT": sl.column_config.NumberColumn(format="%.2f"),
            "Sales Goal": sl.column_config.NumberColumn(format="$%.2f"),
            "Goal Achievement (%)": sl.column_config.NumberColumn(
                format="%.2f"
            )
        }
    )

    sl.download_button(
        label="Download Employee Report",
        data=performance_df.to_csv(index=False).encode("utf-8-sig"),
        file_name=f"{key_prefix}_{formatted_date}.csv",
        mime="text/csv",
        key=f"download_{key_prefix}"
    )


# Display individual employee performance metrics
def show_individual_employee_performance(performance):

    sl.write(
        f"{performance['name']} ({performance['employee_id']})"
    )

    col1, col2, col3 = sl.columns(3)

    col1.metric(
        "Net Sales",
        format_currency(performance["total_sales"])
    )

    col2.metric(
        "Transactions",
        format_number(performance["total_transactions"])
    )

    col3.metric(
        "Units Sold",
        format_number(performance["total_units"])
    )

    col4, col5 = sl.columns(2)

    col4.metric(
        "Average Transaction Value (ATV)",
        format_currency(performance["atv"])
    )

    col5.metric(
        "Units Per Transaction (UPT)",
        format_number(performance["upt"], 2)
    )

    col6, col7 = sl.columns(2)

    col6.metric(
        "Sales Goal",
        format_currency(performance["sales_goal"])
    )

    col7.metric(
        "Goal Achievement",
        format_percentage(performance["goal_achievement"])
    )

    # Use the backend achievement percentage to display progress
    achievement = performance["goal_achievement"]

    if achievement is None:

        sl.info("No valid employee goal achievement is available.")

    else:

        progress = min(max(achievement / 100, 0.0), 1.0)

        sl.progress(progress)

        if achievement >= 100:

            sl.success("Employee sales goal achieved!")


# Display the Employee Performance page
def show_employee_performance():

    sl.header("Employee Performance")

    sl.write(
        "Register employees, assign sales goals, and monitor performance."
    )

    selected_date = sl.date_input(
        "Select Performance Date",
        value=date.today(),
        key="employee_performance_date"
    )

    formatted_date = selected_date.strftime("%m-%d-%Y")

    tab1, tab2, tab3, tab4, tab5 = sl.tabs([
        "Register Employee",
        "Employee Sales Goals",
        "Registered Employees",
        "Performance",
        "Leaderboard"
    ])

    # Register employees before loading the employee list
    with tab1:

        show_employee_registration()

    employee_data = get_api_data("/employees")

    if employee_data is None:
        return

    employees = employee_data["employees"]

    # Save employee sales goals before displaying performance
    with tab2:

        show_employee_goal_form(
            employees,
            formatted_date
        )

    with tab3:

        show_registered_employees(employees, formatted_date)

    with tab4:

        sl.subheader("All Employee Performance")

        # Retrieve performance values for every registered employee
        result = get_api_data(
            f"/employees/performance/{formatted_date}"
        )

        if result is not None:

            show_employee_performance_table(
                result["employee_performance"],
                "employee_performance",
                formatted_date
            )

        sl.divider()

        sl.subheader("Individual Employee Performance")

        selected_employee_id = select_registered_employee(
            employees,
            "individual_employee_selection"
        )

        if selected_employee_id is not None:

            employee_path = quote(selected_employee_id, safe="")

            result = get_api_data(
                f"/employees/{employee_path}/performance/{formatted_date}"
            )

            if result is not None:

                show_individual_employee_performance(
                    result["employee_performance"]
                )

    with tab5:

        sl.subheader("Employee Sales Leaderboard")

        # FastAPI sorts employees by net sales and assigns their ranks
        result = get_api_data(
            f"/employees/leaderboard/{formatted_date}"
        )

        if result is not None:

            leaderboard = result["leaderboard"]

            show_employee_performance_table(
                leaderboard,
                "employee_leaderboard",
                formatted_date
            )

            if leaderboard:

                # Keep employee IDs in chart labels to distinguish names
                chart_data = pd.DataFrame([
                    {
                        "Employee": (
                            f"{employee['name']} ({employee['employee_id']})"
                        ),
                        "Net Sales": employee["total_sales"]
                    }
                    for employee in leaderboard
                ])

                sl.bar_chart(
                    chart_data,
                    x="Employee",
                    y="Net Sales"
                )


# ============================================================
# STORE SALES GOALS
# ============================================================

# Display reusable goal achievement and remaining sales metrics
def show_store_goal_metrics(result):

    col1, col2, col3, col4 = sl.columns(4)

    col1.metric(
        "Store Sales Goal",
        format_currency(result["sales_goal"])
    )

    col2.metric(
        "Total Net Sales",
        format_currency(result["total_sales"])
    )

    col3.metric(
        "Goal Achievement",
        format_percentage(result["goal_achievement"])
    )

    col4.metric(
        "Remaining Sales",
        format_currency(result["remaining_sales"])
    )

    achievement = result["goal_achievement"]

    if achievement is None:

        sl.info("No valid store sales goal achievement is available.")

    else:

        # Clamp the progress bar without changing actual achievement
        progress = min(max(achievement / 100, 0.0), 1.0)

        sl.progress(progress)

        if achievement >= 100:

            sl.success("Store sales goal achieved!")

    if result.get("status"):

        sl.write(f"Status: {result['status']}")


# Display store sales goal history
def show_store_goal_history():

    sl.subheader("Store Sales Goal History")

    result = get_api_data("/store-sales-goals/history")

    if result is None:
        return

    history = result["history"]

    if not history:

        sl.info("No store sales goals have been assigned.")

        return

    # Build a table using the saved goal performance from FastAPI
    history_rows = []

    for record in history:

        history_rows.append({
            "Date": datetime.strptime(
                record["date"], "%m-%d-%Y"
            ).date(),
            "Sales Goal": record["sales_goal"],
            "Net Sales": record["total_sales"],
            "Goal Achievement (%)": record["goal_achievement"],
            "Remaining Sales": record["remaining_sales"],
            "Status": record["status"]
        })

    history_df = pd.DataFrame(history_rows)

    history_df = history_df.sort_values("Date", ascending=False)

    sl.metric("Total Goals Assigned", result["total_goals"])

    # Plot actual net sales and assigned goals over time
    chart_data = history_df.sort_values("Date").copy()

    chart_data["Date"] = pd.to_datetime(chart_data["Date"])

    sl.line_chart(
        chart_data,
        x="Date",
        y=["Sales Goal", "Net Sales"]
    )

    # Format date values for the table and CSV export
    history_df["Date"] = history_df["Date"].apply(
        lambda recorded_date: recorded_date.strftime("%m-%d-%Y")
    )

    sl.dataframe(
        history_df,
        hide_index=True,
        column_config={
            "Sales Goal": sl.column_config.NumberColumn(format="$%.2f"),
            "Net Sales": sl.column_config.NumberColumn(format="$%.2f"),
            "Remaining Sales": sl.column_config.NumberColumn(format="$%.2f"),
            "Goal Achievement (%)": sl.column_config.NumberColumn(
                format="%.2f"
            )
        }
    )

    sl.download_button(
        label="Download Store Goal History",
        data=history_df.to_csv(index=False).encode("utf-8-sig"),
        file_name="Store_Sales_Goal_History.csv",
        mime="text/csv",
        key="download_store_goal_history"
    )


# Display the Store Sales Goals page
def show_store_sales_goals():

    sl.header("Store Sales Goals")

    sl.write(
        "Set daily sales targets and track progress toward each goal."
    )

    selected_date = sl.date_input(
        "Select Goal Date",
        value=date.today(),
        key="store_goal_date"
    )

    formatted_date = selected_date.strftime("%m-%d-%Y")

    tab1, tab2, tab3 = sl.tabs([
        "Set Sales Goal",
        "Goal Achievement",
        "Goal History"
    ])

    # Display goal entry and update form
    with tab1:

        sl.subheader("Set or Update Daily Store Sales Goal")

        if "store_goal_message" in sl.session_state:

            sl.success(sl.session_state.pop("store_goal_message"))

        goal_data = get_api_data("/store-sales-goals")

        if goal_data is not None:

            existing_goal = goal_data["store_sales_goals"].get(
                formatted_date
            )

            sl.write(
                f"Current goal: {format_currency(existing_goal)}"
            )

            with sl.form(
                key="store_sales_goal_form",
                clear_on_submit=True
            ):

                sales_goal = sl.number_input(
                    "Daily Store Sales Goal ($)",
                    min_value=0.0,
                    value=float(existing_goal) if existing_goal is not None else 0.0,
                    step=0.01,
                    format="%.2f",
                    key=f"store_goal_amount_{formatted_date}_{existing_goal}"
                )

                save_goal = sl.form_submit_button("Save Store Sales Goal")

            if save_goal:

                if sales_goal <= 0:

                    sl.error("Sales goal must be greater than zero.")

                else:

                    result = put_api_data(
                        f"/store-sales-goals/{formatted_date}",
                        {"sales_goal": sales_goal}
                    )

                    if result is not None:

                        sl.session_state["store_goal_message"] = (
                            f"{result['message']} "
                            f"Saved goal: {format_currency(result['sales_goal'])}"
                        )

                        sl.rerun()

    # Read updated goal performance after any successful save
    with tab2:

        sl.subheader("Daily Goal Achievement")

        result = get_api_data(
            f"/store-sales-goals/{formatted_date}"
        )

        if result is not None:

            show_store_goal_metrics(result)

    with tab3:

        show_store_goal_history()


# ============================================================
# REPORTS AND ANALYTICS
# ============================================================

# Display sales KPIs already calculated by the backend
def show_sales_report_metrics(report):

    col1, col2, col3 = sl.columns(3)

    col1.metric(
        "Total Net Sales",
        format_currency(report["total_sales"])
    )

    col2.metric(
        "Total Transactions",
        format_number(report["total_transactions"])
    )

    col3.metric(
        "Total Units Sold",
        format_number(report["total_units"])
    )

    col4, col5 = sl.columns(2)

    col4.metric(
        "Average Transaction Value (ATV)",
        format_currency(report["atv"])
    )

    col5.metric(
        "Units Per Transaction (UPT)",
        format_number(report["upt"], 2)
    )

    col6, col7 = sl.columns(2)

    col6.metric(
        "Customer Traffic",
        format_number(report["customer_traffic"])
    )

    col7.metric(
        "Conversion Rate",
        format_percentage(report["conversion"])
    )

    if report["customer_traffic"] is None:

        sl.info("Customer traffic is unavailable for this period.")

    elif report["conversion"] is None:

        sl.warning("Conversion is unavailable. Check traffic and sales records.")

    sl.caption(
        "Traffic and conversion are based on available recorded traffic; "
        "missing days or hours can affect period conversion."
    )


# Display and download a sales report
def show_sales_report(report):

    sl.subheader(report["report_type"])

    # Daily reports have one date; period reports have two dates
    if "date" in report:

        sl.write(f"Report Date: {report['date']}")

        file_period = report["date"]

    else:

        sl.write(
            f"Report Period: {report['start_date']} "
            f"to {report['end_date']}"
        )

        file_period = (
            f"{report['start_date']}_{report['end_date']}"
        )

    show_sales_report_metrics(report)

    sl.divider()

    # Display the raw numeric report values in one row for CSV export
    report_df = pd.DataFrame([report]).rename(columns={
        "report_type": "Report",
        "date": "Date",
        "start_date": "Start Date",
        "end_date": "End Date",
        "total_sales": "Net Sales",
        "total_transactions": "Transactions",
        "total_units": "Units Sold",
        "atv": "ATV",
        "upt": "UPT",
        "customer_traffic": "Customer Traffic",
        "conversion": "Conversion Rate (%)"
    })

    sl.dataframe(
        report_df,
        hide_index=True,
        column_config={
            "Net Sales": sl.column_config.NumberColumn(format="$%.2f"),
            "ATV": sl.column_config.NumberColumn(format="$%.2f"),
            "UPT": sl.column_config.NumberColumn(format="%.2f"),
            "Conversion Rate (%)": sl.column_config.NumberColumn(
                format="%.2f"
            )
        }
    )

    sl.download_button(
        label="Download Sales Report",
        data=report_df.to_csv(index=False).encode("utf-8-sig"),
        file_name=(
            f"{report['report_type'].replace(' ', '_')}_{file_period}.csv"
        ),
        mime="text/csv",
        key="download_sales_report"
    )


# Display the Reports and Analytics page
def show_reports_analytics():

    sl.header("Reports and Analytics")

    sl.write("Review sales performance across different reporting periods.")

    # Only retrieve the selected report from FastAPI
    report_type = sl.selectbox(
        "Select Report Type",
        [
            "Daily Sales Report",
            "Weekly Sales Report",
            "Monthly Sales Report",
            "Custom Date Range Report"
        ],
        key="report_type"
    )

    if report_type == "Custom Date Range Report":

        col1, col2 = sl.columns(2)

        start_date = col1.date_input(
            "Start Date",
            value=date.today().replace(day=1),
            key="report_start_date"
        )

        end_date = col2.date_input(
            "End Date",
            value=date.today(),
            key="report_end_date"
        )

        # Prevent sending an invalid date range
        if start_date > end_date:

            sl.error("Start date cannot be after end date.")

            return

        start = start_date.strftime("%m-%d-%Y")

        end = end_date.strftime("%m-%d-%Y")

        # The custom endpoint uses URL query parameters
        endpoint = (
            f"/reports/custom?start_date={start}&end_date={end}"
        )

    else:

        selected_date = sl.date_input(
            "Select Report Date",
            value=date.today(),
            key="report_selected_date"
        )

        formatted_date = selected_date.strftime("%m-%d-%Y")

        if report_type == "Daily Sales Report":

            endpoint = f"/reports/daily/{formatted_date}"

        elif report_type == "Weekly Sales Report":

            # FastAPI calculates the week from Sunday to Saturday
            endpoint = f"/reports/weekly/{formatted_date}"

            sl.caption("Reporting week: Sunday through Saturday.")

        else:

            endpoint = f"/reports/monthly/{formatted_date}"

    # Reuse the existing report calculations
    report = get_api_data(endpoint)

    if report is not None:

        sl.divider()

        show_sales_report(report)


# ============================================================
# AI BUSINESS ASSISTANT
# ============================================================

# Display insights and recommendations returned by FastAPI
def show_ai_messages(result):

    insights = result.get("insights", [])

    recommendations = result.get("recommendations", [])

    if insights:

        sl.subheader("Insights")

        for insight in insights:

            sl.write(f"• {insight}")

    if recommendations:

        sl.subheader("Recommendations")

        for recommendation in recommendations:

            sl.info(recommendation)

    if result.get("recommendation"):

        sl.info(result["recommendation"])


# Display daily business insights
def show_ai_daily_insights(result):

    sl.subheader("Daily Business Insights")

    # Reuse the report metric display from Reports and Analytics
    show_sales_report_metrics(result["report"])

    sl.divider()

    # Display sales goal information using existing backend values
    show_store_goal_metrics({
        "sales_goal": result["sales_goal"],
        "total_sales": result["report"]["total_sales"],
        "goal_achievement": result["goal_achievement"],
        "remaining_sales": result["remaining_sales"]
    })

    show_ai_messages(result)


# Display AI sales performance analysis
def show_ai_sales_analysis(result):

    sl.subheader("Sales Performance Analysis")

    col1, col2 = sl.columns(2)

    col1.metric(
        "Total Net Sales",
        format_currency(result["total_sales"])
    )

    col2.metric(
        "Total Transactions",
        format_number(result["total_transactions"])
    )

    best_hour = result["best_hour"]

    worst_hour = result["worst_hour"]

    col3, col4 = sl.columns(2)

    col3.metric(
        "Best Recorded Sales Hour",
        f"{best_hour}:00" if best_hour is not None else "N/A"
    )

    col4.metric(
        "Lowest Recorded Sales Hour",
        f"{worst_hour}:00" if worst_hour is not None else "N/A"
    )

    hourly_sales = result["hourly_sales"]

    if hourly_sales:

        # Display hourly net sales without recalculating sales
        chart_data = pd.DataFrame([
            {"Hour": f"{hour}:00", "Net Sales": sales}
            for hour, sales in sorted(hourly_sales.items())
        ])

        sl.bar_chart(chart_data, x="Hour", y="Net Sales")

        sl.caption("Best and lowest hours compare recorded sales hours only.")

    else:

        sl.info("No hourly sales are available for the selected date.")

    show_ai_messages(result)


# Display employee insights and top-performing employee
def show_ai_employee_insights(result):

    sl.subheader("Employee Performance Insights")

    sl.metric(
        "Registered Employees",
        format_number(result["total_employees"])
    )

    top_employee = result["top_employee"]

    if top_employee is not None:

        sl.markdown("**Top-Performing Employee**")

        show_individual_employee_performance(top_employee)

    show_ai_messages(result)


# Display AI recommendations for store goals
def show_ai_goal_recommendations(result):

    sl.subheader("Sales Goal Recommendations")

    show_store_goal_metrics(result)

    show_ai_messages(result)


# Display an answer from the AI question endpoint
def show_ai_question_answer(result):

    sl.divider()

    sl.write(f"Question: {result['question']}")

    sl.caption(
        f"Date: {result['date']} | Category: {result['category']}"
    )

    answer = result["answer"]

    # Use the same display functions as the dedicated insight sections
    if result["category"] == "Employee Performance":

        show_ai_employee_insights(answer)

    elif result["category"] == "Sales Goals":

        show_ai_goal_recommendations(answer)

    elif result["category"] == "Customer Traffic and Conversion":

        show_ai_daily_insights(answer)

    elif result["category"] in [
        "Hourly Sales",
        "Sales Performance"
    ]:

        show_ai_sales_analysis(answer)

    else:

        # Handle questions the existing rule-based assistant cannot answer
        sl.info(
            answer.get("message", "No answer is available.")
        )

        supported_topics = answer.get("supported_topics", [])

        if supported_topics:

            sl.write("Supported topics:")

            for topic in supported_topics:

                sl.write(f"• {topic}")


# Display the form for asking a business question
def show_ask_business_question(formatted_date):

    sl.subheader("Ask a Business Question")

    sl.caption(
        "Example questions: What is our busiest sales hour? "
        "How is customer conversion? Who is the top-performing employee?"
    )

    with sl.form(key="ask_business_question_form"):

        question = sl.text_area(
            "Your Business Question",
            placeholder="Enter a question about your store",
            key="business_question"
        )

        ask_question = sl.form_submit_button("Ask Assistant")

    if ask_question:

        # Clear old results so failed searches do not show stale answers
        sl.session_state["ai_last_answer"] = None

        question = question.strip()

        if not question:

            sl.warning("Please enter a business question.")

        else:

            # The existing backend chooses a category and generates its answer
            with sl.spinner("Analyzing business data..."):

                result = post_api_data(
                    "/ai/ask",
                    {
                        "question": question,
                        "date": formatted_date
                    },
                    action="business question"
                )

            if result is not None:

                sl.session_state["ai_last_answer"] = result

    # Preserve the answer across Streamlit reruns
    result = sl.session_state["ai_last_answer"]

    if result is not None and result["date"] == formatted_date:

        show_ai_question_answer(result)

        if sl.button(
            "Clear Answer",
            key="clear_business_answer"
        ):

            sl.session_state["ai_last_answer"] = None

            sl.rerun()

    elif result is not None:

        sl.caption("Select the original date or ask a new question.")


# Display the AI Business Assistant page
def show_ai_business_assistant():

    sl.header("AI Business Assistant")

    sl.write(
        "Get business insights and recommendations from your store data."
    )

    sl.caption(
        "This assistant uses the existing rule-based FastAPI logic. "
        "No paid AI subscription, external model, or API key is required."
    )

    selected_date = sl.date_input(
        "Select Business Analysis Date",
        value=date.today(),
        key="ai_analysis_date"
    )

    formatted_date = selected_date.strftime("%m-%d-%Y")

    # Select only one assistant function to avoid unnecessary API requests
    selected_analysis = sl.radio(
        "Select Analysis",
        [
            "Daily Business Insights",
            "Sales Performance Analysis",
            "Employee Performance Insights",
            "Sales Goal Recommendations",
            "Ask a Business Question"
        ],
        key="ai_analysis_type"
    )

    sl.divider()

    if selected_analysis == "Daily Business Insights":

        result = get_api_data(
            f"/ai/daily-insights/{formatted_date}"
        )

        if result is not None:

            show_ai_daily_insights(result)

    elif selected_analysis == "Sales Performance Analysis":

        result = get_api_data(
            f"/ai/sales-analysis/{formatted_date}"
        )

        if result is not None:

            show_ai_sales_analysis(result)

    elif selected_analysis == "Employee Performance Insights":

        result = get_api_data(
            f"/ai/employee-insights/{formatted_date}"
        )

        if result is not None:

            show_ai_employee_insights(result)

    elif selected_analysis == "Sales Goal Recommendations":

        result = get_api_data(
            f"/ai/goal-recommendations/{formatted_date}"
        )

        if result is not None:

            show_ai_goal_recommendations(result)

    elif selected_analysis == "Ask a Business Question":

        show_ask_business_question(formatted_date)


# Check backend connection
try:

    # Send GET request to FastAPI
    response = requests.get(
        BASE_URL,
        timeout=90
    )

    # Check whether request was successful
    if response.status_code == 200:
        sl.sidebar.success("Backend Connected")

    else:
        sl.sidebar.error("Backend Connection Failed")

# Handle connection errors
except requests.exceptions.RequestException:

    sl.sidebar.error("Backend Offline")


# Application title
sl.title("Retail Management System")

sl.write("Welcome to your retail management application.")


# Sidebar navigation
sl.sidebar.title("Navigation")

selected_page = sl.sidebar.radio(
    "Select a module",
    [
        "Store Dashboard",
        "Sales and Transactions",
        "Customer Traffic and Conversion",
        "Employee Performance",
        "Store Sales Goals",
        "Reports and Analytics",
        "AI Business Assistant"
    ]
)


# Display selected application page
if selected_page == "Store Dashboard":
    show_store_dashboard()

elif selected_page == "Sales and Transactions":
    show_sales_transactions()

elif selected_page == "Customer Traffic and Conversion":
    show_customer_traffic_conversion()

elif selected_page == "Employee Performance":
    show_employee_performance()

elif selected_page == "Store Sales Goals":
    show_store_sales_goals()

elif selected_page == "Reports and Analytics":
    show_reports_analytics()

elif selected_page == "AI Business Assistant":
    show_ai_business_assistant()

