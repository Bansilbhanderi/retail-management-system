import os
import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv

# Load environment variables from the local .env file
load_dotenv()

# Connect to the PostgreSQL database
def get_connection():
    return psycopg.connect(
        os.environ["DATABASE_URL"],
        connect_timeout=15,
        sslmode="require"
    )


def initialize_database():
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS employees (
                employee_id TEXT PRIMARY KEY NOT NULL,
                name TEXT NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS employee_sales_goals (
                employee_id TEXT NOT NULL,
                date TEXT NOT NULL,
                sales_goal DOUBLE PRECISION NOT NULL
                    CHECK (sales_goal > 0),
                PRIMARY KEY (employee_id, date),
                FOREIGN KEY (employee_id)
                REFERENCES employees(employee_id)
            )
        """)

        # Table for transactions
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                transaction_id TEXT PRIMARY KEY NOT NULL,
                employee_id TEXT NOT NULL,
                date TEXT NOT NULL,
                time TEXT NOT NULL,
                total_items INTEGER NOT NULL,
                subtotal DOUBLE PRECISION NOT NULL,
                discount DOUBLE PRECISION NOT NULL,
                net_sales DOUBLE PRECISION NOT NULL,
                tax DOUBLE PRECISION NOT NULL,
                final_amount DOUBLE PRECISION NOT NULL,
                transaction_order BIGINT
                    GENERATED ALWAYS AS IDENTITY,
                FOREIGN KEY (employee_id)
                REFERENCES employees(employee_id)
            )
        """)

        # Table for products
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS transaction_items (
                item_id BIGINT GENERATED ALWAYS AS IDENTITY
                    PRIMARY KEY,
                transaction_id TEXT NOT NULL,
                name TEXT NOT NULL,
                unit_price DOUBLE PRECISION NOT NULL,
                quantity INTEGER NOT NULL,
                FOREIGN KEY (transaction_id)
                REFERENCES transactions(transaction_id)
            )
        """)

        # Traffic table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS customer_traffic (
                date TEXT NOT NULL,
                hour TEXT NOT NULL,
                traffic INTEGER NOT NULL CHECK (traffic >= 0),
                PRIMARY KEY (date, hour)
            )
        """)

        # Store's daily sales goal
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS store_sales_goals (
                date TEXT PRIMARY KEY NOT NULL,
                sales_goal DOUBLE PRECISION NOT NULL
                    CHECK (sales_goal > 0)
            )
        """)

        connection.commit()

    except psycopg.Error:
        connection.rollback()
        raise

    finally:
        connection.close()


def save_employee(employee_id, name):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO employees (employee_id, name)
            VALUES (%s, %s)
        """, (employee_id, name))

        connection.commit()
        return True

    except psycopg.IntegrityError:
        connection.rollback()
        return False

    finally:
        connection.close()


def load_employees():
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT employee_id, name
            FROM employees
        """)

        records = cursor.fetchall()

        employees = {}

        for employee_id, name in records:
            employees[employee_id] = {
                "name": name,
                "sales_goals": {}
            }

        cursor.execute("""
            SELECT employee_id, date, sales_goal
            FROM employee_sales_goals
        """)

        for employee_id, date, sales_goal in cursor.fetchall():

            if employee_id in employees:
                employees[employee_id]["sales_goals"][date] = sales_goal

        return employees

    finally:
        connection.close()


def save_employee_sales_goal(employee_id, date, sales_goal):
    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO employee_sales_goals (
                employee_id, date, sales_goal
            )
            VALUES (%s, %s, %s)
            ON CONFLICT(employee_id, date)
            DO UPDATE SET sales_goal = excluded.sales_goal
        """, (employee_id, date, sales_goal))

        connection.commit()
        return True

    except psycopg.Error as error:
        connection.rollback()
        print(f"Database error: {error}")
        return False

    finally:
        connection.close()


def save_transaction(transaction):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO transactions (
                transaction_id,
                employee_id,
                date,
                time,
                total_items,
                subtotal,
                discount,
                net_sales,
                tax,
                final_amount
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            transaction["transaction_id"],
            transaction["employee_id"],
            transaction["date"],
            transaction["time"],
            transaction["total_items"],
            transaction["subtotal"],
            transaction["discount"],
            transaction["net_sales"],
            transaction["tax"],
            transaction["final_amount"]
        ))

        for product in transaction["products"]:
            cursor.execute("""
                INSERT INTO transaction_items (
                    transaction_id,
                    name,
                    unit_price,
                    quantity
                )
                VALUES (%s, %s, %s, %s)
            """, (
                transaction["transaction_id"],
                product["name"],
                product["unit_price"],
                product["quantity"]
            ))

        connection.commit()
        return True

    except psycopg.Error as error:
        connection.rollback()
        print(f"Database error: {error}")
        return False

    finally:
        connection.close()


def load_transactions():
    connection = get_connection()

    try:
        # Access information using column names
        cursor = connection.cursor(row_factory=dict_row)

        cursor.execute("""
            SELECT
                transaction_id,
                employee_id,
                date,
                time,
                total_items,
                subtotal,
                discount,
                net_sales,
                tax,
                final_amount
            FROM transactions
            ORDER BY transaction_order
        """)

        records = cursor.fetchall()
        transactions = []

        for record in records:
            transaction = dict(record)

            cursor.execute("""
                SELECT name, unit_price, quantity
                FROM transaction_items
                WHERE transaction_id = %s
                ORDER BY item_id
            """, (transaction["transaction_id"],))

            products = []

            for product in cursor.fetchall():
                products.append(dict(product))

            transaction["products"] = products

            transactions.append(transaction)

        return transactions

    finally:
        connection.close()


def save_customer_traffic(date, hour, traffic):
    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO customer_traffic (
                date, hour, traffic
            )
            VALUES (%s, %s, %s)
            ON CONFLICT(date, hour)
            DO UPDATE SET traffic = excluded.traffic
        """, (date, hour, traffic))

        connection.commit()
        return True

    except psycopg.Error as error:
        connection.rollback()
        print(f"Database error: {error}")
        return False

    finally:
        connection.close()


def load_customer_traffic():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT date, hour, traffic
            FROM customer_traffic
        """)

        records = cursor.fetchall()

        customer_traffic = {}

        for date, hour, traffic in records:

            if date not in customer_traffic:
                customer_traffic[date] = {}

            customer_traffic[date][hour] = traffic

        return customer_traffic

    finally:
        connection.close()


def save_store_sales_goal(date, sales_goal):
    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO store_sales_goals (
                date, sales_goal
            )
            VALUES (%s, %s)
            ON CONFLICT(date)
            DO UPDATE SET sales_goal = excluded.sales_goal
        """, (date, sales_goal))

        connection.commit()
        return True

    except psycopg.Error as error:
        connection.rollback()
        print(f"Database error: {error}")
        return False

    finally:
        connection.close()


def load_store_sales_goals():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT date, sales_goal
            FROM store_sales_goals
        """)

        records = cursor.fetchall()

        store_sales_goals = {}

        for date, sales_goal in records:
            store_sales_goals[date] = sales_goal

        return store_sales_goals

    finally:
        connection.close()
