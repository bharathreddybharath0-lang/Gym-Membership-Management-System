
import tkinter as tk
from tkinter import ttk, messagebox

from database import create_connection
from modules.admin_auth import AdminAuthWindow

from modules.members import MembersWindow
from modules.subscriptions import SubscriptionsWindow
from modules.trainers import TrainersWindow
from modules.fitness import FitnessWindow
from modules.reports import ReportsWindow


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
        self.root.geometry("1100x700")
        self.root.minsize(950, 600)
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

        tk.Label(
            self.sidebar,
            text="FITNESS PRO",
            font=("Arial", 20, "bold"),
            bg=SIDEBAR_COLOR,
            fg=WHITE
        ).pack(pady=(35, 10))

        tk.Label(
            self.sidebar,
            text="GYM MANAGEMENT",
            font=("Arial", 9),
            bg=SIDEBAR_COLOR,
            fg="#94A3B8"
        ).pack(pady=(0, 35))

        menu_items = [
            ("Dashboard", self.create_dashboard),
            ("Members", self.open_members),
            ("Subscriptions", self.open_subscriptions),
            ("Trainers", self.open_trainers),
            ("Fitness Tracking", self.open_fitness),
            ("Reports", self.open_reports)
        ]

        for name, command in menu_items:

            button = tk.Button(
                self.sidebar,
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

            button.pack(
                fill="x",
                padx=10,
                pady=3
            )

        tk.Button(
            self.sidebar,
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
            pady=13,
            cursor="hand2"
        ).pack(
            side="bottom",
            fill="x",
            padx=10,
            pady=(3, 8)
        )

        tk.Button(
            self.sidebar,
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
            pady=13,
            cursor="hand2"
        ).pack(
            side="bottom",
            fill="x",
            padx=10,
            pady=20
        )

    # ======================================
    # OPEN MODULES
    # ======================================

    def open_members(self):

        MembersWindow(self.root)

    def open_subscriptions(self):

        SubscriptionsWindow(self.root)

    def open_trainers(self):

        TrainersWindow(self.root)

    def open_fitness(self):

        FitnessWindow(self.root)

    def open_reports(self):

        ReportsWindow(self.root)

    # ======================================
    # DASHBOARD
    # ======================================

    def create_dashboard(self):

        for widget in self.main_area.winfo_children():
            widget.destroy()

        # Header

        header = tk.Frame(
            self.main_area,
            bg=WHITE,
            height=85
        )

        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="Dashboard Overview",
            font=("Arial", 22, "bold"),
            bg=WHITE,
            fg=TEXT_COLOR
        ).pack(
            side="left",
            padx=30,
            pady=20
        )

        tk.Label(
            header,
            text=f"Welcome, {self.admin_username}",
            font=("Arial", 11),
            bg=WHITE,
            fg="#64748B"
        ).pack(
            side="right",
            padx=30
        )

        # Dashboard content

        content = tk.Frame(
            self.main_area,
            bg=BG_COLOR
        )

        content.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=25
        )

        # Statistics heading

        tk.Label(
            content,
            text="Gym Statistics",
            font=("Arial", 16, "bold"),
            bg=BG_COLOR,
            fg=TEXT_COLOR
        ).pack(
            anchor="w",
            pady=(0, 15)
        )

        # Get statistics

        stats = self.get_statistics()

        # Statistics cards

        cards_frame = tk.Frame(
            content,
            bg=BG_COLOR
        )

        cards_frame.pack(fill="x")

        cards = [
            (
                "Total Members",
                stats["members"],
                "#2563EB"
            ),
            (
                "Active Memberships",
                stats["active"],
                "#059669"
            ),
            (
                "Expired Memberships",
                stats["expired"],
                "#DC2626"
            ),
            (
                "Subscription Value",
                f"Rs. {stats['revenue']:,.2f}",
                "#7C3AED"
            )
        ]

        for i, (title, value, color) in enumerate(cards):

            card = tk.Frame(
                cards_frame,
                bg=WHITE,
                highlightbackground="#E2E8F0",
                highlightthickness=1
            )

            card.grid(
                row=0,
                column=i,
                padx=6,
                pady=5,
                sticky="nsew"
            )

            tk.Label(
                card,
                text=title,
                font=("Arial", 10),
                bg=WHITE,
                fg="#64748B"
            ).pack(
                anchor="w",
                padx=15,
                pady=(18, 8)
            )

            tk.Label(
                card,
                text=value,
                font=("Arial", 17, "bold"),
                bg=WHITE,
                fg=color
            ).pack(
                anchor="w",
                padx=15,
                pady=(0, 18)
            )

            cards_frame.columnconfigure(
                i,
                weight=1
            )

        # Recent memberships

        recent_frame = tk.Frame(
            content,
            bg=WHITE
        )

        recent_frame.pack(
            fill="both",
            expand=True,
            pady=22
        )

        tk.Label(
            recent_frame,
            text="Recent Memberships",
            font=("Arial", 15, "bold"),
            bg=WHITE,
            fg=TEXT_COLOR
        ).pack(
            anchor="w",
            padx=20,
            pady=15
        )

        columns = (
            "Member ID",
            "Member Name",
            "Plan",
            "Start Date",
            "End Date",
            "Status"
        )

        table_container = tk.Frame(
            recent_frame,
            bg=WHITE
        )

        table_container.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=(0, 15)
        )

        self.recent_table = ttk.Treeview(
            table_container,
            columns=columns,
            show="headings",
            height=10
        )

        for column in columns:

            self.recent_table.heading(
                column,
                text=column
            )

            self.recent_table.column(
                column,
                width=110,
                anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            table_container,
            orient="vertical",
            command=self.recent_table.yview
        )

        self.recent_table.configure(
            yscrollcommand=scrollbar.set
        )

        self.recent_table.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        self.load_recent_memberships()

        # Dashboard refresh button

        tk.Button(
            content,
            text="Refresh Dashboard",
            command=self.create_dashboard,
            bg=ACCENT_COLOR,
            fg=WHITE,
            font=("Arial", 10, "bold"),
            padx=15,
            pady=7,
            cursor="hand2"
        ).pack(
            anchor="e",
            pady=(5, 0)
        )

    # ======================================
    # GET DASHBOARD STATISTICS
    # ======================================

    def get_statistics(self):

        stats = {
            "members": 0,
            "active": 0,
            "expired": 0,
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
        # Remove the login screen before displaying the main application.
        for widget in root.winfo_children():
            widget.destroy()

        GymManagementApp(root, username)

    AdminAuthWindow(root, open_dashboard)

    root.mainloop()
