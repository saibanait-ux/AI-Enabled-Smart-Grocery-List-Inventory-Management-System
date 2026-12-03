import sqlite3
import csv
import os
from datetime import datetime, date, timedelta

# AI-Enabled Smart Grocery List & Inventory Management System
# Student project using Python and SQLite.
# Recommendations are rule-based demonstrations, not trained AI.

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
DB_PATH = os.path.join(DATA_DIR, "grocery.db")

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def setup_database():
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            category TEXT DEFAULT 'General',
            quantity REAL DEFAULT 0,
            unit TEXT DEFAULT 'pcs',
            min_quantity REAL DEFAULT 1,
            expiry_date TEXT,
            preferred_store TEXT DEFAULT 'Any Store',
            aisle TEXT DEFAULT 'Other'
        );

        CREATE TABLE IF NOT EXISTS price_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id INTEGER NOT NULL,
            price REAL NOT NULL,
            store TEXT,
            recorded_at TEXT NOT NULL,
            FOREIGN KEY(item_id) REFERENCES items(id)
        );

        CREATE TABLE IF NOT EXISTS consumption (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id INTEGER NOT NULL,
            quantity REAL NOT NULL,
            consumed_at TEXT NOT NULL,
            FOREIGN KEY(item_id) REFERENCES items(id)
        );

        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            message TEXT NOT NULL,
            alert_type TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        """)

def seed_data():
    with connect() as db:
        count = db.execute("SELECT COUNT(*) FROM items").fetchone()[0]
        if count:
            return

        today = date.today()
        samples = [
            ("Milk", "Dairy", 2, "litre", 1, today + timedelta(days=2), "Reliance Smart", "Dairy"),
            ("Rice", "Grains", 2, "kg", 3, today + timedelta(days=180), "D-Mart", "Grains"),
            ("Bread", "Bakery", 1, "packet", 1, today + timedelta(days=1), "D-Mart", "Bakery"),
            ("Eggs", "Dairy", 6, "pcs", 6, today + timedelta(days=7), "Reliance Smart", "Dairy"),
            ("Tomatoes", "Vegetables", 1, "kg", 2, today + timedelta(days=4), "Local Market", "Vegetables"),
            ("Cooking Oil", "Essentials", 2, "litre", 1, today + timedelta(days=150), "D-Mart", "Essentials")
        ]

        for row in samples:
            db.execute("""
                INSERT INTO items
                (name, category, quantity, unit, min_quantity,
                 expiry_date, preferred_store, aisle)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                row[0], row[1], row[2], row[3], row[4],
                row[5].isoformat(), row[6], row[7]
            ))

        # Sample price records
        prices = [
            ("Milk", 60, "Reliance Smart"),
            ("Milk", 58, "D-Mart"),
            ("Milk", 62, "Local Market"),
            ("Rice", 75, "D-Mart"),
            ("Rice", 72, "Reliance Smart"),
            ("Bread", 40, "D-Mart"),
            ("Eggs", 72, "Reliance Smart")
        ]

        for name, price, store in prices:
            item = db.execute(
                "SELECT id FROM items WHERE name = ?", (name,)
            ).fetchone()
            db.execute("""
                INSERT INTO price_history
                (item_id, price, store, recorded_at)
                VALUES (?, ?, ?, ?)
            """, (item["id"], price, store, datetime.now().isoformat()))

        # Sample consumption history
        milk = db.execute(
            "SELECT id FROM items WHERE name='Milk'"
        ).fetchone()
        rice = db.execute(
            "SELECT id FROM items WHERE name='Rice'"
        ).fetchone()

        for days_ago in (3, 8, 13, 18, 23):
            db.execute("""
                INSERT INTO consumption
                (item_id, quantity, consumed_at)
                VALUES (?, ?, ?)
            """, (
                milk["id"], 1,
                (datetime.now() - timedelta(days=days_ago)).isoformat()
            ))

        for days_ago in (5, 12, 19):
            db.execute("""
                INSERT INTO consumption
                (item_id, quantity, consumed_at)
                VALUES (?, ?, ?)
            """, (
                rice["id"], 0.5,
                (datetime.now() - timedelta(days=days_ago)).isoformat()
            ))

def heading(title):
    print("\n" + "=" * 55)
    print(title.center(55))
    print("=" * 55)

def get_item(name):
    with connect() as db:
        return db.execute(
            "SELECT * FROM items WHERE name = ? COLLATE NOCASE",
            (name.strip(),)
        ).fetchone()

def add_item():
    heading("ADD GROCERY ITEM")
    name = input("Item name: ").strip()
    if not name:
        print("Item name is required.")
        return

    if get_item(name):
        print("This item already exists. Update its quantity instead.")
        return

    category = input("Category: ").strip() or "General"
    quantity = float(input("Current quantity: "))
    unit = input("Unit (kg/litre/pcs/packet): ").strip() or "pcs"
    minimum = float(input("Minimum stock level: "))
    expiry = input("Expiry date (YYYY-MM-DD, blank if unknown): ").strip()
    store = input("Preferred store: ").strip() or "Any Store"
    aisle = input("Store aisle: ").strip() or "Other"

    if expiry:
        datetime.strptime(expiry, "%Y-%m-%d")

    with connect() as db:
        db.execute("""
            INSERT INTO items
            (name, category, quantity, unit, min_quantity,
             expiry_date, preferred_store, aisle)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (name, category, quantity, unit, minimum,
              expiry or None, store, aisle))

    print("Item added successfully.")

def show_inventory():
    heading("GROCERY INVENTORY")
    with connect() as db:
        items = db.execute(
            "SELECT * FROM items ORDER BY name"
        ).fetchall()

    if not items:
        print("No grocery items found.")
        return

    for item in items:
        expiry = item["expiry_date"] or "Not recorded"
        status = "LOW STOCK" if item["quantity"] <= item["min_quantity"] else "OK"
        print(
            f'{item["name"]:<16} '
            f'{item["quantity"]:>6g} {item["unit"]:<8} '
            f'| {item["category"]:<12} | {status:<9} | Expiry: {expiry}'
        )

def add_stock():
    heading("UPDATE STOCK")
    name = input("Item name: ").strip()
    item = get_item(name)

    if not item:
        print("Item not found.")
        return

    amount = float(input("Quantity to add: "))
    if amount <= 0:
        print("Quantity must be positive.")
        return

    with connect() as db:
        db.execute(
            "UPDATE items SET quantity = quantity + ? WHERE id = ?",
            (amount, item["id"])
        )

    print("Stock updated successfully.")

def consume_stock():
    heading("RECORD ITEM CONSUMPTION")
    name = input("Item name: ").strip()
    item = get_item(name)

    if not item:
        print("Item not found.")
        return

    amount = float(input("Quantity consumed: "))
    if amount <= 0 or amount > item["quantity"]:
        print("Enter a valid quantity within available stock.")
        return

    with connect() as db:
        db.execute(
            "UPDATE items SET quantity = quantity - ? WHERE id = ?",
            (amount, item["id"])
        )
        db.execute("""
            INSERT INTO consumption (item_id, quantity, consumed_at)
            VALUES (?, ?, ?)
        """, (item["id"], amount, datetime.now().isoformat()))

    print("Consumption recorded successfully.")

def update_store_aisle():
    heading("UPDATE STORE AND AISLE")
    name = input("Item name: ").strip()
    item = get_item(name)

    if not item:
        print("Item not found.")
        return

    store = input("Preferred store: ").strip() or item["preferred_store"]
    aisle = input("Preferred aisle: ").strip() or item["aisle"]

    with connect() as db:
        db.execute("""
            UPDATE items
            SET preferred_store = ?, aisle = ?
            WHERE id = ?
        """, (store, aisle, item["id"]))

    print("Store and aisle updated.")

def show_aisle_list():
    heading("SHOPPING LIST — GROUPED BY AISLE")
    with connect() as db:
        items = db.execute("""
            SELECT * FROM items
            WHERE quantity <= min_quantity
            ORDER BY aisle, name
        """).fetchall()

    if not items:
        print("No items currently need restocking.")
        return

    current_aisle = None
    for item in items:
        if item["aisle"] != current_aisle:
            current_aisle = item["aisle"]
            print(f"\n[{current_aisle.upper()}]")
        print(
            f'  - {item["name"]}: buy more '
            f'(available: {item["quantity"]:g} {item["unit"]})'
        )
        print(f'    Preferred store: {item["preferred_store"]}')

def add_price():
    heading("RECORD GROCERY PRICE")
    name = input("Item name: ").strip()
    item = get_item(name)

    if not item:
        print("Item not found.")
        return

    price = float(input("Current price: "))
    store = input("Store name: ").strip() or "Unknown"

    if price <= 0:
        print("Price must be positive.")
        return

    with connect() as db:
        db.execute("""
            INSERT INTO price_history
            (item_id, price, store, recorded_at)
            VALUES (?, ?, ?, ?)
        """, (item["id"], price, store, datetime.now().isoformat()))

    print("Price recorded successfully.")

def show_price_history():
    heading("PRICE HISTORY — LAST FIVE RECORDS")
    name = input("Item name: ").strip()
    item = get_item(name)

    if not item:
        print("Item not found.")
        return

    with connect() as db:
        prices = db.execute("""
            SELECT price, store, recorded_at
            FROM price_history
            WHERE item_id = ?
            ORDER BY recorded_at DESC, id DESC
            LIMIT 5
        """, (item["id"],)).fetchall()

    if not prices:
        print("No price records available.")
        return

    for row in prices:
        print(
            f'₹{row["price"]:.2f} | {row["store"]} | '
            f'{row["recorded_at"][:10]}'
        )

    if len(prices) >= 2:
        latest = prices[0]["price"]
        previous = prices[1]["price"]

        if latest > previous:
            print("Price trend: ↑ Increasing")
        elif latest < previous:
            print("Price trend: ↓ Decreasing")
        else:
            print("Price trend: → Unchanged")
    else:
        print("Price trend: Not enough records")

def show_alerts():
    heading("EXPIRY AND LOW-STOCK ALERTS")
    today = date.today()
    limit = today + timedelta(days=3)

    with connect() as db:
        items = db.execute(
            "SELECT * FROM items ORDER BY name"
        ).fetchall()

    found = False

    for item in items:
        if item["quantity"] <= item["min_quantity"]:
            print(f'LOW STOCK: {item["name"]}')
            found = True

        if item["expiry_date"]:
            expiry = date.fromisoformat(item["expiry_date"])

            if expiry < today:
                print(f'EXPIRED: {item["name"]} — {expiry}')
                found = True
            elif expiry <= limit:
                print(f'EXPIRING SOON: {item["name"]} — {expiry}')
                found = True

    if not found:
        print("No current alerts. Your inventory looks good.")

def usage_report():
    heading("30-DAY CONSUMPTION AND USAGE")
    cutoff = (datetime.now() - timedelta(days=30)).isoformat()

    with connect() as db:
        items = db.execute("SELECT * FROM items").fetchall()

        for item in items:
            total = db.execute("""
                SELECT COALESCE(SUM(quantity), 0)
                FROM consumption
                WHERE item_id = ? AND consumed_at >= ?
            """, (item["id"], cutoff)).fetchone()[0]

            daily = total / 30
            if daily > 0:
                days_left = item["quantity"] / daily
                estimate = f"{days_left:.1f} days of stock remaining"
            else:
                estimate = "Not enough usage data"

            print(
                f'{item["name"]:<16} '
                f'Used: {total:g} {item["unit"]} | {estimate}'
            )

def barcode_demo():
    heading("DEMO BARCODE LOOKUP")
    barcode = input("Enter demo barcode (890001): ").strip()

    demo_products = {
        "890001": ("Milk", 1, "litre"),
        "890002": ("Rice", 1, "kg"),
        "890003": ("Bread", 1, "packet"),
        "890004": ("Eggs", 6, "pcs")
    }

    if barcode not in demo_products:
        print("Barcode not found in the sample database.")
        return

    name, quantity, unit = demo_products[barcode]
    print(f"Product found: {name}")
    print(f"Suggested quantity: {quantity} {unit}")
    print("Demo lookup only — no external barcode service is connected.")

def receipt_demo():
    heading("DEMO RECEIPT IMPORT")
    print("Sample receipt:")
    print("Milk       ₹60")
    print("Bread      ₹40")
    print("Rice       ₹75")

    print("\nThis is a simulated receipt preview.")
    print("Real OCR and image/PDF extraction require an OCR integration.")

def export_reports():
    heading("EXPORT CSV REPORTS")

    with connect() as db:
        items = db.execute(
            "SELECT * FROM items ORDER BY name"
        ).fetchall()

        with open(
            os.path.join(OUTPUT_DIR, "inventory_report.csv"),
            "w", newline="", encoding="utf-8"
        ) as file:
            writer = csv.writer(file)
            writer.writerow([
                "Name", "Category", "Quantity", "Unit",
                "Minimum Stock", "Expiry Date",
                "Preferred Store", "Aisle"
            ])

            for item in items:
                writer.writerow([
                    item["name"], item["category"],
                    item["quantity"], item["unit"],
                    item["min_quantity"], item["expiry_date"],
                    item["preferred_store"], item["aisle"]
                ])

        prices = db.execute("""
            SELECT items.name, price_history.price,
                   price_history.store, price_history.recorded_at
            FROM price_history
            JOIN items ON items.id = price_history.item_id
            ORDER BY price_history.recorded_at DESC
        """).fetchall()

        with open(
            os.path.join(OUTPUT_DIR, "price_history.csv"),
            "w", newline="", encoding="utf-8"
        ) as file:
            writer = csv.writer(file)
            writer.writerow(["Item", "Price", "Store", "Date"])
            for row in prices:
                writer.writerow(list(row))

    print("Reports saved in the outputs folder:")
    print("- inventory_report.csv")
    print("- price_history.csv")

def dashboard():
    heading("SMART GROCERY DASHBOARD")

    with connect() as db:
        items = db.execute("SELECT * FROM items").fetchall()
        total = len(items)
        low = sum(
            1 for item in items
            if item["quantity"] <= item["min_quantity"]
        )

        today = date.today()
        expiring = 0
        expired = 0

        for item in items:
            if item["expiry_date"]:
                expiry = date.fromisoformat(item["expiry_date"])
                if expiry < today:
                    expired += 1
                elif expiry <= today + timedelta(days=3):
                    expiring += 1

        total_prices = db.execute(
            "SELECT COUNT(*) FROM price_history"
        ).fetchone()[0]

        total_consumption = db.execute(
            "SELECT COUNT(*) FROM consumption"
        ).fetchone()[0]

    print(f"Total grocery items       : {total}")
    print(f"Low-stock items            : {low}")
    print(f"Expiring within 3 days     : {expiring}")
    print(f"Expired items              : {expired}")
    print(f"Price records              : {total_prices}")
    print(f"Consumption records        : {total_consumption}")

    print("\nSystem recommendation:")
    if low or expiring or expired:
        print("Review alerts and prepare your next shopping list.")
    else:
        print("Inventory is currently in a healthy state.")

def main():
    setup_database()
    seed_data()

    while True:
        heading("AI-ENABLED SMART GROCERY MANAGER")
        print("1. Dashboard")
        print("2. View inventory")
        print("3. Add grocery item")
        print("4. Add stock")
        print("5. Record consumption")
        print("6. View expiry and low-stock alerts")
        print("7. Smart restock list by aisle")
        print("8. Update preferred store and aisle")
        print("9. Record grocery price")
        print("10. View last five prices and trend")
        print("11. 30-day usage report")
        print("12. Demo barcode lookup")
        print("13. Demo receipt import")
        print("14. Export CSV reports")
        print("0. Exit")

        choice = input("\nSelect an option: ").strip()

        try:
            actions = {
                "1": dashboard,
                "2": show_inventory,
                "3": add_item,
                "4": add_stock,
                "5": consume_stock,
                "6": show_alerts,
                "7": show_aisle_list,
                "8": update_store_aisle,
                "9": add_price,
                "10": show_price_history,
                "11": usage_report,
                "12": barcode_demo,
                "13": receipt_demo,
                "14": export_reports
            }

            if choice == "0":
                print("Thank you for using Smart Grocery Manager.")
                break

            action = actions.get(choice)

            if action:
                action()
            else:
                print("Invalid option. Please try again.")

        except ValueError:
            print("Invalid number or date. Please check your input.")
        except sqlite3.Error as error:
            print("Database error:", error)
        except Exception as error:
            print("Something went wrong:", error)

        input("\nPress Enter to return to the menu...")

if __name__ == "__main__":
    main()
                         
