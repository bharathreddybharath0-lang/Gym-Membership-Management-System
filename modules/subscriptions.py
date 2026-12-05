import csv
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date, datetime, timedelta
from dateutil.relativedelta import relativedelta

from database import create_connection
from modules.activity_logger import log_activity


BG_COLOR = "#F4F6FA"
NAVY = "#172554"
BLUE = "#2563EB"
GREEN = "#059669"
RED = "#DC2626"
WHITE = "#FFFFFF"
TEXT = "#1E293B"


class SubscriptionsWindow:
    """Assign, renew, view and delete gym membership subscriptions."""

    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Subscription Management")
        self.window.geometry("1120x720")
        self.window.minsize(950, 600)
        self.window.configure(bg=BG_COLOR)

        self.member_map = {}
        self.plan_map = {}

        self.create_renewal_history_table()
        self.create_interface()
        self.load_members()
        self.load_plans()
        self.load_subscriptions()

    def create_renewal_history_table(self):
        """Create a separate history table; existing subscription rows are preserved."""
        conn = create_connection()
        try:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS renewal_history (
                    renewal_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    old_sub_id INTEGER NOT NULL,
                    new_sub_id INTEGER NOT NULL,
                    member_id INTEGER NOT NULL,
                    old_plan_name TEXT NOT NULL,
                    new_plan_name TEXT NOT NULL,
                    old_start_date TEXT NOT NULL,
                    old_end_date TEXT NOT NULL,
                    new_start_date TEXT NOT NULL,
                    new_end_date TEXT NOT NULL,
                    fee REAL NOT NULL,
                    renewed_at TEXT NOT NULL
                )
            """)
            conn.commit()
        finally:
            conn.close()

    def create_interface(self):
        tk.Label(
            self.window, text="Subscription Management",
            font=("Arial", 22, "bold"), bg=BG_COLOR, fg=NAVY
        ).pack(anchor="w", padx=25, pady=(18, 8))

        form = tk.LabelFrame(
            self.window, text="Assign New Membership",
            font=("Arial", 11, "bold"), bg=WHITE, padx=15, pady=12
        )
        form.pack(fill="x", padx=25, pady=8)

        self.member_var = tk.StringVar()
        self.plan_var = tk.StringVar()
        self.start_var = tk.StringVar(value=date.today().isoformat())
        self.fee_var = tk.StringVar()
        self.duration_var = tk.StringVar()

        tk.Label(form, text="Select Member", bg=WHITE).grid(
            row=0, column=0, padx=8, pady=8, sticky="w")
        self.member_combo = ttk.Combobox(
            form, textvariable=self.member_var, state="readonly", width=25)
        self.member_combo.grid(row=0, column=1, padx=8, pady=8)

        tk.Label(form, text="Membership Plan", bg=WHITE).grid(
            row=0, column=2, padx=8, pady=8, sticky="w")
        self.plan_combo = ttk.Combobox(
            form, textvariable=self.plan_var, state="readonly", width=22)
        self.plan_combo.grid(row=0, column=3, padx=8, pady=8)
        self.plan_combo.bind("<<ComboboxSelected>>", self.update_plan_details)

        tk.Label(form, text="Start Date (YYYY-MM-DD)", bg=WHITE).grid(
            row=1, column=0, padx=8, pady=8, sticky="w")
        tk.Entry(form, textvariable=self.start_var, width=28).grid(
            row=1, column=1, padx=8, pady=8)

        tk.Label(form, text="Plan Fee (Rs.)", bg=WHITE).grid(
            row=1, column=2, padx=8, pady=8, sticky="w")
        tk.Entry(form, textvariable=self.fee_var, width=25, state="readonly").grid(
            row=1, column=3, padx=8, pady=8)

        tk.Label(form, text="Duration", bg=WHITE).grid(
            row=2, column=0, padx=8, pady=8, sticky="w")
        tk.Entry(form, textvariable=self.duration_var, width=28, state="readonly").grid(
            row=2, column=1, padx=8, pady=8)

        tk.Button(
            form, text="Assign Subscription", command=self.add_subscription,
            bg=GREEN, fg=WHITE, relief="flat", padx=14, pady=7
        ).grid(row=2, column=2, padx=8, pady=8)

        # Subscription records
        records_frame = tk.LabelFrame(
            self.window, text="Subscription Records",
            font=("Arial", 11, "bold"), bg=WHITE, padx=10, pady=10
        )
        records_frame.pack(fill="both", expand=True, padx=25, pady=8)

        columns = ("ID", "Member", "Plan", "Start Date", "End Date", "Status")
        self.table = ttk.Treeview(records_frame, columns=columns, show="headings")
        widths = {"ID": 60, "Member": 180, "Plan": 130,
                  "Start Date": 130, "End Date": 130, "Status": 110}
        for column in columns:
            self.table.heading(column, text=column)
            self.table.column(column, width=widths[column], anchor="center")

        y_scroll = ttk.Scrollbar(records_frame, orient="vertical", command=self.table.yview)
        x_scroll = ttk.Scrollbar(records_frame, orient="horizontal", command=self.table.xview)
        self.table.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)
        self.table.pack(side="top", fill="both", expand=True)
        y_scroll.pack(side="right", fill="y")
        x_scroll.pack(side="bottom", fill="x")

        actions = tk.Frame(self.window, bg=BG_COLOR)
        actions.pack(fill="x", padx=25, pady=(2, 12))

        tk.Button(
            actions, text="Renew Selected Membership",
            command=self.renew_selected, bg=BLUE, fg=WHITE,
            relief="flat", padx=14, pady=8
        ).pack(side="left", padx=(0, 7))

        tk.Button(
            actions, text="Renewal History",
            command=self.show_renewal_history, bg="#7C3AED", fg=WHITE,
            relief="flat", padx=14, pady=8
        ).pack(side="left", padx=7)

        tk.Button(
            actions, text="Delete Selected",
            command=self.delete_subscription, bg=RED, fg=WHITE,
            relief="flat", padx=14, pady=8
        ).pack(side="left", padx=7)

        tk.Button(
            actions, text="Refresh",
            command=self.load_subscriptions, bg="#64748B", fg=WHITE,
            relief="flat", padx=14, pady=8
        ).pack(side="right")

    def load_members(self):
        conn = create_connection()
        try:
            rows = conn.execute(
                "SELECT member_id, name FROM members ORDER BY name"
            ).fetchall()
        finally:
            conn.close()

        self.member_map = {f"{member_id} - {name}": member_id
                           for member_id, name in rows}
        self.member_combo["values"] = list(self.member_map.keys())
        if rows and not self.member_var.get():
            self.member_combo.current(0)

    def load_plans(self):
        conn = create_connection()
        try:
            rows = conn.execute("""
                SELECT plan_id, plan_name, duration_months, fee
                FROM plans ORDER BY duration_months
            """).fetchall()
        finally:
            conn.close()

        # Keep the existing plan catalog; provide the project's standard plans
        # only if the plans table is empty.
        if not rows:
            defaults = [("Monthly", 1, 1000),
                        ("Quarterly", 3, 2700),
                        ("Yearly", 12, 9600)]
            conn = create_connection()
            try:
                for name, months, fee in defaults:
                    conn.execute("""
                        INSERT INTO plans (plan_name, duration_months, fee)
                        VALUES (?, ?, ?)
                    """, (name, months, fee))
                conn.commit()
                rows = conn.execute("""
                    SELECT plan_id, plan_name, duration_months, fee
                    FROM plans ORDER BY duration_months
                """).fetchall()
            finally:
                conn.close()

        self.plan_map = {
            name: {"plan_id": plan_id, "months": months, "fee": fee}
            for plan_id, name, months, fee in rows
        }
        self.plan_combo["values"] = list(self.plan_map.keys())
        if rows and not self.plan_var.get():
            self.plan_combo.current(0)
            self.update_plan_details()

    def update_plan_details(self, event=None):
        plan = self.plan_map.get(self.plan_var.get())
        if plan:
            self.duration_var.set(f'{plan["months"]} Month(s)')
            self.fee_var.set(f'{plan["fee"]:g}')

    @staticmethod
    def calculate_end_date(start_date, months):
        return (start_date + relativedelta(months=int(months))).isoformat()

    def add_subscription(self):
        member_key = self.member_var.get()
        plan_name = self.plan_var.get()

        if member_key not in self.member_map or plan_name not in self.plan_map:
            messagebox.showwarning(
                "Missing Information", "Please select a member and membership plan.",
                parent=self.window)
            return

        try:
            start = date.fromisoformat(self.start_var.get().strip())
        except ValueError:
            messagebox.showerror(
                "Invalid Date", "Use YYYY-MM-DD date format.", parent=self.window)
            return

        plan = self.plan_map[plan_name]
        end_date = self.calculate_end_date(start, plan["months"])
        member_id = self.member_map[member_key]
        status = "Active" if end_date >= date.today().isoformat() else "Expired"

        conn = create_connection()
        try:
            conn.execute("""
                INSERT INTO subscriptions
                    (member_id, plan_id, start_date, end_date, active_status)
                VALUES (?, ?, ?, ?, ?)
            """, (member_id, plan["plan_id"], start.isoformat(), end_date, status))
            conn.commit()
            log_activity(
                "CREATE", "Subscriptions",
                f"Assigned {plan_name} subscription to member ID {member_id}; fee Rs. {plan['fee']:g}"
            )
            messagebox.showinfo(
                "Subscription Created",
                f"Membership assigned successfully.\n\nPlan: {plan_name}\n"
                f"Fee: Rs. {plan['fee']:g}\nEnd Date: {end_date}",
                parent=self.window)
            self.load_subscriptions()
        except Exception as error:
            conn.rollback()
            messagebox.showerror("Database Error", str(error), parent=self.window)
        finally:
            conn.close()

    def load_subscriptions(self):
        for item in self.table.get_children():
            self.table.delete(item)

        conn = create_connection()
        try:
            rows = conn.execute("""
                SELECT s.sub_id, m.name, p.plan_name,
                       s.start_date, s.end_date,
                       CASE
                           WHEN s.active_status = 'Renewed' THEN 'Renewed'
                           WHEN date(s.end_date) < date('now', 'localtime') THEN 'Expired'
                           ELSE 'Active'
                       END AS display_status
                FROM subscriptions s
                JOIN members m ON m.member_id = s.member_id
                JOIN plans p ON p.plan_id = s.plan_id
                ORDER BY s.sub_id DESC
            """).fetchall()
        finally:
            conn.close()

        for row in rows:
            self.table.insert("", "end", values=row)

    def renew_selected(self):
        selected = self.table.selection()
        if not selected:
            messagebox.showwarning(
                "Selection Required", "Select a subscription to renew.",
                parent=self.window)
            return

        values = self.table.item(selected[0], "values")
        old_sub_id = int(values[0])

        conn = create_connection()
        try:
            old = conn.execute("""
                SELECT s.sub_id, s.member_id, m.name, p.plan_id, p.plan_name,
                       s.start_date, s.end_date, s.active_status
                FROM subscriptions s
                JOIN members m ON m.member_id = s.member_id
                JOIN plans p ON p.plan_id = s.plan_id
                WHERE s.sub_id = ?
            """, (old_sub_id,)).fetchone()
        finally:
            conn.close()

        if not old:
            messagebox.showerror(
                "Not Found", "The selected subscription could not be found.",
                parent=self.window)
            return

        self.open_renewal_dialog(old)

    def open_renewal_dialog(self, old):
        (old_sub_id, member_id, member_name, old_plan_id, old_plan_name,
         old_start, old_end, old_status) = old

        dialog = tk.Toplevel(self.window)
        dialog.title("Renew Membership")
        dialog.geometry("490x430")
        dialog.resizable(False, False)
        dialog.configure(bg=BG_COLOR)
        dialog.transient(self.window)
        dialog.grab_set()

        tk.Label(
            dialog, text="Renew Membership",
            font=("Arial", 19, "bold"), bg=BG_COLOR, fg=NAVY
        ).pack(anchor="w", padx=22, pady=(18, 5))

        tk.Label(
            dialog, text=f"Member: {member_name} (ID: {member_id})",
            bg=BG_COLOR, fg=TEXT, font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=22, pady=4)

        tk.Label(
            dialog, text=f"Current plan: {old_plan_name}",
            bg=BG_COLOR, fg=TEXT
        ).pack(anchor="w", padx=22, pady=3)

        tk.Label(
            dialog, text=f"Current end date: {old_end}",
            bg=BG_COLOR, fg=TEXT
        ).pack(anchor="w", padx=22, pady=3)

        today = date.today()
        try:
            old_end_date = date.fromisoformat(old_end)
        except ValueError:
            messagebox.showerror(
                "Invalid Stored Date",
                f"The subscription has an invalid end date: {old_end}",
                parent=dialog)
            dialog.destroy()
            return

        # An unexpired membership continues from the day after its current end.
        # An expired membership starts from today.
        new_start = max(today, old_end_date + timedelta(days=1))
        start_var = tk.StringVar(value=new_start.isoformat())
        plan_var = tk.StringVar()
        fee_var = tk.StringVar()
        duration_var = tk.StringVar()
        end_var = tk.StringVar()

        panel = tk.Frame(dialog, bg=WHITE, padx=15, pady=12)
        panel.pack(fill="x", padx=22, pady=15)

        tk.Label(panel, text="New Plan", bg=WHITE).grid(
            row=0, column=0, sticky="w", padx=5, pady=8)
        plan_combo = ttk.Combobox(
            panel, textvariable=plan_var, values=list(self.plan_map.keys()),
            state="readonly", width=24)
        plan_combo.grid(row=0, column=1, padx=5, pady=8)

        tk.Label(panel, text="New Start Date", bg=WHITE).grid(
            row=1, column=0, sticky="w", padx=5, pady=8)
        tk.Entry(panel, textvariable=start_var, state="readonly", width=27).grid(
            row=1, column=1, padx=5, pady=8)

        tk.Label(panel, text="Duration", bg=WHITE).grid(
            row=2, column=0, sticky="w", padx=5, pady=8)
        tk.Entry(panel, textvariable=duration_var, state="readonly", width=27).grid(
            row=2, column=1, padx=5, pady=8)

        tk.Label(panel, text="Fee (Rs.)", bg=WHITE).grid(
            row=3, column=0, sticky="w", padx=5, pady=8)
        tk.Entry(panel, textvariable=fee_var, state="readonly", width=27).grid(
            row=3, column=1, padx=5, pady=8)

        tk.Label(panel, text="New End Date", bg=WHITE).grid(
            row=4, column=0, sticky="w", padx=5, pady=8)
        tk.Entry(panel, textvariable=end_var, state="readonly", width=27).grid(
            row=4, column=1, padx=5, pady=8)

        def update_preview(event=None):
            plan = self.plan_map.get(plan_var.get())
            if not plan:
                return
            start = date.fromisoformat(start_var.get())
            duration_var.set(f'{plan["months"]} Month(s)')
            fee_var.set(f'{plan["fee"]:g}')
            end_var.set(self.calculate_end_date(start, plan["months"]))

        plan_combo.bind("<<ComboboxSelected>>", update_preview)
        if self.plan_map:
            plan_combo.current(0)
            update_preview()

        def save_renewal():
            plan_name = plan_var.get()
            if plan_name not in self.plan_map:
                messagebox.showwarning(
                    "Select Plan", "Select a membership plan.", parent=dialog)
                return

            plan = self.plan_map[plan_name]
            new_start_date = date.fromisoformat(start_var.get())
            new_end_date = self.calculate_end_date(
                new_start_date, plan["months"])
            renewed_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            conn = create_connection()
            try:
                # Keep the old subscription row, marking it as renewed.
                conn.execute("""
                    UPDATE subscriptions
                    SET active_status = 'Renewed'
                    WHERE sub_id = ?
                """, (old_sub_id,))

                cursor = conn.execute("""
                    INSERT INTO subscriptions
                        (member_id, plan_id, start_date, end_date, active_status)
                    VALUES (?, ?, ?, ?, 'Active')
                """, (
                    member_id, plan["plan_id"], new_start_date.isoformat(),
                    new_end_date
                ))
                new_sub_id = cursor.lastrowid

                conn.execute("""
                    INSERT INTO renewal_history (
                        old_sub_id, new_sub_id, member_id,
                        old_plan_name, new_plan_name,
                        old_start_date, old_end_date,
                        new_start_date, new_end_date, fee, renewed_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    old_sub_id, new_sub_id, member_id,
                    old_plan_name, plan_name,
                    old_start, old_end,
                    new_start_date.isoformat(), new_end_date,
                    float(plan["fee"]), renewed_at
                ))
                conn.commit()

                log_activity(
                    "RENEW", "Subscriptions",
                    f"Renewed membership for {member_name} (ID: {member_id}); "
                    f"{plan_name}; new subscription ID: {new_sub_id}; "
                    f"end date: {new_end_date}; fee Rs. {plan['fee']:g}"
                )

                receipt = {
                    "renewal_id": conn.execute(
                        "SELECT last_insert_rowid()"
                    ).fetchone()[0],
                    "member_id": member_id,
                    "member_name": member_name,
                    "old_subscription_id": old_sub_id,
                    "new_subscription_id": new_sub_id,
                    "old_plan": old_plan_name,
                    "new_plan": plan_name,
                    "start_date": new_start_date.isoformat(),
                    "end_date": new_end_date,
                    "fee": float(plan["fee"]),
                    "renewed_at": renewed_at
                }

                messagebox.showinfo(
                    "Renewal Successful",
                    f"Membership renewed successfully!\n\n"
                    f"Member: {member_name}\nPlan: {plan_name}\n"
                    f"New Start: {new_start_date.isoformat()}\n"
                    f"New End: {new_end_date}\nFee: Rs. {plan['fee']:g}",
                    parent=dialog
                )
                dialog.destroy()
                self.load_subscriptions()
                self.ask_receipt(receipt)

            except Exception as error:
                conn.rollback()
                messagebox.showerror(
                    "Renewal Error", str(error), parent=dialog)
            finally:
                conn.close()

        tk.Button(
            dialog, text="Confirm Renewal", command=save_renewal,
            bg=GREEN, fg=WHITE, relief="flat", padx=18, pady=8
        ).pack(pady=(0, 12))

    def ask_receipt(self, receipt):
        if not messagebox.askyesno(
            "Renewal Receipt",
            "Would you like to save a renewal receipt?",
            parent=self.window
        ):
            return

        path = filedialog.asksaveasfilename(
            parent=self.window,
            title="Save Renewal Receipt",
            defaultextension=".txt",
            initialfile=f"Renewal_Receipt_{receipt['renewal_id']}.txt",
            filetypes=[("Text Files", "*.txt")]
        )
        if not path:
            return

        content = f"""GYM MEMBERSHIP RENEWAL RECEIPT
========================================
Receipt / Renewal ID : {receipt['renewal_id']}
Date & Time          : {receipt['renewed_at']}

Member Name          : {receipt['member_name']}
Member ID            : {receipt['member_id']}

Previous Subscription: {receipt['old_subscription_id']}
Previous Plan        : {receipt['old_plan']}

New Subscription ID  : {receipt['new_subscription_id']}
New Membership Plan  : {receipt['new_plan']}
New Start Date       : {receipt['start_date']}
New End Date         : {receipt['end_date']}

Amount               : Rs. {receipt['fee']:.2f}
========================================
Thank you for choosing our gym!
"""
        try:
            with open(path, "w", encoding="utf-8") as file:
                file.write(content)
            messagebox.showinfo(
                "Receipt Saved", "Renewal receipt saved successfully.",
                parent=self.window)
        except OSError as error:
            messagebox.showerror(
                "Receipt Error", str(error), parent=self.window)

    def show_renewal_history(self):
        history_window = tk.Toplevel(self.window)
        history_window.title("Membership Renewal History")
        history_window.geometry("1100x500")
        history_window.configure(bg=BG_COLOR)

        tk.Label(
            history_window, text="Membership Renewal History",
            font=("Arial", 19, "bold"), bg=BG_COLOR, fg=NAVY
        ).pack(anchor="w", padx=20, pady=15)

        columns = (
            "Renewal ID", "Member ID", "Old Plan", "New Plan",
            "Old End Date", "New Start Date", "New End Date",
            "Fee", "Renewed At"
        )
        frame = tk.Frame(history_window, bg=WHITE)
        frame.pack(fill="both", expand=True, padx=20, pady=(0, 15))
        tree = ttk.Treeview(frame, columns=columns, show="headings")
        widths = [75, 75, 110, 110, 110, 115, 110, 80, 150]
        for column, width in zip(columns, widths):
            tree.heading(column, text=column)
            tree.column(column, width=width, anchor="center")
        ybar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        xbar = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=ybar.set, xscrollcommand=xbar.set)
        tree.pack(side="top", fill="both", expand=True)
        ybar.pack(side="right", fill="y")
        xbar.pack(side="bottom", fill="x")

        conn = create_connection()
        try:
            rows = conn.execute("""
                SELECT renewal_id, member_id, old_plan_name, new_plan_name,
                       old_end_date, new_start_date, new_end_date, fee, renewed_at
                FROM renewal_history
                ORDER BY renewal_id DESC
            """).fetchall()
        finally:
            conn.close()

        for row in rows:
            tree.insert("", "end", values=row)

    def delete_subscription(self):
        selected = self.table.selection()
        if not selected:
            messagebox.showwarning(
                "Selection Required", "Select a subscription to delete.",
                parent=self.window)
            return

        values = self.table.item(selected[0], "values")
        sub_id = int(values[0])

        if not messagebox.askyesno(
            "Confirm Delete", f"Delete subscription ID {sub_id}?",
            parent=self.window
        ):
            return

        conn = create_connection()
        try:
            conn.execute("DELETE FROM subscriptions WHERE sub_id = ?", (sub_id,))
            conn.commit()
            log_activity(
                "DELETE", "Subscriptions",
                f"Deleted subscription ID: {sub_id}"
            )
            messagebox.showinfo(
                "Deleted", "Subscription deleted successfully.",
                parent=self.window)
            self.load_subscriptions()
        except Exception as error:
            conn.rollback()
            messagebox.showerror(
                "Database Error", str(error), parent=self.window)
        finally:
            conn.close()
