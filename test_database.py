import psycopg
from psycopg import sql

from database import (
    get_connection,
    load_employees,
    load_transactions,
    load_customer_traffic,
    load_store_sales_goals
)


def test_database():

    # Connect to the PostgreSQL database
    try:
        connection = get_connection()

    except (psycopg.Error, KeyError) as error:
        print(f"FAILED: Database connection: {error}")
        return

    cursor = connection.cursor()

    expected_tables = [
        "employees",
        "employee_sales_goals",
        "transactions",
        "transaction_items",
        "customer_traffic",
        "store_sales_goals"
    ]

    all_passed = True

    try:
        # Prevent database modifications during testing
        cursor.execute("SET TRANSACTION READ ONLY")

        print("RETAIL MANAGEMENT SYSTEM - DATABASE TEST")

        # Test 1: Check database connection
        cursor.execute("SELECT 1")
        connection_result = cursor.fetchone()

        if connection_result == (1,):
            print("\nPASS: Database connection")
        else:
            print("\nFAIL: Database connection")
            all_passed = False

        # Test 2: Check all database tables
        cursor.execute("""
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = 'public'
            AND table_type = 'BASE TABLE'
        """)

        existing_tables = {
            record[0] for record in cursor.fetchall()
        }

        print("\nTABLE VERIFICATION")
        print("-" * 60)

        for table in expected_tables:
            if table in existing_tables:
                print(f"PASS: {table}")
            else:
                print(f"FAIL: {table} is missing!")
                all_passed = False

        if not all_passed:
            print("\nDatabase checks failed.")
            return

        # Test 3: Count records
        print("\nDATABASE RECORD COUNTS")
        print("-" * 60)

        for table in expected_tables:

            cursor.execute(
                sql.SQL("SELECT COUNT(*) FROM {}").format(
                    sql.Identifier("public", table)
                )
            )

            count = cursor.fetchone()[0]

            print(f"{table:<25} {count:>10}")

        # Test 4: Check foreign key relationships
        foreign_key_checks = [

            (
                "Employee sales goals",
                """
                SELECT COUNT(*)
                FROM public.employee_sales_goals AS goals
                LEFT JOIN public.employees AS employees
                    ON goals.employee_id = employees.employee_id
                WHERE employees.employee_id IS NULL
                """
            ),

            (
                "Transactions",
                """
                SELECT COUNT(*)
                FROM public.transactions AS transactions
                LEFT JOIN public.employees AS employees
                    ON transactions.employee_id = employees.employee_id
                WHERE employees.employee_id IS NULL
                """
            ),

            (
                "Transaction items",
                """
                SELECT COUNT(*)
                FROM public.transaction_items AS items
                LEFT JOIN public.transactions AS transactions
                    ON items.transaction_id = transactions.transaction_id
                WHERE transactions.transaction_id IS NULL
                """
            )
        ]

        print("\nFOREIGN KEY RELATIONSHIPS")
        print("-" * 60)

        for name, query in foreign_key_checks:

            cursor.execute(query)

            foreign_key_errors = cursor.fetchone()[0]

            if foreign_key_errors == 0:
                print(f"PASS: {name}")
            else:
                print(
                    f"FAIL: {name} contains "
                    f"{foreign_key_errors} invalid records"
                )

                all_passed = False

        # Test 5: Test all loading functions
        print("\nLOADING FUNCTIONS")
        print("-" * 60)

        loading_functions = [
            ("Employees", load_employees, dict),
            ("Transactions", load_transactions, list),
            ("Customer traffic", load_customer_traffic, dict),
            ("Store sales goals", load_store_sales_goals, dict)
        ]

        for name, function, expected_type in loading_functions:

            try:
                data = function()

                if isinstance(data, expected_type):
                    print(f"PASS: {name} loaded successfully")
                else:
                    print(f"FAIL: {name} returned incorrect type")
                    all_passed = False

            except Exception as error:
                print(f"FAIL: {name}: {error}")
                all_passed = False

        if all_passed:
            print("\nALL DATABASE CHECKS PASSED!")
        else:
            print("\nSOME DATABASE CHECKS FAILED!")

    except psycopg.Error as error:
        print(f"Database testing error: {error}")

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    test_database()