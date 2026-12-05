import csv
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date, datetime

from database import create_connection
from modules.activity_logger import log_activity


BG = "#F4F6FA"
NAVY = "#172554"
BLUE = "#2563EB"
GREEN = "#059669"
RED = "#DC2626"
WHITE = "#FFFFFF"
TEXT = "#1E293B"


class PaymentsWindow:
    """Record and review payments linked to gym subscriptions."""

    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Payment Management")
        self.window.geometry("1180x740")
        self.window.minsize(980, 620)
        self.window.configure(bg=BG)

        self.subscription_map = {}
        self.create_payments_table()
        self.create_interface()
        self.load_subscriptions()
        self.load_payments()
        self.update_summary()

    def create_payments_table(self):
        """Create payment storage without changing existing project records."""
        conn = create_connection()
        try:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS payments (
                    payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sub_id INTEGER,
                    member_id INTEGER NOT NULL,
                    member_name TEXT NOT NULL,
                    plan_name TEXT NOT NULL,
                    total_fee REAL NOT NULL,
                    amount REAL NOT NULL CHECK(amount > 0),
                    payment_method TEXT NOT NULL,
                    payment_date TEXT NOT NULL,
                    reference TEXT,
                    notes TEXT,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (sub_id) REFERENCES subscriptions(sub_id)
                        ON DELETE SET NULL,
                    FOREIGN KEY (member_id) REFERENCES members(member_id)
                        ON DELETE RESTRICT
                )
            """)
            conn.commit()
        finally:
            conn.close()

    def create_interface(self):
        tk.Label(
            self.window, text="Payment Management",
            font=("Arial", 22, "bold"), bg=BG, fg=NAVY
        ).pack(anchor="w", padx=25, pady=(18, 4))

        tk.Label(
            self.window,
            text="Record membership payments and track outstanding balances.",
            font=("Arial", 10), bg=BG, fg="#64748B"
        ).pack(anchor="w", padx=25, pady=(0, 12))

        summary = tk.Frame(self.window, bg=BG)
        summary.pack(fill="x", padx=20, pady=(0, 10))
        self.summary_vars = {
            "collected": tk.StringVar(value="Rs. 0.00"),
            "due": tk.StringVar(value="Rs. 0.00"),
            "payments": tk.StringVar(value="0")
        }
        summary_items = [
            ("Total Collected", self.summary_vars["collected"], BLUE),
            ("Outstanding Balance", self.summary_vars["due"], RED),
            ("Payment Records", self.summary_vars["payments"], GREEN)
        ]
        for index, (label, variable, color) in enumerate(summary_items):
            card = tk.Frame(summary, bg=WHITE, highlightbackground="#DCE3ED",
                            highlightthickness=1, padx=14, pady=9)
            card.grid(row=0, column=index, padx=5, sticky="nsew")
            summary.columnconfigure(index, weight=1)
            tk.Label(card, text=label, bg=WHITE, fg="#64748B",
                     font=("Arial", 9)).pack(anchor="w")
            tk.Label(card, textvariable=variable, bg=WHITE, fg=color,
                     font=("Arial", 16, "bold")).pack(anchor="w", pady=(3, 0))

        form = tk.LabelFrame(
            self.window, text="Record New Payment",
            font=("Arial", 11, "bold"), bg=WHITE, padx=12, pady=10
        )
        form.pack(fill="x", padx=25, pady=7)

        self.subscription_var = tk.StringVar()
        self.member_var = tk.StringVar()
        self.plan_var = tk.StringVar()
        self.fee_var = tk.StringVar()
        self.paid_var = tk.StringVar(value="0.00")
        self.balance_var = tk.StringVar(value="0.00")
        self.amount_var = tk.StringVar()
        self.method_var = tk.StringVar(value="Cash")
        self.date_var = tk.StringVar(value=date.today().isoformat())
        self.reference_var = tk.StringVar()

        tk.Label(form, text="Subscription", bg=WHITE).grid(
            row=0, column=0, sticky="w", padx=7, pady=6)
        self.subscription_combo = ttk.Combobox(
            form, textvariable=self.subscription_var, state="readonly", width=42)
        self.subscription_combo.grid(row=0, column=1, sticky="w", padx=7, pady=6)
        self.subscription_combo.bind("<<ComboboxSelected>>", self.on_subscription_selected)

        tk.Label(form, text="Member", bg=WHITE).grid(
            row=0, column=2, sticky="w", padx=7, pady=6)
        tk.Entry(form, textvariable=self.member_var, state="readonly", width=25).grid(
            row=0, column=3, sticky="w", padx=7, pady=6)

        tk.Label(form, text="Plan", bg=WHITE).grid(
            row=1, column=0, sticky="w", padx=7, pady=6)
        tk.Entry(form, textvariable=self.plan_var, state="readonly", width=45).grid(
            row=1, column=1, sticky="w", padx=7, pady=6)

        tk.Label(form, text="Plan Fee (Rs.)", bg=WHITE).grid(
            row=1, column=2, sticky="w", padx=7, pady=6)
        tk.Entry(form, textvariable=self.fee_var, state="readonly", width=25).grid(
            row=1, column=3, sticky="w", padx=7, pady=6)

        tk.Label(form, text="Already Paid (Rs.)", bg=WHITE).grid(
            row=2, column=0, sticky="w", padx=7, pady=6)
        tk.Entry(form, textvariable=self.paid_var, state="readonly", width=45).grid(
            row=2, column=1, sticky="w", padx=7, pady=6)

        tk.Label(form, text="Balance (Rs.)", bg=WHITE).grid(
            row=2, column=2, sticky="w", padx=7, pady=6)
        tk.Entry(form, textvariable=self.balance_var, state="readonly", width=25).grid(
            row=2, column=3, sticky="w", padx=7, pady=6)

        tk.Label(form, text="Payment Amount (Rs.)", bg=WHITE).grid(
            row=3, column=0, sticky="w", padx=7, pady=6)
        tk.Entry(form, textvariable=self.amount_var, width=45).grid(
            row=3, column=1, sticky="w", padx=7, pady=6)

        tk.Label(form, text="Payment Method", bg=WHITE).grid(
            row=3, column=2, sticky="w", padx=7, pady=6)
        ttk.Combobox(
            form, textvariable=self.method_var,
            values=("Cash", "UPI", "Card", "Bank Transfer"),
            state="readonly", width=22
        ).grid(row=3, column=3, sticky="w", padx=7, pady=6)

        tk.Label(form, text="Payment Date (YYYY-MM-DD)", bg=WHITE).grid(
            row=4, column=0, sticky="w", padx=7, pady=6)
        tk.Entry(form, textvariable=self.date_var, width=45).grid(
            row=4, column=1, sticky="w", padx=7, pady=6)

        tk.Label(form, text="Reference / Transaction ID", bg=WHITE).grid(
            row=4, column=2, sticky="w", padx=7, pady=6)
        tk.Entry(form, textvariable=self.reference_var, width=25).grid(
            row=4, column=3, sticky="w", padx=7, pady=6)

        tk.Button(
            form, text="Record Payment", command=self.record_payment,
            bg=GREEN, fg=WHITE, relief="flat", padx=18, pady=8,
            cursor="hand2"
        ).grid(row=5, column=1, sticky="w", padx=7, pady=(9, 3))

        history = tk.LabelFrame(
            self.window, text="Payment History",
            font=("Arial", 11, "bold"), bg=WHITE, padx=8, pady=8
        )
        history.pack(fill="both", expand=True, padx=25, pady=8)

        toolbar = tk.Frame(history, bg=WHITE)
        toolbar.pack(fill="x", pady=(0, 7))
        self.search_var = tk.StringVar()
        tk.Label(toolbar, text="Search:", bg=WHITE).pack(side="left", padx=(3, 6))
        search_entry = tk.Entry(toolbar, textvariable=self.search_var, width=30)
        search_entry.pack(side="left", ipady=4)
        search_entry.bind("<KeyRelease>", lambda event: self.load_payments())

        tk.Button(
            toolbar, text="Refresh", command=self.refresh,
            bg=BLUE, fg=WHITE, relief="flat", padx=12
        ).pack(side="left", padx=7)

        tk.Button(
            toolbar, text="Export CSV", command=self.export_csv,
            bg="#7C3AED", fg=WHITE, relief="flat", padx=12
        ).pack(side="right", padx=3)

        columns = ("ID", "Member", "Plan", "Amount", "Method", "Date", "Reference")
        self.table = ttk.Treeview(history, columns=columns, show="headings")
        widths = {
            "ID": 55, "Member": 180, "Plan": 130, "Amount": 110,
            "Method": 120, "Date": 120, "Reference": 180
        }
        for column in columns:
            self.table.heading(column, text=column)
            self.table.column(column, width=widths[column], anchor="center")

        ybar = ttk.Scrollbar(history, orient="vertical", command=self.table.yview)
        xbar = ttk.Scrollbar(history, orient="horizontal", command=self.table.xview)
        self.table.configure(yscrollcommand=ybar.set, xscrollcommand=xbar.set)
        self.table.pack(side="top", fill="both", expand=True)
        ybar.pack(side="right", fill="y")
        xbar.pack(side="bottom", fill="x")

        bottom = tk.Frame(self.window, bg=BG)
        bottom.pack(fill="x", padx=25, pady=(0, 12))
        tk.Button(
            bottom, text="Save Selected Receipt", command=self.save_selected_receipt,
            bg="#0F766E", fg=WHITE, relief="flat", padx=14, pady=7
        ).pack(side="left")
        tk.Button(
            bottom, text="Close", command=self.window.destroy,
            bg="#64748B", fg=WHITE, relief="flat", padx=14, pady=7
        ).pack(side="right")

    def load_subscriptions(self):
        conn = create_connection()
        try:
            rows = conn.execute("""
                SELECT s.sub_id, s.member_id, m.name, p.plan_name, p.fee,
                       s.start_date, s.end_date
                FROM subscriptions s
                JOIN members m ON m.member_id = s.member_id
                JOIN plans p ON p.plan_id = s.plan_id
                WHERE COALESCE(s.active_status, '') != 'Renewed'
                ORDER BY s.sub_id DESC
            """).fetchall()
        finally:
            conn.close()

        self.subscription_map = {}
        labels = []
        for row in rows:
            sub_id, member_id, member_name, plan_name, fee, start, end = row
            label = f"{sub_id} - {member_name} - {plan_name} ({start} to {end})"
            self.subscription_map[label] = {
                "sub_id": sub_id,
                "member_id": member_id,
                "member_name": member_name,
                "plan_name": plan_name,
                "fee": float(fee or 0)
            }
            labels.append(label)

        self.subscription_combo["values"] = labels
        if labels and not self.subscription_var.get():
            self.subscription_combo.current(0)
            self.on_subscription_selected()

    def on_subscription_selected(self, event=None):
        item = self.subscription_map.get(self.subscription_var.get())
        if not item:
            self.member_var.set("")
            self.plan_var.set("")
            self.fee_var.set("")
            self.paid_var.set("0.00")
            self.balance_var.set("0.00")
            return

        self.member_var.set(item["member_name"])
        self.plan_var.set(item["plan_name"])
        self.fee_var.set(f'{item["fee"]:.2f}')
        paid = self.get_paid_total(item["sub_id"])
        balance = max(item["fee"] - paid, 0)
        self.paid_var.set(f"{paid:.2f}")
        self.balance_var.set(f"{balance:.2f}")

    def get_paid_total(self, sub_id):
        conn = create_connection()
        try:
            row = conn.execute(
                "SELECT COALESCE(SUM(amount), 0) FROM payments WHERE sub_id = ?",
                (sub_id,)
            ).fetchone()
            return float(row[0] or 0)
        finally:
            conn.close()

    def record_payment(self):
        item = self.subscription_map.get(self.subscription_var.get())
        if not item:
            messagebox.showwarning(
                "Select Subscription", "Please select a subscription first.",
                parent=self.window)
            return

        try:
            amount = float(self.amount_var.get().strip())
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror(
                "Invalid Amount", "Enter a valid payment amount greater than zero.",
                parent=self.window)
            return

        try:
            payment_date = date.fromisoformat(self.date_var.get().strip())
        except ValueError:
            messagebox.showerror(
                "Invalid Date", "Use YYYY-MM-DD date format.",
                parent=self.window)
            return

        already_paid = self.get_paid_total(item["sub_id"])
        balance = max(item["fee"] - already_paid, 0)
        if balance <= 0:
            messagebox.showinfo(
                "Already Paid", "This subscription has no outstanding balance.",
                parent=self.window)
            return
        if amount > balance + 0.000001:
            messagebox.showwarning(
                "Amount Exceeds Balance",
                f"Outstanding balance is Rs. {balance:.2f}. "
                "The payment cannot exceed this amount.",
                parent=self.window)
            return

        reference = self.reference_var.get().strip()
        method = self.method_var.get()
        conn = create_connection()
        try:
            cursor = conn.execute("""
                INSERT INTO payments
                    (sub_id, member_id, member_name, plan_name, total_fee,
                     amount, payment_method, payment_date, reference)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                item["sub_id"], item["member_id"], item["member_name"],
                item["plan_name"], item["fee"], amount, method,
                payment_date.isoformat(), reference
            ))
            payment_id = cursor.lastrowid
            conn.commit()

            log_activity(
                "PAYMENT", "Payments",
                f"Received Rs. {amount:.2f} from {item['member_name']} "
                f"for subscription ID {item['sub_id']} using {method}"
            )
            messagebox.showinfo(
                "Payment Recorded",
                f"Payment recorded successfully.\n\n"
                f"Member: {item['member_name']}\n"
                f"Amount: Rs. {amount:.2f}\n"
                f"Remaining balance: Rs. {balance - amount:.2f}",
                parent=self.window
            )
            self.amount_var.set("")
            self.reference_var.set("")
            self.on_subscription_selected()
            self.load_payments()
            self.update_summary()
            self.ask_receipt(payment_id)
        except Exception as error:
            conn.rollback()
            messagebox.showerror("Payment Error", str(error), parent=self.window)
        finally:
            conn.close()

    def load_payments(self):
        if not hasattr(self, "table"):
            return
        for item in self.table.get_children():
            self.table.delete(item)

        search = f"%{self.search_var.get().strip()}%"
        conn = create_connection()
        try:
            rows = conn.execute("""
                SELECT payment_id, member_name, plan_name, amount,
                       payment_method, payment_date, COALESCE(reference, '')
                FROM payments
                WHERE CAST(payment_id AS TEXT) LIKE ?
                   OR member_name LIKE ?
                   OR plan_name LIKE ?
                   OR payment_method LIKE ?
                   OR payment_date LIKE ?
                   OR COALESCE(reference, '') LIKE ?
                ORDER BY payment_id DESC
            """, (search,) * 6).fetchall()
        except Exception as error:
            messagebox.showerror("Payment History Error", str(error), parent=self.window)
            rows = []
        finally:
            conn.close()

        for row in rows:
            display = list(row)
            display[3] = f"Rs. {float(display[3]):,.2f}"
            self.table.insert("", "end", values=display)

    def update_summary(self):
        conn = create_connection()
        try:
            collected = conn.execute(
                "SELECT COALESCE(SUM(amount), 0) FROM payments"
            ).fetchone()[0]
            count = conn.execute("SELECT COUNT(*) FROM payments").fetchone()[0]
            due = conn.execute("""
                SELECT COALESCE(SUM(
                    CASE WHEN totals.total_fee > totals.paid
                         THEN totals.total_fee - totals.paid ELSE 0 END
                ), 0)
                FROM (
                    SELECT s.sub_id, p.fee AS total_fee,
                           COALESCE(SUM(pay.amount), 0) AS paid
                    FROM subscriptions s
                    JOIN plans p ON p.plan_id = s.plan_id
                    LEFT JOIN payments pay ON pay.sub_id = s.sub_id
                    WHERE COALESCE(s.active_status, '') != 'Renewed'
                    GROUP BY s.sub_id, p.fee
                ) AS totals
            """).fetchone()[0]
        finally:
            conn.close()

        self.summary_vars["collected"].set(f"Rs. {float(collected or 0):,.2f}")
        self.summary_vars["due"].set(f"Rs. {float(due or 0):,.2f}")
        self.summary_vars["payments"].set(str(count))

    def refresh(self):
        self.load_subscriptions()
        self.load_payments()
        self.update_summary()
        self.on_subscription_selected()

    def ask_receipt(self, payment_id):
        if messagebox.askyesno(
            "Payment Receipt", "Would you like to save a receipt for this payment?",
            parent=self.window
        ):
            self.save_receipt(payment_id)

    def save_selected_receipt(self):
        selected = self.table.selection()
        if not selected:
            messagebox.showwarning(
                "Select Payment", "Select a payment record first.",
                parent=self.window)
            return
        payment_id = int(self.table.item(selected[0], "values")[0])
        self.save_receipt(payment_id)

    def save_receipt(self, payment_id):
        conn = create_connection()
        try:
            row = conn.execute("""
                SELECT payment_id, member_name, member_id, plan_name,
                       total_fee, amount, payment_method, payment_date,
                       COALESCE(reference, ''), COALESCE(created_at, '')
                FROM payments WHERE payment_id = ?
            """, (payment_id,)).fetchone()
        finally:
            conn.close()

        if not row:
            messagebox.showerror("Not Found", "Payment record was not found.",
                                 parent=self.window)
            return

        (pid, member, member_id, plan, total_fee, amount, method,
         paid_date, reference, created_at) = row
        path = filedialog.asksaveasfilename(
            parent=self.window,
            title="Save Payment Receipt",
            defaultextension=".txt",
            initialfile=f"Gym_Payment_Receipt_{pid}.txt",
            filetypes=[("Text Files", "*.txt")]
        )
        if not path:
            return

        content = f"""GYM MEMBERSHIP PAYMENT RECEIPT
========================================
Receipt Number : {pid}
Payment Date   : {paid_date}
Recorded At    : {created_at}

Member Name    : {member}
Member ID      : {member_id}
Membership Plan: {plan}

Plan Fee       : Rs. {float(total_fee):.2f}
Amount Paid    : Rs. {float(amount):.2f}
Payment Method : {method}
Reference      : {reference or 'N/A'}
========================================
Thank you for choosing our gym!
"""
        try:
            with open(path, "w", encoding="utf-8") as file:
                file.write(content)
            messagebox.showinfo("Receipt Saved", "Payment receipt saved successfully.",
                                parent=self.window)
        except OSError as error:
            messagebox.showerror("Receipt Error", str(error), parent=self.window)

    def export_csv(self):
        rows = [self.table.item(item, "values") for item in self.table.get_children()]
        if not rows:
            messagebox.showwarning("No Data", "There are no payment records to export.",
                                   parent=self.window)
            return

        path = filedialog.asksaveasfilename(
            parent=self.window, title="Export Payment History",
            defaultextension=".csv", initialfile="Gym_Payment_History.csv",
            filetypes=[("CSV Files", "*.csv")]
        )
        if not path:
            return

        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as file:
                writer = csv.writer(file)
                writer.writerow(("Payment ID", "Member", "Plan", "Amount",
                                 "Payment Method", "Payment Date", "Reference"))
                writer.writerows(rows)
            messagebox.showinfo("Export Successful",
                                "Payment history exported successfully.",
                                parent=self.window)
        except OSError as error:
            messagebox.showerror("Export Error", str(error), parent=self.window)
