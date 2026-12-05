
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import csv
import os
import sqlite3
from datetime import date

from database import create_connection


class ReportsWindow:

    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Gym Reports and Analytics")
        self.window.geometry("1150x720")
        self.window.minsize(950, 600)
        self.window.configure(bg="#F4F6FA")

        self.stat_labels = {}
        self.report_tables = {}
        self.report_data = {}
        self.report_headers = {}

        self.current_report = "Members"

        self.setup_style()
        self.create_interface()
        self.refresh_reports()

    # =========================================
    # DATABASE HELPERS
    # =========================================

    def get_connection(self):
        return create_connection()

    def table_exists(self, conn, table):
        cursor = conn.cursor()
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
            (table,)
        )
        return cursor.fetchone() is not None

    def get_columns(self, conn, table):
        if not self.table_exists(conn, table):
            return []

        cursor = conn.cursor()
        cursor.execute(f'PRAGMA table_info("{table}")')
        return [row[1] for row in cursor.fetchall()]

    def find_column(self, columns, *names):
        lower_columns = {col.lower(): col for col in columns}

        for name in names:
            if name.lower() in lower_columns:
                return lower_columns[name.lower()]

        return None

    def column_expression(self, column, alias=None):
        if column:
            expression = f'"{column}"'
        else:
            expression = "NULL"

        if alias:
            expression += f' AS "{alias}"'

        return expression

    def fetch_query(self, conn, query):
        cursor = conn.cursor()
        cursor.execute(query)
        return cursor.fetchall()

    # =========================================
    # STYLE
    # =========================================

    def setup_style(self):
        style = ttk.Style()

        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Treeview",
            background="white",
            foreground="#172554",
            rowheight=28,
            fieldbackground="white",
            font=("Arial", 9)
        )

        style.configure(
            "Treeview.Heading",
            background="#E8EDF5",
            foreground="#172554",
            font=("Arial", 9, "bold"),
            padding=7
        )

        style.map(
            "Treeview",
            background=[("selected", "#DBEAFE")],
            foreground=[("selected", "#172554")]
        )

        style.configure(
            "TNotebook",
            background="#F4F6FA"
        )

        style.configure(
            "TNotebook.Tab",
            padding=(8, 6),
            font=("Arial", 9)
        )

    # =========================================
    # MAIN INTERFACE
    # =========================================

    def create_interface(self):

        main = tk.Frame(
            self.window,
            bg="#F4F6FA"
        )
        main.pack(fill="both", expand=True, padx=25, pady=15)

        # Header
        header = tk.Frame(main, bg="#F4F6FA")
        header.pack(fill="x", pady=(0, 20))

        tk.Label(
            header,
            text="Reports and Analytics",
            font=("Arial", 23, "bold"),
            fg="#172554",
            bg="#F4F6FA"
        ).pack(side="left")

        tk.Button(
            header,
            text="Refresh Reports",
            command=self.refresh_reports,
            bg="#2563EB",
            fg="white",
            activebackground="#1D4ED8",
            activeforeground="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            cursor="hand2",
            padx=18,
            pady=10
        ).pack(side="right")

        # Statistics
        stats_frame = tk.Frame(main, bg="#F4F6FA")
        stats_frame.pack(fill="x", pady=(0, 25))

        statistics = [
            ("Total Members", "members", "#2563EB"),
            ("Active Plans", "active", "#059669"),
            ("Expired Plans", "expired", "#DC2626"),
            ("Total Revenue", "revenue", "#9333EA")
        ]

        for index, (title, key, color) in enumerate(statistics):

            card = tk.Frame(
                stats_frame,
                bg="white",
                highlightbackground="#DCE3ED",
                highlightthickness=1
            )

            card.grid(
                row=0,
                column=index,
                sticky="nsew",
                padx=5
            )

            stats_frame.columnconfigure(index, weight=1)

            tk.Label(
                card,
                text=title,
                font=("Arial", 10),
                fg="#64748B",
                bg="white"
            ).pack(anchor="w", padx=17, pady=(17, 5))

            value_label = tk.Label(
                card,
                text="0",
                font=("Arial", 19, "bold"),
                fg=color,
                bg="white"
            )

            value_label.pack(anchor="w", padx=17, pady=(0, 17))

            self.stat_labels[key] = value_label

        # Report tabs
        report_frame = tk.Frame(
            main,
            bg="white",
            highlightbackground="#DCE3ED",
            highlightthickness=1
        )
        report_frame.pack(fill="both", expand=True)

        self.notebook = ttk.Notebook(report_frame)
        self.notebook.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        self.create_report_tab(
            "Members",
            ["ID", "Name", "Phone", "Emergency Contact", "Joining Date"],
            [60, 160, 150, 190, 130]
        )

        self.create_report_tab(
            "Subscriptions",
            ["ID", "Member", "Plan", "Start Date", "End Date", "Status"],
            [60, 150, 130, 130, 130, 100]
        )

        self.create_report_tab(
            "Revenue",
            ["Subscription ID", "Member", "Plan", "Start Date", "Fee"],
            [120, 180, 150, 150, 120]
        )

        self.create_report_tab(
            "Fitness",
            ["ID", "Member", "Height", "Weight", "BMI",
             "Workout", "Duration", "Calories", "Date"],
            [55, 120, 75, 75, 75, 130, 85, 85, 110]
        )

        # Bottom buttons
        bottom = tk.Frame(main, bg="#F4F6FA")
        bottom.pack(fill="x", pady=(15, 0))

        tk.Button(
            bottom,
            text="Export Current Report (CSV)",
            command=self.export_csv,
            bg="#059669",
            fg="white",
            activebackground="#047857",
            activeforeground="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            cursor="hand2",
            padx=18,
            pady=10
        ).pack(side="left")

        tk.Button(
            bottom,
            text="Export PDF",
            command=self.export_pdf,
            bg="#2563EB",
            fg="white",
            activebackground="#1D4ED8",
            activeforeground="white",
            font=("Arial", 10, "bold"),
            relief="flat",
            cursor="hand2",
            padx=18,
            pady=10
        ).pack(side="left", padx=10)

        tk.Button(
            bottom,
            text="Close",
            command=self.window.destroy,
            bg="#64748B",
            fg="white",
            activebackground="#475569",
            activeforeground="white",
            font=("Arial", 10),
            relief="flat",
            cursor="hand2",
            padx=22,
            pady=10
        ).pack(side="right")

    # =========================================
    # CREATE REPORT TABS
    # =========================================

    def create_report_tab(self, name, headings, widths):

        frame = tk.Frame(
            self.notebook,
            bg="white"
        )

        self.notebook.add(frame, text=name)

        container = tk.Frame(frame, bg="white")
        container.pack(fill="both", expand=True, padx=5, pady=5)

        tree = ttk.Treeview(
            container,
            columns=headings,
            show="headings"
        )

        for heading, width in zip(headings, widths):
            tree.heading(heading, text=heading)
            tree.column(
                heading,
                width=width,
                minwidth=65,
                anchor="center",
                stretch=True
            )

        vertical_scroll = ttk.Scrollbar(
            container,
            orient="vertical",
            command=tree.yview
        )

        horizontal_scroll = ttk.Scrollbar(
            frame,
            orient="horizontal",
            command=tree.xview
        )

        tree.configure(
            yscrollcommand=vertical_scroll.set,
            xscrollcommand=horizontal_scroll.set
        )

        vertical_scroll.pack(side="right", fill="y")
        tree.pack(side="top", fill="both", expand=True)
        horizontal_scroll.pack(side="bottom", fill="x")

        self.report_tables[name] = tree
        self.report_headers[name] = headings
        self.report_data[name] = []

    # =========================================
    # MEMBERS REPORT
    # =========================================

    def load_members(self, conn):

        columns = self.get_columns(conn, "members")

        if not columns:
            return []

        member_id = self.find_column(columns, "member_id", "id")
        name = self.find_column(columns, "name", "member_name")
        phone = self.find_column(columns, "phone", "mobile")
        emergency = self.find_column(
            columns, "emergency_contact", "emergency_phone"
        )
        join_date = self.find_column(
            columns, "join_date", "joining_date", "date_joined"
        )

        query = f"""
            SELECT
                {self.column_expression(member_id)},
                {self.column_expression(name)},
                {self.column_expression(phone)},
                {self.column_expression(emergency)},
                {self.column_expression(join_date)}
            FROM members
            ORDER BY {f'"{member_id}" DESC' if member_id else 'rowid DESC'}
        """

        return self.fetch_query(conn, query)

    # =========================================
    # SUBSCRIPTION REPORT
    # =========================================

    def load_subscriptions(self, conn):

        sub_columns = self.get_columns(conn, "subscriptions")
        member_columns = self.get_columns(conn, "members")
        plan_columns = self.get_columns(conn, "plans")

        if not sub_columns:
            return []

        sub_id = self.find_column(
            sub_columns, "sub_id", "subscription_id", "id"
        )
        member_id = self.find_column(sub_columns, "member_id")
        plan_id = self.find_column(sub_columns, "plan_id")
        start_date = self.find_column(sub_columns, "start_date")
        end_date = self.find_column(sub_columns, "end_date")
        status = self.find_column(
            sub_columns, "active_status", "status"
        )

        member_pk = self.find_column(
            member_columns, "member_id", "id"
        )
        member_name = self.find_column(
            member_columns, "name", "member_name"
        )

        plan_pk = self.find_column(
            plan_columns, "plan_id", "id"
        )
        plan_name = self.find_column(
            plan_columns, "plan_name", "name"
        )

        member_expression = (
            f'm."{member_name}"'
            if member_id and member_pk and member_name
            else "'Unknown'"
        )

        plan_expression = (
            f'p."{plan_name}"'
            if plan_id and plan_pk and plan_name
            else "'Unknown'"
        )

        joins = ""

        if member_id and member_pk:
            joins += (
                f' LEFT JOIN members m '
                f'ON s."{member_id}" = m."{member_pk}"'
            )

        if plan_id and plan_pk:
            joins += (
                f' LEFT JOIN plans p '
                f'ON s."{plan_id}" = p."{plan_pk}"'
            )

        query = f"""
            SELECT
                {self.column_expression(sub_id, 'id')},
                {member_expression},
                {plan_expression},
                {self.column_expression(start_date)},
                {self.column_expression(end_date)},
                {self.column_expression(status)}
            FROM subscriptions s
            {joins}
            ORDER BY s.rowid DESC
        """

        rows = self.fetch_query(conn, query)
        result = []

        for row in rows:
            end_value = row[4]
            status_value = str(row[5]).strip().lower() if row[5] else ""

            if end_value:
                try:
                    expiry = date.fromisoformat(str(end_value)[:10])
                    current_status = (
                        "Active" if expiry >= date.today() else "Expired"
                    )
                except ValueError:
                    current_status = status_value.capitalize() or "Unknown"
            else:
                current_status = status_value.capitalize() or "Unknown"

            result.append((
                row[0], row[1], row[2],
                row[3], row[4], current_status
            ))

        return result

    # =========================================
    # REVENUE REPORT
    # =========================================

    def load_revenue(self, conn):

        sub_columns = self.get_columns(conn, "subscriptions")
        member_columns = self.get_columns(conn, "members")
        plan_columns = self.get_columns(conn, "plans")

        if not sub_columns:
            return []

        sub_id = self.find_column(
            sub_columns, "sub_id", "subscription_id", "id"
        )
        member_id = self.find_column(sub_columns, "member_id")
        plan_id = self.find_column(sub_columns, "plan_id")
        start_date = self.find_column(sub_columns, "start_date")

        member_pk = self.find_column(
            member_columns, "member_id", "id"
        )
        member_name = self.find_column(
            member_columns, "name", "member_name"
        )

        plan_pk = self.find_column(
            plan_columns, "plan_id", "id"
        )
        plan_name = self.find_column(
            plan_columns, "plan_name", "name"
        )
        fee = self.find_column(
            plan_columns, "fee", "plan_fee", "price"
        )

        if not plan_id or not plan_pk or not fee:
            return []

        member_expression = (
            f'm."{member_name}"'
            if member_id and member_pk and member_name
            else "'Unknown'"
        )

        plan_expression = (
            f'p."{plan_name}"'
            if plan_name
            else "'Unknown'"
        )

        joins = (
            f' LEFT JOIN plans p '
            f'ON s."{plan_id}" = p."{plan_pk}"'
        )

        if member_id and member_pk:
            joins += (
                f' LEFT JOIN members m '
                f'ON s."{member_id}" = m."{member_pk}"'
            )

        query = f"""
            SELECT
                {self.column_expression(sub_id)},
                {member_expression},
                {plan_expression},
                {self.column_expression(start_date)},
                p."{fee}"
            FROM subscriptions s
            {joins}
            ORDER BY s.rowid DESC
        """

        return self.fetch_query(conn, query)

    # =========================================
    # FITNESS REPORT
    # =========================================

    def load_fitness(self, conn):

        columns = self.get_columns(conn, "fitness_logs")
        member_columns = self.get_columns(conn, "members")

        if not columns:
            return []

        log_id = self.find_column(
            columns, "log_id", "fitness_id", "id"
        )
        member_id = self.find_column(columns, "member_id")

        height = self.find_column(columns, "height", "height_cm")
        weight = self.find_column(columns, "weight", "weight_kg")
        bmi = self.find_column(columns, "bmi")
        workout = self.find_column(
            columns, "workout", "workout_type"
        )
        duration = self.find_column(
            columns, "duration", "duration_minutes"
        )
        calories = self.find_column(
            columns, "calories", "calories_burned"
        )
        record_date = self.find_column(
            columns, "date", "record_date"
        )

        member_pk = self.find_column(
            member_columns, "member_id", "id"
        )
        member_name = self.find_column(
            member_columns, "name", "member_name"
        )

        member_expression = (
            f'm."{member_name}"'
            if member_id and member_pk and member_name
            else "'Unknown'"
        )

        joins = ""

        if member_id and member_pk:
            joins = (
                f' LEFT JOIN members m '
                f'ON f."{member_id}" = m."{member_pk}"'
            )

        query = f"""
            SELECT
                {self.column_expression(log_id)},
                {member_expression},
                {self.column_expression(height)},
                {self.column_expression(weight)},
                {self.column_expression(bmi)},
                {self.column_expression(workout)},
                {self.column_expression(duration)},
                {self.column_expression(calories)},
                {self.column_expression(record_date)}
            FROM fitness_logs f
            {joins}
            ORDER BY f.rowid DESC
        """

        return self.fetch_query(conn, query)

    # =========================================
    # UPDATE STATISTICS
    # =========================================

    def load_statistics(self, conn):

        members = self.load_members(conn)
        subscriptions = self.load_subscriptions(conn)
        revenue = self.load_revenue(conn)

        active = sum(
            1 for row in subscriptions
            if str(row[5]).lower() == "active"
        )

        expired = sum(
            1 for row in subscriptions
            if str(row[5]).lower() == "expired"
        )

        total_revenue = sum(
            float(row[4] or 0)
            for row in revenue
        )

        self.stat_labels["members"].config(
            text=str(len(members))
        )

        self.stat_labels["active"].config(
            text=str(active)
        )

        self.stat_labels["expired"].config(
            text=str(expired)
        )

        self.stat_labels["revenue"].config(
            text=f"Rs. {total_revenue:,.2f}"
        )

    # =========================================
    # REFRESH REPORTS
    # =========================================

    def refresh_reports(self):

        try:
            conn = self.get_connection()

            try:
                self.load_statistics(conn)

                reports = {
                    "Members": self.load_members(conn),
                    "Subscriptions": self.load_subscriptions(conn),
                    "Revenue": self.load_revenue(conn),
                    "Fitness": self.load_fitness(conn)
                }

                for name, rows in reports.items():

                    self.report_data[name] = rows

                    tree = self.report_tables[name]

                    tree.delete(*tree.get_children())

                    for row in rows:
                        tree.insert(
                            "",
                            "end",
                            values=[
                                "" if value is None else value
                                for value in row
                            ]
                        )

            finally:
                conn.close()

        except Exception as error:
            messagebox.showerror(
                "Report Error",
                f"Unable to load reports:\n{error}",
                parent=self.window
            )

    # =========================================
    # CURRENT TAB
    # =========================================

    def get_current_report(self):

        selected = self.notebook.select()

        if not selected:
            return None

        return self.notebook.tab(selected, "text")

    # =========================================
    # CSV EXPORT
    # =========================================

    def export_csv(self):

        report_name = self.get_current_report()

        if not report_name:
            return

        rows = self.report_data.get(report_name, [])

        if not rows:
            messagebox.showwarning(
                "No Data",
                "There is no data available to export.",
                parent=self.window
            )
            return

        file_path = filedialog.asksaveasfilename(
            parent=self.window,
            title="Save CSV Report",
            defaultextension=".csv",
            initialfile=f"{report_name}_Report.csv",
            filetypes=[("CSV Files", "*.csv")]
        )

        if not file_path:
            return

        try:
            with open(
                file_path,
                "w",
                newline="",
                encoding="utf-8-sig"
            ) as file:

                writer = csv.writer(file)

                writer.writerow(self.report_headers[report_name])
                writer.writerows(rows)

            messagebox.showinfo(
                "Export Successful",
                f"{report_name} report exported successfully!\n\n"
                f"Location:\n{file_path}",
                parent=self.window
            )

        except Exception as error:
            messagebox.showerror(
                "Export Error",
                str(error),
                parent=self.window
            )

    # =========================================
    # PDF EXPORT
    # =========================================

    def export_pdf(self):

        report_name = self.get_current_report()

        if not report_name:
            return

        rows = self.report_data.get(report_name, [])

        if not rows:
            messagebox.showwarning(
                "No Data",
                "There is no data available to export.",
                parent=self.window
            )
            return

        file_path = filedialog.asksaveasfilename(
            parent=self.window,
            title="Save PDF Report",
            defaultextension=".pdf",
            initialfile=f"{report_name}_Report.pdf",
            filetypes=[("PDF Files", "*.pdf")]
        )

        if not file_path:
            return

        try:
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import A4, landscape
            from reportlab.lib.styles import getSampleStyleSheet
            from reportlab.lib.units import inch
            from reportlab.platypus import (
                SimpleDocTemplate,
                Paragraph,
                Spacer,
                Table,
                TableStyle
            )

            document = SimpleDocTemplate(
                file_path,
                pagesize=landscape(A4),
                rightMargin=30,
                leftMargin=30,
                topMargin=35,
                bottomMargin=35
            )

            styles = getSampleStyleSheet()

            content = []

            content.append(
                Paragraph(
                    f"Gym Fitness Pro - {report_name} Report",
                    styles["Title"]
                )
            )

            content.append(Spacer(1, 0.2 * inch))

            content.append(
                Paragraph(
                    f"Generated on: {date.today().isoformat()}",
                    styles["Normal"]
                )
            )

            content.append(Spacer(1, 0.25 * inch))

            headers = self.report_headers[report_name]

            table_data = [headers]

            for row in rows:
                table_data.append([
                    str(value) if value is not None else ""
                    for value in row
                ])

            table = Table(
                table_data,
                repeatRows=1
            )

            table.setStyle(
                TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0),
                     colors.HexColor("#172554")),

                    ("TEXTCOLOR", (0, 0), (-1, 0),
                     colors.white),

                    ("FONTNAME", (0, 0), (-1, 0),
                     "Helvetica-Bold"),

                    ("FONTSIZE", (0, 0), (-1, -1), 8),

                    ("GRID", (0, 0), (-1, -1), 0.5,
                     colors.HexColor("#CBD5E1")),

                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),

                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),

                    ("ROWBACKGROUNDS", (0, 1), (-1, -1),
                     [colors.white, colors.HexColor("#F1F5F9")]),

                    ("TOPPADDING", (0, 0), (-1, -1), 8),

                    ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                ])
            )

            content.append(table)

            document.build(content)

            messagebox.showinfo(
                "PDF Export Successful",
                f"{report_name} PDF exported successfully!\n\n"
                f"Location:\n{file_path}",
                parent=self.window
            )

        except ImportError:
            messagebox.showerror(
                "Missing Library",
                "ReportLab is not installed.\n\n"
                "Run: python -m pip install reportlab",
                parent=self.window
            )

        except Exception as error:
            messagebox.showerror(
                "PDF Export Error",
                str(error),
                parent=self.window
            )


# =============================================
# OPTIONAL STANDALONE TEST
# =============================================

if __name__ == "__main__":

    root = tk.Tk()
    root.withdraw()

    app = ReportsWindow(root)

    root.mainloop()
