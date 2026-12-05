import csv
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date, timedelta

from database import create_connection


BG = "#F4F6FA"
NAVY = "#172554"
BLUE = "#2563EB"
GREEN = "#059669"
RED = "#DC2626"
PURPLE = "#7C3AED"
WHITE = "#FFFFFF"
TEXT = "#1E293B"


class RevenueAnalyticsWindow:
    """Financial dashboard based on recorded payment transactions."""

    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Revenue Analytics")
        self.window.geometry("1250x780")
        self.window.minsize(1000, 650)
        self.window.configure(bg=BG)

        self.create_interface()
        self.refresh_data()

    def create_interface(self):
        header = tk.Frame(self.window, bg=BG)
        header.pack(fill="x", padx=25, pady=(18, 5))

        tk.Label(
            header, text="Revenue Analytics",
            font=("Arial", 22, "bold"), bg=BG, fg=NAVY
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Monitor actual payments, collection trends and outstanding membership balances.",
            font=("Arial", 10), bg=BG, fg="#64748B"
        ).pack(anchor="w", pady=(4, 0))

        self.cards_frame = tk.Frame(self.window, bg=BG)
        self.cards_frame.pack(fill="x", padx=20, pady=12)

        self.card_vars = {
            "total": tk.StringVar(value="Rs. 0.00"),
            "today": tk.StringVar(value="Rs. 0.00"),
            "month": tk.StringVar(value="Rs. 0.00"),
            "due": tk.StringVar(value="Rs. 0.00"),
        }
        card_data = [
            ("Total Collected", "total", BLUE),
            ("Today's Collection", "today", GREEN),
            ("This Month", "month", PURPLE),
            ("Outstanding Balance", "due", RED),
        ]
        for index, (title, key, color) in enumerate(card_data):
            card = tk.Frame(
                self.cards_frame, bg=WHITE,
                highlightbackground="#DCE3ED", highlightthickness=1,
                padx=14, pady=10
            )
            card.grid(row=0, column=index, padx=5, sticky="nsew")
            self.cards_frame.columnconfigure(index, weight=1)
            tk.Label(card, text=title, bg=WHITE, fg="#64748B",
                     font=("Arial", 9)).pack(anchor="w")
            tk.Label(card, textvariable=self.card_vars[key], bg=WHITE,
                     fg=color, font=("Arial", 16, "bold")).pack(anchor="w", pady=(5, 0))

        charts = tk.Frame(self.window, bg=BG)
        charts.pack(fill="x", padx=25, pady=(0, 10))
        charts.columnconfigure(0, weight=1)
        charts.columnconfigure(1, weight=1)

        left = tk.Frame(charts, bg=WHITE, highlightbackground="#DCE3ED",
                        highlightthickness=1)
        left.grid(row=0, column=0, padx=(0, 6), sticky="nsew")
        right = tk.Frame(charts, bg=WHITE, highlightbackground="#DCE3ED",
                         highlightthickness=1)
        right.grid(row=0, column=1, padx=(6, 0), sticky="nsew")

        tk.Label(left, text="Daily Collections (Last 7 Days)", bg=WHITE,
                 fg=TEXT, font=("Arial", 11, "bold")).pack(anchor="w", padx=12, pady=(9, 0))
        tk.Label(right, text="Collections by Payment Method", bg=WHITE,
                 fg=TEXT, font=("Arial", 11, "bold")).pack(anchor="w", padx=12, pady=(9, 0))

        self.daily_canvas = tk.Canvas(left, height=190, bg=WHITE, highlightthickness=0)
        self.daily_canvas.pack(fill="both", expand=True, padx=5, pady=5)
        self.method_canvas = tk.Canvas(right, height=190, bg=WHITE, highlightthickness=0)
        self.method_canvas.pack(fill="both", expand=True, padx=5, pady=5)

        history = tk.LabelFrame(
            self.window, text="Payment Report",
            font=("Arial", 11, "bold"), bg=WHITE, padx=10, pady=8
        )
        history.pack(fill="both", expand=True, padx=25, pady=(0, 12))

        filters = tk.Frame(history, bg=WHITE)
        filters.pack(fill="x", pady=(0, 8))

        self.from_var = tk.StringVar()
        self.to_var = tk.StringVar()
        self.method_filter = tk.StringVar(value="All")
        self.search_var = tk.StringVar()

        tk.Label(filters, text="From (YYYY-MM-DD)", bg=WHITE).grid(row=0, column=0, padx=4, pady=4, sticky="w")
        tk.Entry(filters, textvariable=self.from_var, width=14).grid(row=0, column=1, padx=4, pady=4)
        tk.Label(filters, text="To (YYYY-MM-DD)", bg=WHITE).grid(row=0, column=2, padx=4, pady=4, sticky="w")
        tk.Entry(filters, textvariable=self.to_var, width=14).grid(row=0, column=3, padx=4, pady=4)
        tk.Label(filters, text="Method", bg=WHITE).grid(row=0, column=4, padx=4, pady=4, sticky="w")
        ttk.Combobox(
            filters, textvariable=self.method_filter, state="readonly",
            values=("All", "Cash", "UPI", "Card", "Bank Transfer"), width=15
        ).grid(row=0, column=5, padx=4, pady=4)
        tk.Label(filters, text="Search", bg=WHITE).grid(row=0, column=6, padx=4, pady=4, sticky="w")
        tk.Entry(filters, textvariable=self.search_var, width=18).grid(row=0, column=7, padx=4, pady=4)

        buttons = tk.Frame(history, bg=WHITE)
        buttons.pack(fill="x", pady=(0, 8))
        tk.Button(buttons, text="Apply Filters", command=self.apply_filters,
                  bg=BLUE, fg=WHITE, relief="flat", padx=13, pady=6).pack(side="left", padx=3)
        tk.Button(buttons, text="Clear Filters", command=self.clear_filters,
                  bg="#64748B", fg=WHITE, relief="flat", padx=13, pady=6).pack(side="left", padx=3)
        tk.Button(buttons, text="Export CSV", command=self.export_csv,
                  bg=PURPLE, fg=WHITE, relief="flat", padx=13, pady=6).pack(side="right", padx=3)
        tk.Button(buttons, text="Refresh", command=self.refresh_data,
                  bg=GREEN, fg=WHITE, relief="flat", padx=13, pady=6).pack(side="right", padx=3)

        self.result_label = tk.Label(history, text="Showing 0 payments",
                                     bg=WHITE, fg="#64748B", font=("Arial", 9))
        self.result_label.pack(anchor="w", pady=(0, 4))

        columns = ("ID", "Member", "Plan", "Amount", "Method", "Date", "Reference")
        self.table = ttk.Treeview(history, columns=columns, show="headings", height=8)
        widths = {"ID": 55, "Member": 180, "Plan": 130, "Amount": 120,
                  "Method": 120, "Date": 120, "Reference": 180}
        for column in columns:
            self.table.heading(column, text=column)
            self.table.column(column, width=widths[column], anchor="center")
        ybar = ttk.Scrollbar(history, orient="vertical", command=self.table.yview)
        xbar = ttk.Scrollbar(history, orient="horizontal", command=self.table.xview)
        self.table.configure(yscrollcommand=ybar.set, xscrollcommand=xbar.set)
        self.table.pack(side="left", fill="both", expand=True)
        ybar.pack(side="right", fill="y")
        xbar.pack(side="bottom", fill="x")

    def _query_summary(self):
        today = date.today().isoformat()
        month_start = date.today().replace(day=1).isoformat()
        conn = create_connection()
        try:
            total = conn.execute(
                "SELECT COALESCE(SUM(amount), 0) FROM payments"
            ).fetchone()[0]
            today_total = conn.execute(
                "SELECT COALESCE(SUM(amount), 0) FROM payments WHERE payment_date = ?",
                (today,)
            ).fetchone()[0]
            month_total = conn.execute(
                "SELECT COALESCE(SUM(amount), 0) FROM payments WHERE payment_date >= ? AND payment_date <= ?",
                (month_start, today)
            ).fetchone()[0]
            due = conn.execute("""
                SELECT COALESCE(SUM(
                    CASE WHEN x.fee > x.paid THEN x.fee - x.paid ELSE 0 END
                ), 0)
                FROM (
                    SELECT s.sub_id, p.fee AS fee,
                           COALESCE(SUM(pay.amount), 0) AS paid
                    FROM subscriptions s
                    JOIN plans p ON p.plan_id = s.plan_id
                    LEFT JOIN payments pay ON pay.sub_id = s.sub_id
                    WHERE COALESCE(s.active_status, '') != 'Renewed'
                    GROUP BY s.sub_id, p.fee
                ) x
            """).fetchone()[0]
            return float(total or 0), float(today_total or 0), float(month_total or 0), float(due or 0)
        finally:
            conn.close()

    def _load_chart_data(self):
        today = date.today()
        start = (today - timedelta(days=6)).isoformat()
        conn = create_connection()
        try:
            daily_rows = conn.execute("""
                SELECT payment_date, COALESCE(SUM(amount), 0)
                FROM payments
                WHERE payment_date >= ? AND payment_date <= ?
                GROUP BY payment_date
                ORDER BY payment_date
            """, (start, today.isoformat())).fetchall()
            method_rows = conn.execute("""
                SELECT payment_method, COALESCE(SUM(amount), 0)
                FROM payments
                GROUP BY payment_method
                ORDER BY SUM(amount) DESC
            """).fetchall()
        finally:
            conn.close()

        daily_map = {row[0]: float(row[1] or 0) for row in daily_rows}
        daily = []
        for offset in range(6, -1, -1):
            day = today - timedelta(days=offset)
            daily.append((day.strftime("%d %b"), daily_map.get(day.isoformat(), 0.0)))
        return daily, [(str(r[0]), float(r[1] or 0)) for r in method_rows]

    def _draw_bars(self, canvas, rows, color, money=False):
        canvas.delete("all")
        canvas.update_idletasks()
        width = max(canvas.winfo_width(), 400)
        height = max(canvas.winfo_height(), 170)
        left, right, top, bottom = 45, width - 18, 18, height - 35
        canvas.create_line(left, bottom, right, bottom, fill="#94A3B8")
        if not rows or max((v for _, v in rows), default=0) <= 0:
            canvas.create_text(width / 2, height / 2, text="No payment data available",
                               fill="#64748B", font=("Arial", 9))
            return
        maximum = max(v for _, v in rows)
        slot = (right - left) / len(rows)
        bar_width = min(42, slot * 0.55)
        for i, (label, value) in enumerate(rows):
            center = left + slot * (i + 0.5)
            bar_h = (value / maximum) * (bottom - top - 20)
            y = bottom - bar_h
            canvas.create_rectangle(center - bar_width / 2, y, center + bar_width / 2,
                                    bottom, fill=color, outline="")
            shown = f"{value:,.0f}" if money else f"{value:,.0f}"
            canvas.create_text(center, max(top + 7, y - 9), text=shown,
                               fill=TEXT, font=("Arial", 8, "bold"))
            short_label = label if len(label) <= 10 else label[:9] + "…"
            canvas.create_text(center, bottom + 14, text=short_label,
                               fill="#475569", font=("Arial", 8))

    def apply_filters(self):
        self.load_report()

    def clear_filters(self):
        self.from_var.set("")
        self.to_var.set("")
        self.method_filter.set("All")
        self.search_var.set("")
        self.load_report()

    def load_report(self):
        start = self.from_var.get().strip()
        end = self.to_var.get().strip()
        for value, label in ((start, "From date"), (end, "To date")):
            if value:
                try:
                    date.fromisoformat(value)
                except ValueError:
                    messagebox.showerror("Invalid Date", f"{label} must use YYYY-MM-DD format.",
                                         parent=self.window)
                    return
        if start and end and start > end:
            messagebox.showerror("Invalid Date Range", "The From date cannot be after the To date.",
                                 parent=self.window)
            return

        conditions = []
        params = []
        if start:
            conditions.append("payment_date >= ?")
            params.append(start)
        if end:
            conditions.append("payment_date <= ?")
            params.append(end)
        if self.method_filter.get() != "All":
            conditions.append("payment_method = ?")
            params.append(self.method_filter.get())
        search = self.search_var.get().strip()
        if search:
            conditions.append("(member_name LIKE ? OR plan_name LIKE ? OR COALESCE(reference, '') LIKE ? OR CAST(payment_id AS TEXT) LIKE ?)")
            params.extend([f"%{search}%"] * 4)

        sql = """
            SELECT payment_id, member_name, plan_name, amount,
                   payment_method, payment_date, COALESCE(reference, '')
            FROM payments
        """
        if conditions:
            sql += " WHERE " + " AND ".join(conditions)
        sql += " ORDER BY payment_id DESC"

        conn = create_connection()
        try:
            rows = conn.execute(sql, params).fetchall()
        except Exception as error:
            messagebox.showerror("Report Error", str(error), parent=self.window)
            return
        finally:
            conn.close()

        for item in self.table.get_children():
            self.table.delete(item)
        for row in rows:
            display = list(row)
            display[3] = f"Rs. {float(display[3]):,.2f}"
            self.table.insert("", "end", values=display)
        self.result_label.config(text=f"Showing {len(rows)} payments")
        self.current_rows = rows

    def refresh_data(self):
        try:
            total, today, month, due = self._query_summary()
            self.card_vars["total"].set(f"Rs. {total:,.2f}")
            self.card_vars["today"].set(f"Rs. {today:,.2f}")
            self.card_vars["month"].set(f"Rs. {month:,.2f}")
            self.card_vars["due"].set(f"Rs. {due:,.2f}")
            daily, methods = self._load_chart_data()
            self._draw_bars(self.daily_canvas, daily, BLUE, money=True)
            self._draw_bars(self.method_canvas, methods, GREEN, money=True)
            self.load_report()
        except Exception as error:
            messagebox.showerror("Analytics Error", str(error), parent=self.window)

    def export_csv(self):
        rows = getattr(self, "current_rows", [])
        if not rows:
            messagebox.showwarning("No Data", "There are no payment records to export.",
                                   parent=self.window)
            return
        path = filedialog.asksaveasfilename(
            parent=self.window, title="Export Revenue Report",
            defaultextension=".csv", initialfile="Gym_Revenue_Report.csv",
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
            messagebox.showinfo("Export Successful", "Revenue report exported successfully.",
                                parent=self.window)
        except OSError as error:
            messagebox.showerror("Export Error", str(error), parent=self.window)
