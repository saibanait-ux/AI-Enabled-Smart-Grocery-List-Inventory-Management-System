
import sqlite3
from datetime import date, timedelta

# AI-Enabled Smart Grocery List and Inventory Management
# Simple Python version - no external packages required

DB_NAME = "grocery_inventory.db"


def connect():
    return sqlite3.connect(DB_NAME)


def setup():
    con = connect()
    cur = con.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE,
            category TEXT,
            quantity INTEGER,
            minimum_stock INTEGER,
            unit TEXT,
            price REAL,
            expiry TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS usage_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_name TEXT,
            quantity_used INTEGER,
            usage_date TEXT
        )
    """)

    cur.execute("SELECT COUNT(*) FROM inventory")

    if cur.fetchone()[0] == 0:
        samples = [
            ("Rice", "Grains", 5, 2, "kg", 60,
             str(date.today() + timedelta(days=180))),
            ("Milk", "Dairy", 2, 3, "litre", 30,
             str(date.today() + timedelta(days=4))),
            ("Bread", "Bakery", 1, 2, "packet", 40,
             str(date.today() + timedelta(days=3))),
            ("Apples", "Fruits", 6, 3, "pieces", 15,
             str(date.today() + timedelta(days=7))),
            ("Cooking Oil", "Essentials", 1, 2, "litre", 140,
             str(date.today() + timedelta(days=200)))
        ]

        cur.executemany("""
            INSERT INTO inventory
            (name, category, quantity, minimum_stock,
             unit, price, expiry)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, samples)

    con.commit()
    con.close()


def show_inventory():
    con = connect()
    cur = con.cursor()

    cur.execute("SELECT * FROM inventory ORDER BY name")
    rows = cur.fetchall()

    print("\n========== GROCERY INVENTORY ==========")

    if not rows:
        print("No products available.")

    for row in rows:
        print(
            "ID:", row[0],
            "| Product:", row[1],
            "| Category:", row[2],
            "| Quantity:", row[3], row[5],
            "| Minimum:", row[4],
            "| Price: Rs.", row[6],
            "| Expiry:", row[7]
        )

    con.close()


def add_product():
    print("\n========== ADD PRODUCT ==========")

    name = input("Product name: ").strip()
    if not name:
        print("Product name cannot be empty.")
        return

    category = input("Category: ").strip() or "Other"
    unit = input("Unit (kg/litre/pieces): ").strip() or "pieces"

    try:
        quantity = int(input("Quantity: "))
        minimum = int(input("Minimum stock: "))
        price = float(input("Price per unit: "))
        expiry = input("Expiry date (YYYY-MM-DD): ").strip()

        if quantity < 0 or minimum < 0 or price < 0:
            print("Values cannot be negative.")
            return

        date.fromisoformat(expiry)

    except ValueError:
        print("Invalid number or date. Please try again.")
        return

    con = connect()
    try:
        con.execute("""
            INSERT INTO inventory
            (name, category, quantity, minimum_stock,
             unit, price, expiry)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (name, category, quantity, minimum, unit, price, expiry))

        con.commit()
        print("Product added successfully.")

    except sqlite3.IntegrityError:
        print("This product already exists.")

    finally:
        con.close()


def update_stock():
    show_inventory()

    try:
        item_id = int(input("\nEnter product ID: "))
        quantity = int(input("Enter new quantity: "))

        if quantity < 0:
            print("Quantity cannot be negative.")
            return

    except ValueError:
        print("Please enter valid numbers.")
        return

    con = connect()
    cur = con.cursor()

    cur.execute(
        "UPDATE inventory SET quantity=? WHERE id=?",
        (quantity, item_id)
    )

    con.commit()

    if cur.rowcount:
        print("Stock updated successfully.")
    else:
        print("Product ID not found.")

    con.close()


def consume_product():
    show_inventory()

    try:
        item_id = int(input("\nEnter product ID: "))
        used = int(input("Quantity consumed: "))

        if used <= 0:
            print("Consumption must be greater than zero.")
            return

    except ValueError:
        print("Please enter valid numbers.")
        return

    con = connect()
    cur = con.cursor()

    cur.execute(
        "SELECT name, quantity FROM inventory WHERE id=?",
        (item_id,)
    )

    item = cur.fetchone()

    if item is None:
        print("Product not found.")
    elif used > item[1]:
        print("Not enough stock available.")
    else:
        cur.execute(
            "UPDATE inventory SET quantity=quantity-? WHERE id=?",
            (used, item_id)
        )

        cur.execute("""
            INSERT INTO usage_log
            (item_name, quantity_used, usage_date)
            VALUES (?, ?, ?)
        """, (item[0], used, str(date.today())))

        con.commit()
        print("Consumption recorded successfully.")

    con.close()


def show_alerts():
    con = connect()
    cur = con.cursor()

    cur.execute("SELECT name, quantity, minimum_stock FROM inventory")
    rows = cur.fetchall()

    print("\n========== LOW STOCK ALERTS ==========")

    found = False

    for name, quantity, minimum in rows:
        if quantity <= minimum:
            found = True
            print(name, "- Restock required!")

    if not found:
        print("No low-stock products.")

    print("\n========== EXPIRY ALERTS ==========")

    today = date.today()
    limit = today + timedelta(days=7)

    cur.execute("SELECT name, expiry FROM inventory")

    found = False

    for name, expiry in cur.fetchall():
        try:
            expiry_date = date.fromisoformat(expiry)

            if today <= expiry_date <= limit:
                found = True
                print(name, "- Expires on", expiry)

            elif expiry_date < today:
                found = True
                print(name, "- EXPIRED!")

        except ValueError:
            print(name, "- Invalid expiry date.")

    if not found:
        print("No expiry alerts.")

    con.close()


def restock_list():
    con = connect()
    cur = con.cursor()

    cur.execute("""
        SELECT name, quantity, minimum_stock, unit
        FROM inventory
        WHERE quantity <= minimum_stock
    """)

    rows = cur.fetchall()

    print("\n========== SMART RESTOCK LIST ==========")

    if not rows:
        print("No restocking required.")
    else:
        for name, quantity, minimum, unit in rows:
            suggested = max(1, minimum * 2 - quantity)

            print(
                name,
                "| Current:", quantity, unit,
                "| Suggested purchase:", suggested, unit
            )

    con.close()


def usage_report():
    con = connect()
    cur = con.cursor()

    cur.execute("""
        SELECT item_name, SUM(quantity_used)
        FROM usage_log
        GROUP BY item_name
    """)

    rows = cur.fetchall()

    print("\n========== CONSUMPTION REPORT ==========")

    if not rows:
        print("No consumption records yet.")
    else:
        for name, quantity in rows:
            print(name, "- Total consumed:", quantity)

    con.close()


def price_report():
    con = connect()
    cur = con.cursor()

    cur.execute("SELECT name, price FROM inventory")

    print("\n========== GROCERY PRICE REPORT ==========")

    for name, price in cur.fetchall():
        print(name, "- Rs.", price)

    con.close()


def export_inventory():
    con = connect()
    cur = con.cursor()

    cur.execute("SELECT * FROM inventory")
    rows = cur.fetchall()

    with open("inventory_report.csv", "w", encoding="utf-8") as file:
        file.write(
            "ID,Name,Category,Quantity,Minimum,Unit,Price,Expiry\n"
        )

        for row in rows:
            safe_row = [
                str(value).replace(",", " ") for value in row
            ]
            file.write(",".join(safe_row) + "\n")

    con.close()
    print("Report saved as inventory_report.csv")


def main():
    setup()

    while True:
        print("\n" + "=" * 45)
        print(" AI-ENABLED SMART GROCERY MANAGEMENT")
        print("=" * 45)

        print("1. View Inventory")
        print("2. Add Grocery Product")
        print("3. Update Stock")
        print("4. Record Consumption")
        print("5. Low Stock and Expiry Alerts")
        print("6. Smart Restock Suggestions")
        print("7. Consumption Report")
        print("8. Grocery Price Report")
        print("9. Export Inventory CSV")
        print("0. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            show_inventory()
        elif choice == "2":
            add_product()
        elif choice == "3":
            update_stock()
        elif choice == "4":
            consume_product()
        elif choice == "5":
            show_alerts()
        elif choice == "6":
            restock_list()
        elif choice == "7":
            usage_report()
        elif choice == "8":
            price_report()
        elif choice == "9":
            export_inventory()
        elif choice == "0":
            print("Thank you for using Smart Grocery Manager!")
            break
        else:
            print("Invalid choice. Please select again.")


if __name__ == "__main__":
    main()
