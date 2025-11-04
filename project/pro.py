import tkinter as tk
from tkinter import ttk, messagebox
import json, os, re

# ------------------ Files ------------------
USERS_FILE = "users.json"
STAFF_FILE = "staff.json"
STOCK_FILE = "stock.json"
SUPPLIER_FILE = "suppliers.json"
EXPENSE_FILE = "expenses.json"

# ------------------ Load/Save ------------------
def load_data(file):
    if os.path.exists(file):
        with open(file, "r") as f:
            return json.load(f)
    return {}

def save_data(file, data):
    with open(file, "w") as f:
        json.dump(data, f, indent=4)

users = load_data(USERS_FILE)
staff = load_data(STAFF_FILE)
stock = load_data(STOCK_FILE)
suppliers = load_data(SUPPLIER_FILE)
expenses = load_data(EXPENSE_FILE)

# ------------------ Password Check ------------------
def valid_password(p):
    return bool(re.match(r"^(?=.*[A-Z])(?=.*\d)(?=.*[!@#$%^&*]).{6,}$", p))

# ------------------ Registration ------------------
def registration_window():
    reg = tk.Tk()
    reg.title("Registration")
    reg.geometry("400x400")

    tk.Label(reg, text="Username:").pack()
    uname = tk.Entry(reg); uname.pack()

    tk.Label(reg, text="Domain:").pack()
    dom = ttk.Combobox(reg, values=["Admin", "Staff"], state="readonly")
    dom.pack()

    tk.Label(reg, text="Password:").pack()
    pwd = tk.Entry(reg, show="*"); pwd.pack()

    tk.Label(reg, text="Password must include:\n- One capital letter\n- One number\n- One special character").pack(pady=5)

    def register():
        u, d, p = uname.get(), dom.get(), pwd.get()
        if not u or not d or not p:
            messagebox.showerror("Error", "All fields required!")
            return
        if not valid_password(p):
            messagebox.showerror("Weak Password", "Password not strong!")
            return
        if u in users:
            messagebox.showerror("Error", "User already exists!")
            return
        users[u] = {"password": p, "domain": d}
        save_data(USERS_FILE, users)
        messagebox.showinfo("Success", "Registration successful!")
        reg.destroy()
        login_window()

    tk.Button(reg, text="Register", command=register).pack(pady=10)
    tk.Button(reg, text="Already Registered? Login", command=lambda:[reg.destroy(), login_window()]).pack()
    reg.mainloop()

# ------------------ Login ------------------
def login_window():
    log = tk.Tk()
    log.title("Login")
    log.geometry("400x300")

    tk.Label(log, text="Username:").pack()
    uname = tk.Entry(log); uname.pack()

    tk.Label(log, text="Password:").pack()
    pwd = tk.Entry(log, show="*"); pwd.pack()

    tk.Label(log, text="Domain:").pack()
    dom = ttk.Combobox(log, values=["Admin", "Staff"], state="readonly")
    dom.pack()

    def login():
        u, p, d = uname.get(), pwd.get(), dom.get()
        if u in users and users[u]["password"] == p and users[u]["domain"] == d:
            messagebox.showinfo("Success", "Login Successful!")
            log.destroy()
            if d == "Admin":
                admin_dashboard()
            else:
                staff_dashboard()
        else:
            messagebox.showerror("Error", "Wrong credentials!")

    tk.Button(log, text="Login", command=login).pack(pady=10)
    tk.Button(log, text="New User? Register", command=lambda:[log.destroy(), registration_window()]).pack()
    log.mainloop()

# ------------------ Admin Dashboard ------------------
def admin_dashboard():
    win = tk.Tk()
    win.title("Admin Dashboard")
    win.geometry("400x500")

    tk.Label(win, text="ADMIN DASHBOARD", font=("Arial", 16, "bold")).pack(pady=10)
    options = [
        ("User Management", user_management),
        ("Stock Management", stock_management),
        ("Supplier Management", supplier_management),
        ("Expense Management", expense_management),
        ("Low Stock Alert", low_stock_alert)
    ]

    for text, cmd in options:
        tk.Button(win, text=text, command=cmd, font=("Arial", 12), width=25, height=2).pack(pady=5)
    win.mainloop()

# ------------------ Staff Dashboard ------------------
def staff_dashboard():
    win = tk.Tk()
    win.title("Staff Dashboard")
    win.geometry("400x400")

    tk.Label(win, text="STAFF DASHBOARD", font=("Arial", 16, "bold")).pack(pady=10)
    options = [
        ("Stock Management", stock_management),
        ("Supplier Management", supplier_management),
        ("Expense Management", expense_management)
    ]
    for text, cmd in options:
        tk.Button(win, text=text, command=cmd, font=("Arial", 12), width=25, height=2).pack(pady=5)
    win.mainloop()

# ------------------ User Management ------------------
def user_management():
    win = tk.Toplevel()
    win.title("User Management")
    win.geometry("800x400")

    cols = ("Name", "Work", "Phone", "Salary", "Email")
    tree = ttk.Treeview(win, columns=cols, show="headings")
    for c in cols:
        tree.heading(c, text=c)
        tree.column(c, width=150)
    tree.pack(fill="both", expand=True)

    frame = tk.Frame(win)
    frame.pack()
    entries = {c: tk.Entry(frame) for c in cols}
    for i, c in enumerate(cols):
        tk.Label(frame, text=c).grid(row=0, column=i)
        entries[c].grid(row=1, column=i)

    def add_staff():
        data = [entries[c].get() for c in cols]
        if not all(data):
            messagebox.showerror("Error", "All fields required!")
            return
        staff[len(staff)+1] = dict(zip(cols, data))
        save_data(STAFF_FILE, staff)
        refresh()
        messagebox.showinfo("Saved", "Staff details saved!")

    def delete_selected():
        for s in tree.selection():
            tree.delete(s)
        messagebox.showinfo("Deleted", "Selected staff removed!")

    def refresh():
        for i in tree.get_children(): tree.delete(i)
        for s in staff.values():
            tree.insert("", "end", values=[s[c] for c in cols])
    refresh()

    tk.Button(frame, text="Add Staff", command=add_staff).grid(row=2, column=0, pady=5)
    tk.Button(frame, text="Delete Selected", command=delete_selected).grid(row=2, column=1, pady=5)
    tk.Button(frame, text="Close", command=win.destroy).grid(row=2, column=2, pady=5)

# ------------------ Stock Management (FIXED) ------------------
def stock_management():
    win = tk.Toplevel()
    win.title("Stock Management")
    win.geometry("800x400")

    cols = ("Item", "Price for Sale", "Quantity")
    tree = ttk.Treeview(win, columns=cols, show="headings")
    for c in cols:
        tree.heading(c, text=c)
        tree.column(c, width=180)
    tree.pack(fill="both", expand=True)

    frame = tk.Frame(win)
    frame.pack(pady=10)
    item, price, qty = tk.Entry(frame), tk.Entry(frame), tk.Entry(frame)
    for i, (lbl, ent) in enumerate([("Item", item), ("Price for Sale", price), ("Quantity (g/kg/pieces)", qty)]):
        tk.Label(frame, text=lbl).grid(row=0, column=i)
        ent.grid(row=1, column=i)

    def refresh():
        for i in tree.get_children():
            tree.delete(i)
        sorted_items = sorted(stock.keys(), key=lambda x: x.lower())
        for name in sorted_items:
            data = stock[name]
            tree.insert("", "end", values=(name, data["price"], data["quantity"]))

    def add_stock():
        name, p, q = item.get().strip(), price.get().strip(), qty.get().strip()
        if not name or not p or not q:
            messagebox.showerror("Error", "All fields required!")
            return
        try:
            p = float(p)
        except:
            messagebox.showerror("Error", "Price must be a number!")
            return

        stock[name] = {"price": p, "quantity": q}
        save_data(STOCK_FILE, stock)
        refresh()
        item.delete(0, tk.END)
        price.delete(0, tk.END)
        qty.delete(0, tk.END)
        messagebox.showinfo("Saved", f"Stock item '{name}' saved successfully!")

    def delete_selected():
        selected = tree.selection()
        if not selected:
            messagebox.showerror("Error", "Select an item to delete!")
            return
        for s in selected:
            item_name = tree.item(s)["values"][0]
            stock.pop(item_name, None)
            tree.delete(s)
        save_data(STOCK_FILE, stock)
        messagebox.showinfo("Deleted", "Selected stock item(s) deleted!")

    refresh()
    tk.Button(win, text="Add / Save Item", command=add_stock).pack()
    tk.Button(win, text="Delete Selected", command=delete_selected).pack()
    tk.Button(win, text="Close", command=win.destroy).pack(pady=5)

# ------------------ Supplier Management ------------------
def supplier_management():
    win = tk.Toplevel()
    win.title("Supplier Management")
    win.geometry("900x400")

    cols = ("Supplier Name", "Company", "Phone", "Email", "Address", "Items Supplied")
    tree = ttk.Treeview(win, columns=cols, show="headings")
    for c in cols: tree.heading(c, text=c)
    tree.pack(fill="both", expand=True)

    frame = tk.Frame(win)
    frame.pack(pady=10)
    entries = {c: tk.Entry(frame) for c in cols}
    for i, c in enumerate(cols):
        tk.Label(frame, text=c).grid(row=0, column=i)
        entries[c].grid(row=1, column=i)

    def add_supplier():
        data = {c: entries[c].get() for c in cols}
        if not all(data.values()):
            messagebox.showerror("Error", "All fields required!")
            return
        suppliers[len(suppliers)+1] = data
        save_data(SUPPLIER_FILE, suppliers)
        refresh()
        messagebox.showinfo("Saved", "Supplier added!")

    def refresh():
        for i in tree.get_children(): tree.delete(i)
        for s in suppliers.values():
            tree.insert("", "end", values=[s[c] for c in cols])

    refresh()
    tk.Button(win, text="Add Supplier", command=add_supplier).pack()
    tk.Button(win, text="Close", command=win.destroy).pack()

# ------------------ Expense Management ------------------
def expense_management():
    win = tk.Toplevel()
    win.title("Expense Management")
    win.geometry("800x400")

    cols = ("Expense Name", "Amount", "Import/Export", "Date")
    tree = ttk.Treeview(win, columns=cols, show="headings")
    for c in cols: tree.heading(c, text=c)
    tree.pack(fill="both", expand=True)

    frame = tk.Frame(win)
    frame.pack()
    entries = {
        "Expense Name": tk.Entry(frame),
        "Amount": tk.Entry(frame),
        "Import/Export": ttk.Combobox(frame, values=["Import", "Export"], state="readonly"),
        "Date": tk.Entry(frame)
    }

    for i, c in enumerate(cols):
        tk.Label(frame, text=c).grid(row=0, column=i)
        entries[c].grid(row=1, column=i)

    total_label = tk.Label(win, text="Total Expense: 0", font=("Arial", 12, "bold"))
    total_label.pack(pady=10)

    def calc_total():
        total = sum(float(v["Amount"]) for v in expenses.values())
        total_label.config(text=f"Total Expense: {total}")

    def add_expense():
        data = {c: entries[c].get() for c in cols}
        if not all(data.values()):
            messagebox.showerror("Error", "Fill all fields!")
            return
        try:
            float(data["Amount"])
        except:
            messagebox.showerror("Error", "Amount must be numeric!")
            return
        expenses[len(expenses)+1] = data
        save_data(EXPENSE_FILE, expenses)
        refresh()
        calc_total()
        messagebox.showinfo("Saved", "Expense added!")

    def refresh():
        for i in tree.get_children(): tree.delete(i)
        for e in expenses.values():
            tree.insert("", "end", values=[e[c] for c in cols])

    refresh()
    calc_total()
    tk.Button(win, text="Add Expense", command=add_expense).pack()
    tk.Button(win, text="Close", command=win.destroy).pack()

# ------------------ Low Stock Alert ------------------
def low_stock_alert():
    win = tk.Toplevel()
    win.title("Low Stock Alert")
    win.geometry("900x400")

    cols = ("Item Name", "Current Qty", "Reorder Level", "Supplier", "Restock Qty", "Priority", "Action")
    tree = ttk.Treeview(win, columns=cols, show="headings")
    for c in cols: tree.heading(c, text=c)
    tree.pack(fill="both", expand=True)

    for name, info in stock.items():
        tree.insert("", "end", values=(name, info["quantity"], "10", "Select", "", "Medium", "Send Request"))

    tk.Button(win, text="Close", command=win.destroy).pack(pady=10)

# ------------------ Start App ------------------
registration_window()
