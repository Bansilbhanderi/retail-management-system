import sqlite3



def initialize_database():
    connection = sqlite3.connect("retail_management.db")
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employees(
        employee_id TEXT PRIMARY KEY NOT NULL,
        name TEXT NOT NULL
    )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employee_sales_goals (
            employee_id TEXT NOT NULL,
            date TEXT NOT NULL,
            sales_goal REAL NOT NULL CHECK (sales_goal > 0),
            PRIMARY KEY (employee_id, date),
            FOREIGN KEY (employee_id)
            REFERENCES employees(employee_id)
        )
    """)

    # table for transaction
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            transaction_id TEXT PRIMARY KEY NOT NULL,
            employee_id TEXT NOT NULL,
            date TEXT NOT NULL,
            time TEXT NOT NULL,
            total_items INTEGER NOT NULL,
            subtotal REAL NOT NULL,
            discount REAL NOT NULL,
            net_sales REAL NOT NULL,
            tax REAL NOT NULL,
            final_amount REAL NOT NULL,
            FOREIGN KEY (employee_id)
            REFERENCES employees(employee_id)
        )
    """)

    #table for products
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transaction_items (
            item_id INTEGER PRIMARY KEY AUTOINCREMENT,
            transaction_id TEXT NOT NULL,
            name TEXT NOT NULL,
            unit_price REAL NOT NULL,
            quantity INTEGER NOT NULL,
            FOREIGN KEY (transaction_id)
            REFERENCES transactions(transaction_id)
        )
    """)

    #traffic table
    cursor.execute("""
            CREATE TABLE IF NOT EXISTS customer_traffic (
                date TEXT NOT NULL,
                hour TEXT NOT NULL,
                traffic INTEGER NOT NULL CHECK (traffic >= 0),
                PRIMARY KEY (date, hour)
            )
        """)

    #stores daily sales goal
    cursor.execute("""
            CREATE TABLE IF NOT EXISTS store_sales_goals (
                date TEXT PRIMARY KEY NOT NULL,
                sales_goal REAL NOT NULL CHECK (sales_goal > 0)
            )
        """)
    connection.commit()
    connection.close()



def save_employee(employee_id, name):
    connection = sqlite3.connect("retail_management.db")
    cursor = connection.cursor()

    try:
        cursor.execute("""
        INSERT INTO employees (employee_id, name)
        values (?, ?)
        """, (employee_id , name))

        connection.commit()
        return True


    except sqlite3.IntegrityError:
        connection.rollback()
        return False

    finally:
        connection.close()

def load_employees():
    connection = sqlite3.connect("retail_management.db")
    cursor = connection.cursor()

    try:
        cursor.execute("SELECT employee_id, name FROM employees")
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
    connection = sqlite3.connect("retail_management.db")

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        connection.execute("""
            INSERT INTO employee_sales_goals
                (employee_id, date, sales_goal)
            VALUES (?, ?, ?)
            ON CONFLICT(employee_id, date)
            DO UPDATE SET sales_goal = excluded.sales_goal
        """, (employee_id, date, sales_goal))

        connection.commit()
        return True

    except sqlite3.Error as error:
        connection.rollback()
        print(f"Database error: {error}")
        return False

    finally:
        connection.close()
def save_transaction(transaction):
    connection = sqlite3.connect("retail_management.db")

    try:
        connection.execute("PRAGMA foreign_keys = ON")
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
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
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
                VALUES (?, ?, ?, ?)
            """, (
                transaction["transaction_id"],
                product["name"],
                product["unit_price"],
                product["quantity"]
            ))

        connection.commit()
        return True

    except sqlite3.Error as error:
        connection.rollback()
        print(f"Database error: {error}")
        return False

    finally:
        connection.close()

def load_transactions():
    connection = sqlite3.connect("retail_management.db")

    try:
        connection.row_factory = sqlite3.Row #access information using column names and easily convert each row into a dictionary.
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM transactions
            ORDER BY rowid
        """)

        records = cursor.fetchall()
        transactions = []

        for record in records:
            transaction = dict(record)

            cursor.execute("""
                SELECT name, unit_price, quantity
                FROM transaction_items
                WHERE transaction_id = ?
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
    connection = sqlite3.connect("retail_management.db")

    try:
        connection.execute("""
            INSERT INTO customer_traffic (
                date, hour, traffic
            )
            VALUES (?, ?, ?)
            ON CONFLICT(date, hour)
            DO UPDATE SET traffic = excluded.traffic
        """, (date, hour, traffic))

        connection.commit()
        return True

    except sqlite3.Error as error:
        connection.rollback()
        print(f"Database error: {error}")
        return False

    finally:
        connection.close()

def load_customer_traffic():
    connection = sqlite3.connect("retail_management.db")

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
    connection = sqlite3.connect("retail_management.db")

    try:
        connection.execute("""
            INSERT INTO store_sales_goals (
                date, sales_goal
            )
            VALUES (?, ?)
            ON CONFLICT(date)
            DO UPDATE SET sales_goal = excluded.sales_goal
        """, (date, sales_goal))

        connection.commit()
        return True

    except sqlite3.Error as error:
        connection.rollback()
        print(f"Database error: {error}")
        return False

    finally:
        connection.close()


def load_store_sales_goals():
    connection = sqlite3.connect("retail_management.db")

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










