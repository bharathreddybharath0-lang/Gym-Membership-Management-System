
import csv
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime

from database import create_connection
from modules.activity_logger import create_activity_table


# ==========================================
# APPLICATION COLORS
# ==========================================

BG_COLOR = "#F4F6FA"
NAVY = "#172554"
BLUE = "#2563EB"
GREEN = "#059669"
RED = "#DC2626"
PURPLE = "#7C3AED"
WHITE = "#FFFFFF"
TEXT = "#1E293B"
MUTED = "#64748B"


class ActivityLogWindow:
    """Administrator activity analytics and advanced audit filters."""

    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Administrator Activity Analytics")
        self.window.geometry("1300x850")
        self.window.minsize(1050, 700)
        self.window.configure(bg=BG_COLOR)

        create_activity_table()

        self.create_interface()
        self.refresh_dashboard()

    # ======================================
    # MAIN INTERFACE
    # ======================================

    def create_interface(self):

        header = tk.Frame(self.window, bg=BG_COLOR)
        header.pack(fill="x", padx=25, pady=(15, 5))

        tk.Label(
            header,
            text="Activity Analytics",
            font=("Arial", 23, "bold"),
            bg=BG_COLOR,
            fg=NAVY
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Monitor administrator actions and system activity.",
            font=("Arial", 10),
            bg=BG_COLOR,
            fg=MUTED
        ).pack(anchor="w", pady=(4, 8))

        # Statistics cards
        self.stats_frame = tk.Frame(self.window, bg=BG_COLOR)
        self.stats_frame.pack(fill="x", padx=25, pady=5)

        # Charts
        charts_frame = tk.Frame(self.window, bg=BG_COLOR)
        charts_frame.pack(fill="x", padx=25, pady=7)

        charts_frame.columnconfigure(0, weight=1)
        charts_frame.columnconfigure(1, weight=1)

        self.module_chart_card = tk.Frame(
            charts_frame,
            bg=WHITE,
            highlightbackground="#E2E8F0",
            highlightthickness=1
        )
        self.module_chart_card.grid(
            row=0, column=0, sticky="nsew", padx=(0, 6)
        )

        self.login_chart_card = tk.Frame(
            charts_frame,
            bg=WHITE,
            highlightbackground="#E2E8F0",
            highlightthickness=1
        )
        self.login_chart_card.grid(
            row=0, column=1, sticky="nsew", padx=(6, 0)
        )

        tk.Label(
            self.module_chart_card,
            text="Activity by Module",
            font=("Arial", 12, "bold"),
            bg=WHITE,
            fg=TEXT
        ).pack(anchor="w", padx=15, pady=(8, 0))

        self.module_canvas = tk.Canvas(
            self.module_chart_card,
            height=135,
            bg=WHITE,
            highlightthickness=0
        )
        self.module_canvas.pack(fill="both", expand=True, padx=10, pady=4)

        tk.Label(
            self.login_chart_card,
            text="Login Activity",
            font=("Arial", 12, "bold"),
            bg=WHITE,
            fg=TEXT
        ).pack(anchor="w", padx=15, pady=(8, 0))

        self.login_canvas = tk.Canvas(
            self.login_chart_card,
            height=135,
            bg=WHITE,
            highlightthickness=0
        )
        self.login_canvas.pack(fill="both", expand=True, padx=10, pady=4)

        # Activity history
        history_frame = tk.Frame(self.window, bg=BG_COLOR)
        history_frame.pack(
            fill="both", expand=True, padx=25, pady=(5, 10)
        )

        tk.Label(
            history_frame,
            text="Activity History",
            font=("Arial", 14, "bold"),
            bg=BG_COLOR,
            fg=TEXT
        ).pack(anchor="w", pady=(0, 7))

        # ==================================
        # FILTER SECTION
        # ==================================

        filter_frame = tk.Frame(
            history_frame,
            bg=WHITE,
            highlightbackground="#E2E8F0",
            highlightthickness=1
        )
        filter_frame.pack(fill="x", pady=(0, 8))

        # Variables
        self.search_var = tk.StringVar()
        self.admin_var = tk.StringVar(value="All")
        self.module_var = tk.StringVar(value="All")
        self.action_var = tk.StringVar(value="All")
        self.start_date_var = tk.StringVar()
        self.end_date_var = tk.StringVar()

        # First filter row
        row1 = tk.Frame(filter_frame, bg=WHITE)
        row1.pack(fill="x", padx=10, pady=(9, 4))

        tk.Label(
            row1, text="Administrator:",
            bg=WHITE, fg=TEXT
        ).pack(side="left", padx=(2, 4))

        self.admin_filter = ttk.Combobox(
            row1,
            textvariable=self.admin_var,
            width=13,
            state="readonly"
        )
        self.admin_filter.pack(side="left", padx=3)

        tk.Label(
            row1, text="Module:",
            bg=WHITE, fg=TEXT
        ).pack(side="left", padx=(10, 4))

        self.module_filter = ttk.Combobox(
            row1,
            textvariable=self.module_var,
            width=15,
            state="readonly"
        )
        self.module_filter.pack(side="left", padx=3)

        tk.Label(
            row1, text="Action:",
            bg=WHITE, fg=TEXT
        ).pack(side="left", padx=(10, 4))

        self.action_filter = ttk.Combobox(
            row1,
            textvariable=self.action_var,
            width=15,
            state="readonly"
        )
        self.action_filter.pack(side="left", padx=3)

        # Second filter row
        row2 = tk.Frame(filter_frame, bg=WHITE)
        row2.pack(fill="x", padx=10, pady=(4, 9))

        tk.Label(
            row2,
            text="From (YYYY-MM-DD):",
            bg=WHITE,
            fg=TEXT
        ).pack(side="left", padx=(2, 4))

        tk.Entry(
            row2,
            textvariable=self.start_date_var,
            width=13
        ).pack(side="left", padx=3, ipady=3)

        tk.Label(
            row2,
            text="To (YYYY-MM-DD):",
            bg=WHITE,
            fg=TEXT
        ).pack(side="left", padx=(10, 4))

        tk.Entry(
            row2,
            textvariable=self.end_date_var,
            width=13
        ).pack(side="left", padx=3, ipady=3)

        tk.Label(
            row2,
            text="Search:",
            bg=WHITE,
            fg=TEXT
        ).pack(side="left", padx=(12, 4))

        search_entry = tk.Entry(
            row2,
            textvariable=self.search_var,
            width=20
        )
        search_entry.pack(side="left", padx=3, ipady=3)

        search_entry.bind(
            "<Return>",
            lambda event: self.load_activities()
        )

        # Buttons
        button_frame = tk.Frame(history_frame, bg=BG_COLOR)
        button_frame.pack(fill="x", pady=(0, 7))

        tk.Button(
            button_frame,
            text="Apply Filters",
            command=self.apply_filters,
            bg=BLUE,
            fg=WHITE,
            relief="flat",
            font=("Arial", 9, "bold"),
            cursor="hand2",
            padx=12,
            pady=6
        ).pack(side="left", padx=(0, 6))

        tk.Button(
            button_frame,
            text="Clear Filters",
            command=self.clear_filters,
            bg="#64748B",
            fg=WHITE,
            relief="flat",
            font=("Arial", 9, "bold"),
            cursor="hand2",
            padx=12,
            pady=6
        ).pack(side="left", padx=6)

        tk.Button(
            button_frame,
            text="Refresh",
            command=self.refresh_dashboard,
            bg=GREEN,
            fg=WHITE,
            relief="flat",
            font=("Arial", 9, "bold"),
            cursor="hand2",
            padx=12,
            pady=6
        ).pack(side="right", padx=4)

        tk.Button(
            button_frame,
            text="Export Filtered CSV",
            command=self.export_csv,
            bg=PURPLE,
            fg=WHITE,
            relief="flat",
            font=("Arial", 9, "bold"),
            cursor="hand2",
            padx=12,
            pady=6
        ).pack(side="right", padx=4)

        # Result count
        self.result_label = tk.Label(
            history_frame,
            text="Showing 0 activities",
            bg=BG_COLOR,
            fg=MUTED,
            font=("Arial", 9)
        )
        self.result_label.pack(anchor="w", pady=(0, 4))

        # ==================================
        # ACTIVITY TABLE
        # ==================================

        table_frame = tk.Frame(history_frame, bg=WHITE)
        table_frame.pack(fill="both", expand=True)

        columns = (
            "ID",
            "Admin",
            "Action",
            "Module",
            "Description",
            "Date & Time"
        )

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        widths = {
            "ID": 55,
            "Admin": 100,
            "Action": 110,
            "Module": 120,
            "Description": 390,
            "Date & Time": 165
        }

        for column in columns:
            self.table.heading(column, text=column)
            self.table.column(
                column,
                width=widths[column],
                anchor="center"
            )

        vertical = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.table.yview
        )

        horizontal = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=self.table.xview
        )

        self.table.configure(
            yscrollcommand=vertical.set,
            xscrollcommand=horizontal.set
        )

        self.table.pack(side="top", fill="both", expand=True)
        vertical.pack(side="right", fill="y")
        horizontal.pack(side="bottom", fill="x")

        tk.Button(
            self.window,
            text="Close",
            command=self.window.destroy,
            bg="#64748B",
            fg=WHITE,
            relief="flat",
            width=12,
            cursor="hand2"
        ).pack(anchor="e", padx=25, pady=(0, 10))

    # ======================================
    # LOAD FILTER OPTIONS
    # ======================================

    def load_filter_options(self):

        conn = create_connection()

        try:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT DISTINCT admin_username
                FROM activity_logs
                ORDER BY admin_username
            """)
            admins = [row[0] for row in cursor.fetchall()]

            cursor.execute("""
                SELECT DISTINCT module
                FROM activity_logs
                ORDER BY module
            """)
            modules = [row[0] for row in cursor.fetchall()]

            cursor.execute("""
                SELECT DISTINCT action
                FROM activity_logs
                ORDER BY action
            """)
            actions = [row[0] for row in cursor.fetchall()]

        finally:
            conn.close()

        self.admin_filter["values"] = ["All"] + admins
        self.module_filter["values"] = ["All"] + modules
        self.action_filter["values"] = ["All"] + actions

        if self.admin_var.get() not in self.admin_filter["values"]:
            self.admin_var.set("All")

        if self.module_var.get() not in self.module_filter["values"]:
            self.module_var.set("All")

        if self.action_var.get() not in self.action_filter["values"]:
            self.action_var.set("All")

    # ======================================
    # STATISTICS
    # ======================================

    def get_statistics(self):

        stats = {
            "total": 0,
            "today": 0,
            "failed": 0,
            "admins": 0
        }

        conn = create_connection()

        try:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT COUNT(*) FROM activity_logs
            """)
            stats["total"] = cursor.fetchone()[0]

            cursor.execute("""
                SELECT COUNT(*)
                FROM activity_logs
                WHERE date(activity_time) =
                      date('now', 'localtime')
            """)
            stats["today"] = cursor.fetchone()[0]

            cursor.execute("""
                SELECT COUNT(*)
                FROM activity_logs
                WHERE UPPER(action) = 'FAILED_LOGIN'
            """)
            stats["failed"] = cursor.fetchone()[0]

            cursor.execute("""
                SELECT COUNT(DISTINCT admin_username)
                FROM activity_logs
                WHERE admin_username != 'System'
            """)
            stats["admins"] = cursor.fetchone()[0]

        finally:
            conn.close()

        return stats

    # ======================================
    # STATISTICS CARDS
    # ======================================

    def create_stat_cards(self, stats):

        for widget in self.stats_frame.winfo_children():
            widget.destroy()

        cards = [
            ("Total Activities", stats["total"], BLUE),
            ("Today's Activities", stats["today"], GREEN),
            ("Failed Login Attempts", stats["failed"], RED),
            ("Administrators", stats["admins"], PURPLE)
        ]

        for index, (title, value, color) in enumerate(cards):

            card = tk.Frame(
                self.stats_frame,
                bg=WHITE,
                highlightbackground="#E2E8F0",
                highlightthickness=1
            )

            card.grid(
                row=0,
                column=index,
                padx=5,
                pady=4,
                sticky="nsew"
            )

            self.stats_frame.columnconfigure(index, weight=1)

            tk.Label(
                card,
                text=title,
                font=("Arial", 9),
                bg=WHITE,
                fg=MUTED
            ).pack(anchor="w", padx=14, pady=(10, 3))

            tk.Label(
                card,
                text=str(value),
                font=("Arial", 21, "bold"),
                bg=WHITE,
                fg=color
            ).pack(anchor="w", padx=14, pady=(0, 10))

    # ======================================
    # CHART DATA
    # ======================================

    def get_chart_data(self):

        module_data = []
        login_data = [0, 0]

        conn = create_connection()

        try:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT module, COUNT(*)
                FROM activity_logs
                GROUP BY module
                ORDER BY COUNT(*) DESC
                LIMIT 6
            """)

            module_data = cursor.fetchall()

            cursor.execute("""
                SELECT
                    SUM(CASE WHEN UPPER(action) = 'LOGIN'
                        THEN 1 ELSE 0 END),
                    SUM(CASE WHEN UPPER(action) = 'FAILED_LOGIN'
                        THEN 1 ELSE 0 END)
                FROM activity_logs
            """)

            result = cursor.fetchone()

            if result:
                login_data = [
                    int(result[0] or 0),
                    int(result[1] or 0)
                ]

        finally:
            conn.close()

        return module_data, login_data

    # ======================================
    # DRAW MODULE CHART
    # ======================================

    def draw_module_chart(self, data):

        canvas = self.module_canvas
        canvas.delete("all")
        canvas.update_idletasks()

        width = max(canvas.winfo_width(), 350)

        if not data:
            canvas.create_text(
                width / 2, 65,
                text="No activity data available",
                fill=MUTED
            )
            return

        max_value = max(value for _, value in data)

        y = 15
        bar_left = 125
        max_bar_width = max(width - bar_left - 45, 100)

        for module, count in data:

            canvas.create_text(
                5, y + 7,
                text=str(module),
                anchor="w",
                font=("Arial", 8),
                fill=TEXT
            )

            bar_width = count / max_value * max_bar_width

            canvas.create_rectangle(
                bar_left, y,
                bar_left + bar_width, y + 15,
                fill=BLUE,
                outline=""
            )

            canvas.create_text(
                min(bar_left + bar_width + 18, width - 15),
                y + 7,
                text=str(count),
                font=("Arial", 8, "bold"),
                fill=TEXT
            )

            y += 24

    # ======================================
    # DRAW LOGIN CHART
    # ======================================

    def draw_login_chart(self, data):

        canvas = self.login_canvas
        canvas.delete("all")
        canvas.update_idletasks()

        width = max(canvas.winfo_width(), 350)

        labels = [
            ("Successful Login", data[0], GREEN),
            ("Failed Login", data[1], RED)
        ]

        max_value = max(data, default=0)

        if max_value == 0:
            canvas.create_text(
                width / 2, 65,
                text="No login activity available",
                fill=MUTED
            )
            return

        bar_left = 135
        max_bar_width = max(width - bar_left - 60, 100)
        y = 30

        for label, value, color in labels:

            canvas.create_text(
                8, y + 9,
                text=label,
                anchor="w",
                font=("Arial", 8),
                fill=TEXT
            )

            bar_width = value / max_value * max_bar_width

            canvas.create_rectangle(
                bar_left, y,
                bar_left + bar_width, y + 18,
                fill=color,
                outline=""
            )

            canvas.create_text(
                min(bar_left + bar_width + 18, width - 15),
                y + 9,
                text=str(value),
                font=("Arial", 9, "bold"),
                fill=TEXT
            )

            y += 48

    # ======================================
    # DATE VALIDATION
    # ======================================

    def validate_dates(self):

        start_date = self.start_date_var.get().strip()
        end_date = self.end_date_var.get().strip()

        try:
            if start_date:
                datetime.strptime(start_date, "%Y-%m-%d")

            if end_date:
                datetime.strptime(end_date, "%Y-%m-%d")

        except ValueError:
            messagebox.showerror(
                "Invalid Date",
                "Enter dates in YYYY-MM-DD format.\nExample: 2026-11-24",
                parent=self.window
            )
            return False

        if start_date and end_date and start_date > end_date:
            messagebox.showerror(
                "Invalid Date Range",
                "The From date cannot be later than the To date.",
                parent=self.window
            )
            return False

        return True

    # ======================================
    # BUILD FILTER QUERY
    # ======================================

    def get_filtered_records(self):

        if not self.validate_dates():
            return None

        query = """
            SELECT activity_id,
                   admin_username,
                   action,
                   module,
                   description,
                   activity_time
            FROM activity_logs
            WHERE 1 = 1
        """

        params = []

        if self.admin_var.get() != "All":
            query += " AND admin_username = ?"
            params.append(self.admin_var.get())

        if self.module_var.get() != "All":
            query += " AND module = ?"
            params.append(self.module_var.get())

        if self.action_var.get() != "All":
            query += " AND action = ?"
            params.append(self.action_var.get())

        start_date = self.start_date_var.get().strip()
        end_date = self.end_date_var.get().strip()

        if start_date:
            query += " AND date(activity_time) >= date(?)"
            params.append(start_date)

        if end_date:
            query += " AND date(activity_time) <= date(?)"
            params.append(end_date)

        search = self.search_var.get().strip()

        if search:
            query += """
                AND (
                    admin_username LIKE ?
                    OR action LIKE ?
                    OR module LIKE ?
                    OR description LIKE ?
                    OR activity_time LIKE ?
                )
            """
            params.extend([f"%{search}%"] * 5)

        query += " ORDER BY activity_id DESC"

        conn = create_connection()

        try:
            cursor = conn.cursor()
            cursor.execute(query, params)
            return cursor.fetchall()

        finally:
            conn.close()

    # ======================================
    # LOAD ACTIVITY TABLE
    # ======================================

    def load_activities(self):

        for item in self.table.get_children():
            self.table.delete(item)

        records = self.get_filtered_records()

        if records is None:
            return

        for record in records:
            self.table.insert(
                "",
                "end",
                values=record
            )

        self.result_label.config(
            text=f"Showing {len(records)} activities"
        )

    # ======================================
    # APPLY FILTERS
    # ======================================

    def apply_filters(self):
        self.load_activities()

    # ======================================
    # CLEAR FILTERS
    # ======================================

    def clear_filters(self):

        self.admin_var.set("All")
        self.module_var.set("All")
        self.action_var.set("All")

        self.start_date_var.set("")
        self.end_date_var.set("")
        self.search_var.set("")

        self.load_activities()

    # ======================================
    # REFRESH DASHBOARD
    # ======================================

    def refresh_dashboard(self):

        try:
            self.load_filter_options()

            stats = self.get_statistics()
            self.create_stat_cards(stats)

            module_data, login_data = self.get_chart_data()

            self.draw_module_chart(module_data)
            self.draw_login_chart(login_data)

            self.load_activities()

        except Exception as error:
            messagebox.showerror(
                "Dashboard Error",
                f"Unable to refresh dashboard:\n{error}",
                parent=self.window
            )

    # ======================================
    # EXPORT FILTERED CSV
    # ======================================

    def export_csv(self):

        rows = [
            self.table.item(item, "values")
            for item in self.table.get_children()
        ]

        if not rows:
            messagebox.showwarning(
                "No Data",
                "There are no matching activities to export.",
                parent=self.window
            )
            return

        path = filedialog.asksaveasfilename(
            parent=self.window,
            title="Export Filtered Activity Log",
            defaultextension=".csv",
            initialfile="Gym_Filtered_Activity_Log.csv",
            filetypes=[("CSV Files", "*.csv")]
        )

        if not path:
            return

        try:
            with open(
                path,
                "w",
                newline="",
                encoding="utf-8-sig"
            ) as file:

                writer = csv.writer(file)

                writer.writerow((
                    "Activity ID",
                    "Admin",
                    "Action",
                    "Module",
                    "Description",
                    "Date & Time"
                ))

                writer.writerows(rows)

            messagebox.showinfo(
                "Export Successful",
                f"Exported {len(rows)} activity records successfully.",
                parent=self.window
            )

        except Exception as error:
            messagebox.showerror(
                "Export Error",
                str(error),
                parent=self.window
            )
