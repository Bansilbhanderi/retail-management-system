import sqlite3
from pathlib import Path

from database import (
    load_employees,
    load_transactions,
    load_customer_traffic,
    load_store_sales_goals
)


def test_database():
    database_path = Path("retail_management.db")

    if not database_path.is_file():
        print("FAILED: Database file does not exist!")
        return

    connection = sqlite3.connect(
        database_path.resolve().as_uri() + "?mode=ro",
        uri=True
    )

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
        print("RETAIL MANAGEMENT SYSTEM - DATABASE TEST")
        # Test 1: Check database integrity
        cursor.execute("PRAGMA integrity_check")
        integrity = cursor.fetchall()

        if integrity == [("ok",)]:
            print("\nPASS: Database integrity")
        else:
            print("\nFAIL: Database integrity")
            print(integrity)
            all_passed = False

        # Test 2: Check all database tables
        cursor.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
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
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]

            print(f"{table:<25} {count:>10}")

        # Test 4: Check foreign key relationships
        cursor.execute("PRAGMA foreign_key_check")
        foreign_key_errors = cursor.fetchall()

        if not foreign_key_errors:
            print("\nPASS: Foreign key relationships")
        else:
            print("\nFAIL: Foreign key relationships")
            print(foreign_key_errors)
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
            print("ALL DATABASE CHECKS PASSED!")
        else:
            print("SOME DATABASE CHECKS FAILED!")

    except sqlite3.Error as error:
        print(f"Database testing error: {error}")

    finally:
        connection.close()


if __name__ == "__main__":
    test_database()