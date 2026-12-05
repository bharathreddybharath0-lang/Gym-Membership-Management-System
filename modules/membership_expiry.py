import csv
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime

from database import create_connection


BG_COLOR = "#F4F6FA"
WHITE = "#FFFFFF"
NAVY = "#172554"
TEXT = "#1E293B"
MUTED = "#64748B"
BLUE = "#2563EB"
AMBER = "#D97706"
RED = "#DC2626"
GREEN = "#059669"


class MembershipExpiryWindow:
    """View memberships expiring soon, today, or already expired."""

    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Membership Expiry Notifications")
        self.window.geometry("1150x700")
        self.window.minsize(900, 550)
        self.window.configure(bg=BG_COLOR)

        self.status_var = tk.StringVar(value="All")
        self.search_var = tk.StringVar()
        self.records = []

        self.create_interface()
        self.refresh_data()

    def create_interface(self):
        tk.Label(
            self.window,
            text="Membership Expiry Notifications",
            font=("Arial", 22, "bold"),
            bg=BG_COLOR,
            fg=NAVY
        ).pack(anchor="w", padx=22, pady=(18, 4))

        tk.Label(
            self.window,
            text="Track memberships expiring soon, expiring today, and already expired.",
            font=("Arial", 10),
            bg=BG_COLOR,
            fg=MUTED
        ).pack(anchor="w", padx=22, pady=(0, 12))

        self.summary_frame = tk.Frame(self.window, bg=BG_COLOR)
        self.summary_frame.pack(fill="x", padx=18, pady=5)

        filter_frame = tk.Frame(self.window, bg=WHITE)
        filter_frame.pack(fill="x", padx=22, pady=10)

        tk.Label(
            filter_frame, text="Status:", bg=WHITE, fg=TEXT,
            font=("Arial", 9, "bold")
        ).pack(side="left", padx=(10, 5), pady=10)

        self.status_filter = ttk.Combobox(
            filter_frame,
            textvariable=self.status_var,
            values=["All", "Expiring Soon", "Expires Today", "Expired", "Active"],
            state="readonly",
            width=17
        )
        self.status_filter.pack(side="left", padx=4)

        tk.Label(
            filter_frame, text="Search:", bg=WHITE, fg=TEXT,
            font=("Arial", 9, "bold")
        ).pack(side="left", padx=(15, 5))

        search_entry = tk.Entry(
            filter_frame, textvariable=self.search_var, width=25
        )
        search_entry.pack(side="left", padx=4, ipady=4)
        search_entry.bind("<Return>", lambda event: self.load_records())

        tk.Button(
            filter_frame, text="Apply",
            command=self.load_records,
            bg=BLUE, fg=WHITE, relief="flat", padx=12, pady=5
        ).pack(side="left", padx=6)

        tk.Button(
            filter_frame, text="Clear",
            command=self.clear_filters,
            bg="#64748B", fg=WHITE, relief="flat", padx=12, pady=5
        ).pack(side="left", padx=4)

        tk.Button(
            filter_frame, text="Refresh",
            command=self.refresh_data,
            bg=GREEN, fg=WHITE, relief="flat", padx=12, pady=5
        ).pack(side="right", padx=10)

        table_frame = tk.Frame(self.window, bg=WHITE)
        table_frame.pack(fill="both", expand=True, padx=22, pady=(2, 8))

        columns = (
            "Member ID", "Member Name", "Phone", "Plan",
            "Start Date", "End Date", "Days Left", "Status"
        )
        self.table = ttk.Treeview(
            table_frame, columns=columns, show="headings"
        )

        widths = {
            "Member ID": 75, "Member Name": 145, "Phone": 120,
            "Plan": 115, "Start Date": 110, "End Date": 110,
            "Days Left": 85, "Status": 125
        }

        for column in columns:
            self.table.heading(column, text=column)
            self.table.column(
                column, width=widths[column], anchor="center"
            )

        vertical = ttk.Scrollbar(
            table_frame, orient="vertical", command=self.table.yview
        )
        horizontal = ttk.Scrollbar(
            table_frame, orient="horizontal", command=self.table.xview
        )
        self.table.configure(
            yscrollcommand=vertical.set,
            xscrollcommand=horizontal.set
        )
        self.table.pack(side="top", fill="both", expand=True)
        vertical.pack(side="right", fill="y")
        horizontal.pack(side="bottom", fill="x")

        bottom = tk.Frame(self.window, bg=BG_COLOR)
        bottom.pack(fill="x", padx=22, pady=(0, 12))

        self.result_label = tk.Label(
            bottom, text="Showing 0 memberships",
            bg=BG_COLOR, fg=MUTED, font=("Arial", 9)
        )
        self.result_label.pack(side="left")

        tk.Button(
            bottom, text="Open Renewal",
            command=self.open_renewal_screen,
            bg=GREEN, fg=WHITE, relief="flat",
            padx=14, pady=6
        ).pack(side="right", padx=8)

        tk.Button(
            bottom, text="Export CSV",
            command=self.export_csv,
            bg=BLUE, fg=WHITE, relief="flat",
            padx=14, pady=6
        ).pack(side="right")

        tk.Button(
            bottom, text="Close",
            command=self.window.destroy,
            bg="#64748B", fg=WHITE, relief="flat",
            padx=14, pady=6
        ).pack(side="right", padx=8)

    def fetch_records(self):
        conn = create_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT
                    m.member_id,
                    m.name,
                    COALESCE(m.phone, ''),
                    p.plan_name,
                    s.start_date,
                    s.end_date,
                    CAST(julianday(date(s.end_date)) -
                         julianday(date('now', 'localtime')) AS INTEGER) AS days_left
                FROM subscriptions s
                JOIN members m ON m.member_id = s.member_id
                JOIN plans p ON p.plan_id = s.plan_id
                ORDER BY date(s.end_date) ASC, m.name ASC
            """)
            rows = cursor.fetchall()
        finally:
            conn.close()

        results = []
        for row in rows:
            days_left = row[6]
            if days_left < 0:
                status = "Expired"
            elif days_left == 0:
                status = "Expires Today"
            elif days_left <= 7:
                status = "Expiring Soon"
            else:
                status = "Active"

            results.append(tuple(row) + (status,))
        return results

    def create_summary_cards(self, records):
        for widget in self.summary_frame.winfo_children():
            widget.destroy()

        counts = {
            "Expiring Soon": 0,
            "Expires Today": 0,
            "Expired": 0,
            "Active": 0
        }
        for record in records:
            counts[record[7]] += 1

        cards = [
            ("Expiring in 7 Days", counts["Expiring Soon"], AMBER),
            ("Expires Today", counts["Expires Today"], "#EA580C"),
            ("Expired", counts["Expired"], RED),
            ("Active", counts["Active"], GREEN)
        ]

        for index, (label, value, color) in enumerate(cards):
            card = tk.Frame(
                self.summary_frame, bg=WHITE,
                highlightbackground="#E2E8F0",
                highlightthickness=1
            )
            card.grid(
                row=0, column=index, padx=4, pady=3, sticky="nsew"
            )
            self.summary_frame.columnconfigure(index, weight=1)

            tk.Label(
                card, text=label, bg=WHITE, fg=MUTED,
                font=("Arial", 9)
            ).pack(anchor="w", padx=12, pady=(9, 2))

            tk.Label(
                card, text=str(value), bg=WHITE, fg=color,
                font=("Arial", 20, "bold")
            ).pack(anchor="w", padx=12, pady=(0, 9))

    def refresh_data(self):
        try:
            self.records = self.fetch_records()
            self.create_summary_cards(self.records)
            self.load_records()
        except Exception as error:
            messagebox.showerror(
                "Membership Expiry Error",
                f"Unable to load membership expiry records:\n{error}",
                parent=self.window
            )

    def load_records(self):
        for item in self.table.get_children():
            self.table.delete(item)

        selected_status = self.status_var.get()
        search = self.search_var.get().strip().lower()

        filtered = []
        for record in self.records:
            if selected_status != "All" and record[7] != selected_status:
                continue

            searchable = " ".join(str(value) for value in record).lower()
            if search and search not in searchable:
                continue

            filtered.append(record)

        for record in filtered:
            self.table.insert("", "end", values=record)

        self.result_label.config(
            text=f"Showing {len(filtered)} of {len(self.records)} memberships"
        )

    def clear_filters(self):
        self.status_var.set("All")
        self.search_var.set("")
        self.load_records()

    def open_renewal_screen(self):
        """Open Subscription Management, where a selected subscription can be renewed."""
        try:
            from modules.subscriptions import SubscriptionsWindow
            SubscriptionsWindow(self.window)
        except Exception as error:
            messagebox.showerror(
                "Renewal Screen Error",
                f"Unable to open the renewal screen:\n{error}",
                parent=self.window
            )

    def export_csv(self):
        rows = [
            self.table.item(item, "values")
            for item in self.table.get_children()
        ]

        if not rows:
            messagebox.showwarning(
                "No Data", "There are no matching memberships to export.",
                parent=self.window
            )
            return

        path = filedialog.asksaveasfilename(
            parent=self.window,
            title="Export Membership Expiry Report",
            defaultextension=".csv",
            initialfile="Membership_Expiry_Report.csv",
            filetypes=[("CSV Files", "*.csv")]
        )
        if not path:
            return

        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as file:
                writer = csv.writer(file)
                writer.writerow((
                    "Member ID", "Member Name", "Phone", "Plan",
                    "Start Date", "End Date", "Days Left", "Status"
                ))
                writer.writerows(rows)

            messagebox.showinfo(
                "Export Successful",
                f"Exported {len(rows)} membership records.",
                parent=self.window
            )
        except Exception as error:
            messagebox.showerror(
                "Export Error", str(error), parent=self.window
            )
