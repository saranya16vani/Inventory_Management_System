import sqlite3
from tabulate import tabulate
import datetime

DB_NAME = "inventory.db"

# ------------------ DATABASE ------------------

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS suppliers (
            supplier_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            mobile TEXT NOT NULL,
            address TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            mobile TEXT NOT NULL,
            address TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            product_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            unit_quantity INTEGER NOT NULL,
            total_quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            supplier_id INTEGER NOT NULL,
            FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customer_orders (
            order_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            date TEXT NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS supplier_orders (
            order_id INTEGER PRIMARY KEY AUTOINCREMENT,
            supplier_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            date TEXT NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id),
            FOREIGN KEY (product_id) REFERENCES products(product_id)
        )
    """)

    cursor.execute("SELECT * FROM users WHERE role='admin'")
    if not cursor.fetchone():
        cursor.execute(
            "INSERT INTO users (username,password,role) VALUES (?,?,?)",
            ("admin", "admin123", "admin")
        )
        print("Default admin created: username=admin, password=admin123")

    conn.commit()
    conn.close()


# ------------------ HELPERS ------------------

def show_table(rows, headers):
    if rows:
        print(tabulate(rows, headers=headers, tablefmt="grid"))
    else:
        print("No records found.")


# ------------------ AUTH ------------------

def login():
    username = input("Enter username/email: ")
    password = input("Enter password: ")

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT user_id, username, role FROM users WHERE username=? AND password=?",
        (username, password)
    )
    user = cursor.fetchone()

    if not user:
        conn.close()
        print("Invalid login!")
        return None, None

    role = user[2]
    uid = user[0]

    if role == "customer":
        cursor.execute("SELECT customer_id FROM customers WHERE email=?", (username,))
        row = cursor.fetchone()
        uid = row[0] if row else None

    elif role == "supplier":
        cursor.execute("SELECT supplier_id FROM suppliers WHERE email=?", (username,))
        row = cursor.fetchone()
        uid = row[0] if row else None

    conn.close()
    return role, uid


def register_customer():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    name = input("Name: ")
    email = input("Email: ")
    mobile = input("Mobile (password): ")
    address = input("Address: ")

    try:
        cursor.execute(
            "INSERT INTO customers (name,email,mobile,address) VALUES (?,?,?,?)",
            (name, email, mobile, address)
        )
        cursor.execute(
            "INSERT INTO users (username,password,role) VALUES (?,?,?)",
            (email, mobile, "customer")
        )
        conn.commit()
        print("Customer registered successfully!")
    except sqlite3.IntegrityError:
        print("Email already exists.")
    finally:
        conn.close()


# ------------------ COMMON VIEWS ------------------

def view_products():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM products")
    rows = cursor.fetchall()
    conn.close()

    show_table(
        rows,
        ["ProductID", "Name", "Category", "UnitPrice", "TotalQty", "TotalPrice", "SupplierID"]
    )


def view_suppliers():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM suppliers")
    rows = cursor.fetchall()
    conn.close()

    show_table(rows, ["SupplierID", "Name", "Email", "Mobile", "Address"])


def view_customers():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM customers")
    rows = cursor.fetchall()
    conn.close()

    show_table(rows, ["CustomerID", "Name", "Email", "Mobile", "Address"])


# ------------------ ADMIN ------------------

def manage_staff():
    while True:
        print("\n--- Manage Staff ---")
        print("1. Add Staff")
        print("2. View Staff")
        print("3. Update Staff Password")
        print("4. Delete Staff")
        print("5. Back")

        choice = input("Choice: ")
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        if choice == "1":
            uname = input("Username: ")
            pwd = input("Password: ")
            try:
                cursor.execute(
                    "INSERT INTO users (username,password,role) VALUES (?,?,?)",
                    (uname, pwd, "staff")
                )
                conn.commit()
                print("Staff added.")
            except sqlite3.IntegrityError:
                print("Username already exists.")

        elif choice == "2":
            cursor.execute("SELECT * FROM users WHERE role='staff'")
            show_table(cursor.fetchall(), ["UserID", "Username", "Password", "Role"])

        elif choice == "3":
            uid = int(input("Enter staff user_id: "))
            new_pwd = input("Enter new password: ")
            cursor.execute(
                "UPDATE users SET password=? WHERE user_id=? AND role='staff'",
                (new_pwd, uid)
            )
            conn.commit()
            print("Staff password updated.")

        elif choice == "4":
            uid = int(input("Enter staff user_id: "))
            cursor.execute(
                "DELETE FROM users WHERE user_id=? AND role='staff'",
                (uid,)
            )
            conn.commit()
            print("Staff deleted.")

        elif choice == "5":
            conn.close()
            break

        conn.close()


# ------------------ STAFF ------------------

def manage_suppliers():
    while True:
        print("\n--- Manage Suppliers ---")
        print("1. Add Supplier")
        print("2. View Suppliers")
        print("3. Update Supplier")
        print("4. Delete Supplier")
        print("5. Back")

        choice = input("Choice: ")
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        if choice == "1":
            name = input("Name: ")
            email = input("Email: ")
            mobile = input("Mobile: ")
            address = input("Address: ")

            try:
                cursor.execute(
                    "INSERT INTO suppliers (name,email,mobile,address) VALUES (?,?,?,?)",
                    (name, email, mobile, address)
                )
                cursor.execute(
                    "INSERT INTO users (username,password,role) VALUES (?,?,?)",
                    (email, mobile, "supplier")
                )
                conn.commit()
                print("Supplier added.")
            except sqlite3.IntegrityError:
                print("Supplier already exists.")

        elif choice == "2":
            view_suppliers()

        elif choice == "3":
            sid = int(input("Supplier ID: "))
            mobile = input("New Mobile: ")
            cursor.execute(
                "UPDATE suppliers SET mobile=? WHERE supplier_id=?",
                (mobile, sid)
            )
            conn.commit()
            print("Supplier updated.")

        elif choice == "4":
            sid = int(input("Supplier ID: "))
            cursor.execute(
                "SELECT email FROM suppliers WHERE supplier_id=?",
                (sid,)
            )
            row = cursor.fetchone()

            if row:
                email = row[0]
                cursor.execute("DELETE FROM suppliers WHERE supplier_id=?", (sid,))
                cursor.execute(
                    "DELETE FROM users WHERE username=? AND role='supplier'",
                    (email,)
                )
                conn.commit()
                print("Supplier deleted.")
            else:
                print("Supplier not found.")

        elif choice == "5":
            conn.close()
            break

        conn.close()


def manage_products():
    while True:
        print("\n--- Manage Products ---")
        print("1. Add Product")
        print("2. View Products")
        print("3. Update Quantity")
        print("4. Delete Product")
        print("5. Back")

        choice = input("Choice: ")
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        if choice == "1":
            name = input("Name: ")
            category = input("Category: ")
            unit = int(input("Unit Price: "))
            total = int(input("Total Quantity: "))
            price = float(input("Total Price: "))
            supplier_id = input("Supplier ID (optional): ").strip() or None

            cursor.execute(
                """INSERT INTO products
                   (name,category,unit_price,total_quantity,price,supplier_id)
                   VALUES (?,?,?,?,?,?)""",
                (name, category, unit, total, price, supplier_id)
            )
            conn.commit()
            print("Product added.")

        elif choice == "2":
            view_products()

        elif choice == "3":
            pid = int(input("Product ID: "))
            qty = int(input("New Quantity: "))
            price=float(input("Total Price: "))
            cursor.execute(
                "UPDATE products SET total_quantity=?,price=? WHERE product_id=?",
                (qty, price, pid)
            )
            conn.commit()
            print("Product updated.")

        elif choice == "4":
            pid = int(input("Product ID: "))
            cursor.execute("DELETE FROM products WHERE product_id=?", (pid,))
            conn.commit()
            print("Product deleted.")

        elif choice == "5":
            conn.close()
            break

        conn.close()


def place_supplier_order():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    sid = int(input("Supplier ID: "))
    pid = int(input("Product ID: "))
    qty = int(input("Quantity: "))

    cursor.execute(
        """INSERT INTO supplier_orders
           (supplier_id,product_id,quantity,date,status)
           VALUES (?,?,?,?,?)""",
        (sid, pid, qty, str(datetime.date.today()), "Requested")
    )

    conn.commit()
    conn.close()
    print("Supplier order placed.")


def view_all_customer_orders():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM customer_orders")
    rows = cursor.fetchall()
    conn.close()

    show_table(rows, ["OrderID", "CustomerID", "ProductID", "Qty", "Date", "Status"])


# ------------------ CUSTOMER ------------------

def place_customer_order(customer_id):
    pid = int(input("Product ID: "))
    qty = int(input("Quantity: "))

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT total_quantity FROM products WHERE product_id=?",
        (pid,)
    )
    product = cursor.fetchone()

    if product:
        stock = product[0]

        if stock < qty:
            print("Not enough stock.")
        else:
            cursor.execute(
                """INSERT INTO customer_orders
                   (customer_id,product_id,quantity,date,status)
                   VALUES (?,?,?,?,?)""",
                (customer_id, pid, qty, str(datetime.date.today()), "Placed")
            )

            cursor.execute(
                "UPDATE products SET total_quantity=total_quantity-? WHERE product_id=?",
                (qty, pid)
            )

            conn.commit()
            print("Order placed successfully.")
    else:
        print("Product not found.")

    conn.close()


def view_customer_orders(customer_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM customer_orders WHERE customer_id=?",
        (customer_id,)
    )

    rows = cursor.fetchall()
    conn.close()

    show_table(rows, ["OrderID", "CustomerID", "ProductID", "Qty", "Date", "Status"])


def track_order_status(customer_id):
    order_id = int(input("Enter Order ID: "))

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT status FROM customer_orders WHERE order_id=? AND customer_id=?",
        (order_id, customer_id)
    )

    row = cursor.fetchone()
    conn.close()

    if row:
        print(f"Order {order_id} Status: {row[0]}")
    else:
        print("Order not found.")


# ------------------ SUPPLIER ------------------

def view_supplier_profile(supplier_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM suppliers WHERE supplier_id=?",
        (supplier_id,)
    )

    row = cursor.fetchone()
    conn.close()

    if row:
        show_table([row], ["SupplierID", "Name", "Email", "Mobile", "Address"])
    else:
        print("Profile not found.")


def view_supplier_orders(supplier_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM supplier_orders WHERE supplier_id=?",
        (supplier_id,)
    )

    rows = cursor.fetchall()
    conn.close()

    show_table(rows, ["OrderID", "SupplierID", "ProductID", "Qty", "Date", "Status"])


def update_supplier_order(supplier_id):
    order_id = int(input("Order ID: "))
    status = input("Enter new status: ")

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        """UPDATE supplier_orders
           SET status=?
           WHERE order_id=? AND supplier_id=?""",
        (status, order_id, supplier_id)
    )

    conn.commit()
    conn.close()
    print("Order updated.")


# ------------------ REPORTS ------------------

def inventory_report():
    print("\n--- Inventory Report ---")
    view_products()


def sales_report():
    view_all_customer_orders()


def supplier_report():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM supplier_orders")
    rows = cursor.fetchall()
    conn.close()

    show_table(rows, ["OrderID", "SupplierID", "ProductID", "Qty", "Date", "Status"])


def low_stock_alert():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM products WHERE total_quantity < 5")
    rows = cursor.fetchall()
    conn.close()

    show_table(
        rows,
        ["ProductID", "Name", "Category", "UnitQty", "TotalQty", "Price", "SupplierID"]
    )


def daily_order_report():
    today = str(datetime.date.today())

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM customer_orders WHERE date=?",
        (today,)
    )

    rows = cursor.fetchall()
    conn.close()

    show_table(rows, ["OrderID", "CustomerID", "ProductID", "Qty", "Date", "Status"])


def reports_menu():
    while True:
        print("\n--- Reports Menu ---")
        print("1. Inventory Report")
        print("2. Sales Report")
        print("3. Supplier Report")
        print("4. Low Stock Report")
        print("5. Daily Order Report")
        print("6. Back")

        choice = input("Choice: ")

        if choice == "1":
            inventory_report()
        elif choice == "2":
            sales_report()
        elif choice == "3":
            supplier_report()
        elif choice == "4":
            low_stock_alert()
        elif choice == "5":
            daily_order_report()
        elif choice == "6":
            break


# ------------------ MENUS ------------------

def admin_menu():
    while True:
        print("\n--- Admin Menu ---")
        print("1. View Products")
        print("2. Manage Staff")
        print("3. View Suppliers")
        print("4. View Customers")
        print("5. Reports")
        print("6. Logout")

        choice = input("Choice: ")

        if choice == "1":
            view_products()
        elif choice == "2":
            manage_staff()
        elif choice == "3":
            view_suppliers()
        elif choice == "4":
            view_customers()
        elif choice == "5":
            reports_menu()
        elif choice == "6":
            break


def staff_menu():
    while True:
        print("\n--- Staff Menu ---")
        print("1. Manage Suppliers")
        print("2. Manage Products")
        print("3. Place Supplier Order")
        print("4. View Customer Orders")
        print("5. Reports")
        print("6. Logout")

        choice = input("Choice: ")

        if choice == "1":
            manage_suppliers()
        elif choice == "2":
            manage_products()
        elif choice == "3":
            place_supplier_order()
        elif choice == "4":
            view_all_customer_orders()
        elif choice == "5":
            reports_menu()
        elif choice == "6":
            break


def customer_menu(customer_id):
    while True:
        print("\n--- Customer Menu ---")
        print("1. View Products")
        print("2. Place Order")
        print("3. View Order History")
        print("4. Track Order Status")
        print("5. Logout")

        choice = input("Choice: ")

        if choice == "1":
            view_products()
        elif choice == "2":
            place_customer_order(customer_id)
        elif choice == "3":
            view_customer_orders(customer_id)
        elif choice == "4":
            track_order_status(customer_id)
        elif choice == "5":
            break


def supplier_menu(supplier_id):
    while True:
        print("\n--- Supplier Menu ---")
        print("1. View Profile")
        print("2. View Orders")
        print("3. Update Order Status")
        print("4. Logout")

        choice = input("Choice: ")

        if choice == "1":
            view_supplier_profile(supplier_id)
        elif choice == "2":
            view_supplier_orders(supplier_id)
        elif choice == "3":
            update_supplier_order(supplier_id)
        elif choice == "4":
            break


# ------------------ MAIN ------------------

def main():
    init_db()

    while True:
        print("\n--- Main Menu ---")
        print("1. Login")
        print("2. Register (Customer)")
        print("3. Exit")

        choice = input("Choice: ")

        if choice == "1":
            role, uid = login()

            if role == "admin":
                admin_menu()
            elif role == "staff":
                staff_menu()
            elif role == "customer" and uid:
                customer_menu(uid)
            elif role == "supplier" and uid:
                supplier_menu(uid)

        elif choice == "2":
            register_customer()

        elif choice == "3":
            print("Exiting...")
            break


if __name__ == "__main__":
    main()