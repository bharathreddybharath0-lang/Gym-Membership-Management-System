
import tkinter as tk
from tkinter import ttk, messagebox

from database import create_connection
from modules.admin_auth import AdminAuthWindow
from modules.admin_profile import AdminProfileWindow

from modules.members import MembersWindow
from modules.subscriptions import SubscriptionsWindow
from modules.trainers import TrainersWindow
from modules.fitness import FitnessWindow
from modules.reports import ReportsWindow
from modules.activity_log import ActivityLogWindow
from modules.membership_expiry import MembershipExpiryWindow
from modules.payments import PaymentsWindow
from modules.revenue_analytics import RevenueAnalyticsWindow
from modules.attendance import AttendanceWindow
from modules.database_backup import DatabaseBackupWindow
from modules.activity_logger import create_activity_table, set_current_admin, log_activity


# ==========================================
# APPLICATION COLORS
# ==========================================

BG_COLOR = "#F4F6FA"
SIDEBAR_COLOR = "#172554"
ACCENT_COLOR = "#2563EB"
WHITE = "#FFFFFF"
TEXT_COLOR = "#1E293B"


# ==========================================
# MAIN APPLICATION
# ==========================================

class GymManagementApp:

    def __init__(self, root, admin_username='Admin'):

        self.root = root
        self.admin_username = admin_username

        self.root.title("Gym Membership Management System")
        self.root.geometry("1200x780")
        self.root.minsize(1050, 700)
        self.root.configure(bg=BG_COLOR)

        self.create_layout()
        self.create_sidebar()
        self.create_dashboard()

    # ======================================
    # MAIN LAYOUT
    # ======================================

    def create_layout(self):

        self.sidebar = tk.Frame(
            self.root,
            bg=SIDEBAR_COLOR,
            width=220
        )

        self.sidebar.pack(
            side="left",
            fill="y"
        )

        self.sidebar.pack_propagate(False)

        self.main_area = tk.Frame(
            self.root,
            bg=BG_COLOR
        )

        self.main_area.pack(
            side="right",
            fill="both",
            expand=True
        )

    # ======================================
    # SIDEBAR NAVIGATION
    # ======================================

    def create_sidebar(self):
        """Build a vertically scrollable navigation menu."""

        # The bottom actions remain visible while the menu above them scrolls.
        self.sidebar_content = tk.Frame(self.sidebar, bg=SIDEBAR_COLOR)
        self.sidebar_content.pack(fill="both", expand=True)

        menu_canvas = tk.Canvas(
            self.sidebar_content,
            bg=SIDEBAR_COLOR,
            highlightthickness=0,
            borderwidth=0
        )
        menu_scrollbar = ttk.Scrollbar(
            self.sidebar_content,
            orient="vertical",
            command=menu_canvas.yview
        )
        menu_canvas.configure(yscrollcommand=menu_scrollbar.set)

        menu_scrollbar.pack(side="right", fill="y")
        menu_canvas.pack(side="left", fill="both", expand=True)

        # All navigation items are placed inside this frame.
        self.menu_frame = tk.Frame(menu_canvas, bg=SIDEBAR_COLOR)
        self.menu_window = menu_canvas.create_window(
            (0, 0),
            window=self.menu_frame,
            anchor="nw"
        )

        def update_scroll_region(event=None):
            menu_canvas.configure(scrollregion=menu_canvas.bbox("all"))
            menu_canvas.itemconfigure(
                self.menu_window,
                width=menu_canvas.winfo_width()
            )

        self.menu_frame.bind("<Configure>", update_scroll_region)
        menu_canvas.bind("<Configure>", update_scroll_region)

        def scroll_menu(event):
            # Windows mouse wheel: positive delta scrolls upward.
            if event.delta:
                menu_canvas.yview_scroll(
                    int(-event.delta / 120),
                    "units"
                )

        # Bind wheel scrolling to the canvas, menu frame and its buttons.
        menu_canvas.bind("<MouseWheel>", scroll_menu)
        self.menu_frame.bind("<MouseWheel>", scroll_menu)

        tk.Label(
            self.menu_frame,
            text="FITNESS PRO",
            font=("Arial", 20, "bold"),
            bg=SIDEBAR_COLOR,
            fg=WHITE
        ).pack(pady=(35, 10))

        tk.Label(
            self.menu_frame,
            text="GYM MANAGEMENT",
            font=("Arial", 9),
            bg=SIDEBAR_COLOR,
            fg="#94A3B8"
        ).pack(pady=(0, 25))

        menu_items = [
            ("Dashboard", self.create_dashboard),
            ("Members", self.open_members),
            ("Subscriptions", self.open_subscriptions),
            ("Payments", self.open_payments),
            ("Revenue Analytics", self.open_revenue_analytics),
            ("Trainers", self.open_trainers),
            ("Fitness Tracking", self.open_fitness),
            ("Reports", self.open_reports),
            ("Activity Log", self.open_activity_log),
            ("Membership Expiry", self.open_membership_expiry),
            ("Attendance", self.open_attendance),
            ("Database Backup & Restore", self.open_database_backup),
            ("Admin Profile", self.open_admin_profile)
        ]

        for name, command in menu_items:
            button = tk.Button(
                self.menu_frame,
                text="   " + name,
                command=command,
                font=("Arial", 11),
                bg=SIDEBAR_COLOR,
                fg=WHITE,
                activebackground=ACCENT_COLOR,
                activeforeground=WHITE,
                relief="flat",
                anchor="w",
                padx=20,
                pady=13,
                cursor="hand2"
            )
            button.pack(fill="x", padx=10, pady=3)
            button.bind("<MouseWheel>", scroll_menu)

        # Fixed action area: these buttons do not disappear when scrolling.
        bottom_actions = tk.Frame(self.sidebar, bg=SIDEBAR_COLOR)
        bottom_actions.pack(side="bottom", fill="x")

        tk.Button(
            bottom_actions,
            text="   Logout",
            command=self.logout,
            font=("Arial", 11),
            bg="#B45309",
            fg=WHITE,
            activebackground="#D97706",
            activeforeground=WHITE,
            relief="flat",
            anchor="w",
            padx=20,
            pady=11,
            cursor="hand2"
        ).pack(fill="x", padx=10, pady=(3, 5))

        tk.Button(
            bottom_actions,
            text="   Exit Application",
            command=self.exit_application,
            font=("Arial", 11),
            bg="#991B1B",
            fg=WHITE,
            activebackground="#DC2626",
            activeforeground=WHITE,
            relief="flat",
            anchor="w",
            padx=20,
            pady=11,
            cursor="hand2"
        ).pack(fill="x", padx=10, pady=(0, 12))

    # ======================================
    # OPEN MODULES
    # ======================================

    def open_members(self):

        MembersWindow(self.root)

    def open_subscriptions(self):

        SubscriptionsWindow(self.root)

    def open_payments(self):

        PaymentsWindow(self.root)

    def open_revenue_analytics(self):

        RevenueAnalyticsWindow(self.root)

    def open_trainers(self):

        TrainersWindow(self.root)

    def open_fitness(self):

        FitnessWindow(self.root)

    def open_reports(self):

        ReportsWindow(self.root)

    def open_activity_log(self):

        ActivityLogWindow(self.root)

    def open_membership_expiry(self):

        MembershipExpiryWindow(self.root)

    def open_attendance(self):

        AttendanceWindow(self.root)

    def open_database_backup(self):

        DatabaseBackupWindow(self.root)

    def open_admin_profile(self):

        AdminProfileWindow(
            self.root,
            self.admin_username,
            self.update_admin_username
        )

    def update_admin_username(self, new_username):

        self.admin_username = new_username
        self.create_dashboard()

    # ======================================
    # DASHBOARD
    # ======================================

    def create_dashboard(self):

        for widget in self.main_area.winfo_children():
            widget.destroy()

        # Header
        header = tk.Frame(self.main_area, bg=WHITE, height=75)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="Dashboard Overview",
            font=("Arial", 22, "bold"),
            bg=WHITE,
            fg=TEXT_COLOR
        ).pack(side="left", padx=25, pady=18)

        tk.Label(
            header,
            text=f"Welcome, {self.admin_username}",
            font=("Arial", 11),
            bg=WHITE,
            fg="#64748B"
        ).pack(side="right", padx=25)

        content = tk.Frame(self.main_area, bg=BG_COLOR)
        content.pack(fill="both", expand=True, padx=18, pady=14)

        # Statistics cards
        tk.Label(
            content,
            text="Gym Statistics",
            font=("Arial", 15, "bold"),
            bg=BG_COLOR,
            fg=TEXT_COLOR
        ).pack(anchor="w", pady=(0, 7))

        stats = self.get_statistics()

        cards_frame = tk.Frame(content, bg=BG_COLOR)
        cards_frame.pack(fill="x")

        cards = [
            ("Total Members", stats["members"], "#2563EB"),
            ("Active Memberships", stats["active"], "#059669"),
            ("Expiring in 7 Days", stats["expiring"], "#D97706"),
            ("Expiring Today", stats["expiring_today"], "#EA580C"),
            ("Expired Memberships", stats["expired"], "#DC2626"),
            ("Subscription Value", f"Rs. {stats['revenue']:,.2f}", "#7C3AED")
        ]

        for index, (title, value, color) in enumerate(cards):
            card = tk.Frame(
                cards_frame,
                bg=WHITE,
                highlightbackground="#E2E8F0",
                highlightthickness=1
            )
            card.grid(row=0, column=index, padx=5, pady=3, sticky="nsew")
            cards_frame.columnconfigure(index, weight=1)

            tk.Label(
                card,
                text=title,
                font=("Arial", 9),
                bg=WHITE,
                fg="#64748B"
            ).pack(anchor="w", padx=12, pady=(10, 3))

            tk.Label(
                card,
                text=value,
                font=("Arial", 15, "bold"),
                bg=WHITE,
                fg=color
            ).pack(anchor="w", padx=12, pady=(0, 10))

        # Quick actions
        actions_frame = tk.Frame(content, bg=BG_COLOR)
        actions_frame.pack(fill="x", pady=(10, 8))

        tk.Label(
            actions_frame,
            text="Quick Actions",
            font=("Arial", 13, "bold"),
            bg=BG_COLOR,
            fg=TEXT_COLOR
        ).pack(side="left", padx=(0, 12))

        quick_actions = [
            ("Add / Manage Members", self.open_members),
            ("Manage Subscriptions", self.open_subscriptions),
            ("Record Payments", self.open_payments),
            ("View Reports", self.open_reports),
            ("Membership Expiry", self.open_membership_expiry)
        ]

        for label, command in quick_actions:
            tk.Button(
                actions_frame,
                text=label,
                command=command,
                bg=ACCENT_COLOR,
                fg=WHITE,
                activebackground="#1D4ED8",
                activeforeground=WHITE,
                font=("Arial", 9, "bold"),
                relief="flat",
                cursor="hand2",
                padx=10,
                pady=7
            ).pack(side="left", padx=4)

        # Analytics charts
        charts_frame = tk.Frame(content, bg=BG_COLOR)
        charts_frame.pack(fill="x", pady=(0, 9))
        charts_frame.columnconfigure(0, weight=1)
        charts_frame.columnconfigure(1, weight=1)

        status_data, revenue_data = self.get_analytics_data()

        status_card = tk.Frame(
            charts_frame,
            bg=WHITE,
            highlightbackground="#E2E8F0",
            highlightthickness=1
        )
        status_card.grid(row=0, column=0, padx=(0, 5), sticky="nsew")

        revenue_card = tk.Frame(
            charts_frame,
            bg=WHITE,
            highlightbackground="#E2E8F0",
            highlightthickness=1
        )
        revenue_card.grid(row=0, column=1, padx=(5, 0), sticky="nsew")

        status_canvas = tk.Canvas(
            status_card,
            height=165,
            bg=WHITE,
            highlightthickness=0
        )
        status_canvas.pack(fill="both", expand=True, padx=5, pady=4)

        revenue_canvas = tk.Canvas(
            revenue_card,
            height=165,
            bg=WHITE,
            highlightthickness=0
        )
        revenue_canvas.pack(fill="both", expand=True, padx=5, pady=4)

        self.draw_bar_chart(
            status_canvas,
            "Membership Status",
            ["Active", "Expired"],
            status_data,
            "#2563EB"
        )

        self.draw_bar_chart(
            revenue_canvas,
            "Revenue by Plan",
            [item[0] for item in revenue_data],
            [item[1] for item in revenue_data],
            "#9333EA",
            value_prefix="Rs. "
        )

        # Recent memberships
        recent_frame = tk.Frame(content, bg=WHITE)
        recent_frame.pack(fill="both", expand=True, pady=(0, 7))

        tk.Label(
            recent_frame,
            text="Recent Memberships",
            font=("Arial", 13, "bold"),
            bg=WHITE,
            fg=TEXT_COLOR
        ).pack(anchor="w", padx=12, pady=(8, 5))

        columns = (
            "Member ID",
            "Member Name",
            "Plan",
            "Start Date",
            "End Date",
            "Status"
        )

        table_container = tk.Frame(recent_frame, bg=WHITE)
        table_container.pack(fill="both", expand=True, padx=10, pady=(0, 8))

        self.recent_table = ttk.Treeview(
            table_container,
            columns=columns,
            show="headings",
            height=4
        )

        for column in columns:
            self.recent_table.heading(column, text=column)
            self.recent_table.column(column, width=105, anchor="center")

        scrollbar = ttk.Scrollbar(
            table_container,
            orient="vertical",
            command=self.recent_table.yview
        )
        self.recent_table.configure(yscrollcommand=scrollbar.set)

        self.recent_table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.load_recent_memberships()

        # Refresh dashboard
        tk.Button(
            content,
            text="Refresh Dashboard",
            command=self.create_dashboard,
            bg=ACCENT_COLOR,
            fg=WHITE,
            activebackground="#1D4ED8",
            activeforeground=WHITE,
            font=("Arial", 9, "bold"),
            relief="flat",
            padx=13,
            pady=6,
            cursor="hand2"
        ).pack(anchor="e", pady=(2, 0))

    def get_analytics_data(self):

        active_expired = [0, 0]
        revenue_by_plan = []

        conn = create_connection()

        try:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT
                    SUM(CASE WHEN date(end_date) >= date('now') THEN 1 ELSE 0 END),
                    SUM(CASE WHEN date(end_date) < date('now') THEN 1 ELSE 0 END)
                FROM subscriptions
            """)
            result = cursor.fetchone()

            if result:
                active_expired = [
                    int(result[0] or 0),
                    int(result[1] or 0)
                ]

            cursor.execute("""
                SELECT p.plan_name, COALESCE(SUM(p.fee), 0)
                FROM subscriptions s
                JOIN plans p ON s.plan_id = p.plan_id
                GROUP BY p.plan_id, p.plan_name
                ORDER BY SUM(p.fee) DESC
                LIMIT 5
            """)
            revenue_by_plan = [
                (str(row[0]), float(row[1] or 0))
                for row in cursor.fetchall()
            ]

        except Exception as error:
            messagebox.showerror(
                "Analytics Error",
                f"Unable to load dashboard charts:\n{error}",
                parent=self.root
            )

        finally:
            conn.close()

        return active_expired, revenue_by_plan

    def draw_bar_chart(
        self,
        canvas,
        title,
        labels,
        values,
        bar_color,
        value_prefix=""
    ):

        canvas.delete("all")
        canvas.update_idletasks()

        width = max(canvas.winfo_width(), 300)
        height = max(canvas.winfo_height(), 150)

        canvas.create_text(
            width / 2,
            15,
            text=title,
            font=("Arial", 11, "bold"),
            fill=TEXT_COLOR
        )

        left = 38
        right = width - 18
        top = 38
        bottom = height - 32

        canvas.create_line(left, top, left, bottom, fill="#CBD5E1")
        canvas.create_line(left, bottom, right, bottom, fill="#94A3B8")

        if not labels or not values or max(values, default=0) <= 0:
            canvas.create_text(
                width / 2,
                (top + bottom) / 2,
                text="No data available",
                fill="#64748B",
                font=("Arial", 9)
            )
            return

        max_value = max(values)
        chart_height = bottom - top - 12
        slot_width = (right - left) / len(labels)
        bar_width = min(48, slot_width * 0.48)

        for index, (label, value) in enumerate(zip(labels, values)):
            x_center = left + slot_width * (index + 0.5)
            bar_height = (float(value) / max_value) * chart_height
            y_top = bottom - bar_height

            canvas.create_rectangle(
                x_center - bar_width / 2,
                y_top,
                x_center + bar_width / 2,
                bottom,
                fill=bar_color,
                outline=""
            )

            if value_prefix:
                value_text = f"{value_prefix}{value:,.0f}"
            else:
                value_text = str(value)

            canvas.create_text(
                x_center,
                max(top + 8, y_top - 10),
                text=value_text,
                fill=TEXT_COLOR,
                font=("Arial", 8, "bold")
            )

            display_label = str(label)
            if len(display_label) > 12:
                display_label = display_label[:11] + "…"

            canvas.create_text(
                x_center,
                bottom + 14,
                text=display_label,
                fill="#475569",
                font=("Arial", 8)
            )

    # ======================================
    # GET DASHBOARD STATISTICS
    # ======================================

    def get_statistics(self):

        stats = {
            "members": 0,
            "active": 0,
            "expired": 0,
            "expiring": 0,
            "expiring_today": 0,
            "revenue": 0.0
        }

        conn = create_connection()

        try:

            cursor = conn.cursor()

            # Total members

            cursor.execute("""
                SELECT COUNT(*)
                FROM members
            """)

            stats["members"] = cursor.fetchone()[0]

            # Active subscriptions

            cursor.execute("""
                SELECT COUNT(*)
                FROM subscriptions
                WHERE date(end_date) >= date('now')
            """)

            stats["active"] = cursor.fetchone()[0]

            # Expired subscriptions

            cursor.execute("""
                SELECT COUNT(*)
                FROM subscriptions
                WHERE date(end_date) < date('now')
            """)

            stats["expired"] = cursor.fetchone()[0]

            # Memberships expiring from tomorrow through the next 7 days
            cursor.execute("""
                SELECT COUNT(*)
                FROM subscriptions
                WHERE date(end_date) > date('now', 'localtime')
                  AND date(end_date) <= date('now', 'localtime', '+7 days')
            """)
            stats["expiring"] = cursor.fetchone()[0]

            # Memberships expiring today
            cursor.execute("""
                SELECT COUNT(*)
                FROM subscriptions
                WHERE date(end_date) = date('now', 'localtime')
            """)
            stats["expiring_today"] = cursor.fetchone()[0]

            # Subscription plan value

            cursor.execute("""
                SELECT COALESCE(SUM(p.fee), 0)
                FROM subscriptions s
                JOIN plans p
                    ON s.plan_id = p.plan_id
            """)

            stats["revenue"] = float(
                cursor.fetchone()[0] or 0
            )

        except Exception as error:

            messagebox.showerror(
                "Dashboard Error",
                f"Unable to load statistics:\n{error}",
                parent=self.root
            )

        finally:

            conn.close()

        return stats

    # ======================================
    # RECENT MEMBERSHIPS
    # ======================================

    def load_recent_memberships(self):

        conn = create_connection()

        try:

            cursor = conn.cursor()

            cursor.execute("""
                SELECT
                    m.member_id,
                    m.name,
                    p.plan_name,
                    s.start_date,
                    s.end_date,

                    CASE
                        WHEN date(s.end_date) < date('now')
                        THEN 'Expired'
                        ELSE 'Active'
                    END

                FROM subscriptions s

                JOIN members m
                    ON s.member_id = m.member_id

                JOIN plans p
                    ON s.plan_id = p.plan_id

                ORDER BY s.sub_id DESC

                LIMIT 10
            """)

            records = cursor.fetchall()

            for record in records:

                self.recent_table.insert(
                    "",
                    "end",
                    values=record
                )

        except Exception as error:

            messagebox.showerror(
                "Membership Error",
                f"Unable to load memberships:\n{error}",
                parent=self.root
            )

        finally:

            conn.close()

    # ======================================
    # LOGOUT
    # ======================================

    def logout(self):

        confirm = messagebox.askyesno(
            "Logout",
            "Are you sure you want to logout?",
            parent=self.root
        )

        if confirm:
            log_activity("LOGOUT", "Authentication", f"Administrator {self.admin_username} logged out")
            for widget in self.root.winfo_children():
                widget.destroy()

            AdminAuthWindow(self.root, self.open_dashboard_after_login)

    def open_dashboard_after_login(self, username):

        for widget in self.root.winfo_children():
            widget.destroy()

        GymManagementApp(self.root, username)

    # ======================================
    # EXIT APPLICATION
    # ======================================

    def exit_application(self):

        confirm = messagebox.askyesno(
            "Exit Application",
            "Are you sure you want to close the Gym Management System?",
            parent=self.root
        )

        if confirm:
            self.root.destroy()


# ==========================================
# APPLICATION ENTRY POINT
# ==========================================

if __name__ == "__main__":

    root = tk.Tk()
    root.geometry("500x560")
    root.minsize(420, 500)

    def open_dashboard(username):
        create_activity_table()
        set_current_admin(username)
        # Remove the login screen before displaying the main application.
        for widget in root.winfo_children():
            widget.destroy()

        GymManagementApp(root, username)

    AdminAuthWindow(root, open_dashboard)

    root.mainloop()
