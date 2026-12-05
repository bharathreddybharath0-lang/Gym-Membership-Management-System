import csv
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date, datetime

from database import create_connection
from modules.activity_logger import log_activity


BG_COLOR = "#F4F6FA"
NAVY = "#172554"
BLUE = "#2563EB"
GREEN = "#059669"
RED = "#DC2626"
WHITE = "#FFFFFF"
TEXT = "#1E293B"


class AttendanceWindow:
    """Record and review daily gym member attendance."""

    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Member Attendance Management")
        self.window.geometry("1150x700")
        self.window.minsize(950, 580)
        self.window.configure(bg=BG_COLOR)

        self.member_map = {}
        self.create_attendance_table()
        self.create_interface()
        self.load_members()
        self.load_attendance()
        self.load_summary()

    def create_attendance_table(self):
        conn = create_connection()
        try:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS attendance (
                    attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    member_id INTEGER NOT NULL,
                    attendance_date TEXT NOT NULL,
                    check_in TEXT NOT NULL,
                    check_out TEXT,
                    FOREIGN KEY (member_id) REFERENCES members(member_id),
                    UNIQUE (member_id, attendance_date)
                )
            """)
            conn.commit()
        finally:
            conn.close()

    def create_interface(self):
        header = tk.Frame(self.window, bg=BG_COLOR)
        header.pack(fill="x", padx=25, pady=(20, 8))

        tk.Label(
            header, text="Member Attendance Management",
            font=("Arial", 22, "bold"), bg=BG_COLOR, fg=NAVY
        ).pack(anchor="w")
        tk.Label(
            header, text="Record member check-ins and check-outs and review attendance history.",
            font=("Arial", 10), bg=BG_COLOR, fg="#64748B"
        ).pack(anchor="w", pady=(5, 0))

        cards = tk.Frame(self.window, bg=BG_COLOR)
        cards.pack(fill="x", padx=20, pady=8)
        self.today_count_var = tk.StringVar(value="0")
        self.checked_out_var = tk.StringVar(value="0")
        self.inside_var = tk.StringVar(value="0")
        self.make_stat_card(cards, "Today's Attendance", self.today_count_var, BLUE, 0)
        self.make_stat_card(cards, "Checked Out", self.checked_out_var, GREEN, 1)
        self.make_stat_card(cards, "Currently Inside", self.inside_var, RED, 2)

        entry_box = tk.LabelFrame(
            self.window, text="Record Attendance", bg=WHITE, fg=TEXT,
            font=("Arial", 11, "bold"), padx=15, pady=12
        )
        entry_box.pack(fill="x", padx=25, pady=8)

        tk.Label(entry_box, text="Select Member", bg=WHITE, fg=TEXT,
                 font=("Arial", 10)).grid(row=0, column=0, sticky="w", padx=8, pady=9)
        self.member_var = tk.StringVar()
        self.member_combo = ttk.Combobox(
            entry_box, textvariable=self.member_var, width=35, state="readonly"
        )
        self.member_combo.grid(row=0, column=1, sticky="w", padx=8, pady=9)

        tk.Label(entry_box, text="Date", bg=WHITE, fg=TEXT,
                 font=("Arial", 10)).grid(row=0, column=2, sticky="w", padx=(25, 8), pady=9)
        self.date_var = tk.StringVar(value=date.today().isoformat())
        tk.Entry(entry_box, textvariable=self.date_var, width=16,
                 font=("Arial", 10)).grid(row=0, column=3, sticky="w", padx=8, pady=9)

        tk.Button(
            entry_box, text="Check In", command=self.check_in,
            bg=GREEN, fg=WHITE, activebackground="#047857",
            font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=18, pady=8
        ).grid(row=0, column=4, padx=(25, 8), pady=8)
        tk.Button(
            entry_box, text="Check Out", command=self.check_out,
            bg=BLUE, fg=WHITE, activebackground="#1D4ED8",
            font=("Arial", 10, "bold"), relief="flat", cursor="hand2", padx=18, pady=8
        ).grid(row=0, column=5, padx=8, pady=8)
        tk.Button(
            entry_box, text="Refresh Members", command=self.load_members,
            bg="#64748B", fg=WHITE, relief="flat", cursor="hand2", padx=12, pady=8
        ).grid(row=0, column=6, padx=8, pady=8)

        filter_box = tk.Frame(self.window, bg=BG_COLOR)
        filter_box.pack(fill="x", padx=25, pady=(8, 0))
        tk.Label(filter_box, text="Search", bg=BG_COLOR, fg=TEXT,
                 font=("Arial", 10, "bold")).pack(side="left", padx=(0, 8))
        self.search_var = tk.StringVar()
        search_entry = tk.Entry(filter_box, textvariable=self.search_var, width=25)
        search_entry.pack(side="left", ipady=5)
        search_entry.bind("<KeyRelease>", lambda event: self.load_attendance())

        tk.Label(filter_box, text="Attendance Date (YYYY-MM-DD)", bg=BG_COLOR,
                 fg=TEXT).pack(side="left", padx=(18, 6))
        self.filter_date_var = tk.StringVar(value=date.today().isoformat())
        tk.Entry(filter_box, textvariable=self.filter_date_var, width=14).pack(side="left", ipady=4)
        tk.Button(
            filter_box, text="Apply", command=self.load_attendance,
            bg=BLUE, fg=WHITE, relief="flat", cursor="hand2", padx=14, pady=6
        ).pack(side="left", padx=7)
        tk.Button(
            filter_box, text="All Dates", command=self.show_all_dates,
            bg="#64748B", fg=WHITE, relief="flat", cursor="hand2", padx=14, pady=6
        ).pack(side="left", padx=3)
        tk.Button(
            filter_box, text="Export CSV", command=self.export_csv,
            bg="#7C3AED", fg=WHITE, relief="flat", cursor="hand2", padx=14, pady=6
        ).pack(side="right", padx=3)
        tk.Button(
            filter_box, text="Refresh", command=self.refresh_all,
            bg=GREEN, fg=WHITE, relief="flat", cursor="hand2", padx=14, pady=6
        ).pack(side="right", padx=3)

        table_frame = tk.Frame(self.window, bg=WHITE)
        table_frame.pack(fill="both", expand=True, padx=25, pady=12)
        columns = ("ID", "Member ID", "Member Name", "Date", "Check In", "Check Out", "Status")
        self.table = ttk.Treeview(table_frame, columns=columns, show="headings")
        widths = {"ID": 55, "Member ID": 85, "Member Name": 220,
                  "Date": 130, "Check In": 130, "Check Out": 130, "Status": 120}
        for col in columns:
            self.table.heading(col, text=col)
            self.table.column(col, width=widths[col], anchor="center")
        y_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.table.yview)
        x_scroll = ttk.Scrollbar(table_frame, orient="horizontal", command=self.table.xview)
        self.table.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)
        self.table.pack(side="top", fill="both", expand=True)
        y_scroll.pack(side="right", fill="y")
        x_scroll.pack(side="bottom", fill="x")

        tk.Button(
            self.window, text="Close", command=self.window.destroy,
            bg="#64748B", fg=WHITE, relief="flat", cursor="hand2", width=12, pady=7
        ).pack(anchor="e", padx=25, pady=(0, 15))

    def make_stat_card(self, parent, title, variable, color, column):
        card = tk.Frame(parent, bg=WHITE, highlightbackground="#DCE3ED", highlightthickness=1)
        card.grid(row=0, column=column, padx=5, sticky="nsew")
        parent.columnconfigure(column, weight=1)
        tk.Label(card, text=title, bg=WHITE, fg="#64748B", font=("Arial", 9)).pack(
            anchor="w", padx=15, pady=(10, 3)
        )
        tk.Label(card, textvariable=variable, bg=WHITE, fg=color,
                 font=("Arial", 19, "bold")).pack(anchor="w", padx=15, pady=(0, 10))

    def load_members(self):
        conn = create_connection()
        try:
            rows = conn.execute("""
                SELECT m.member_id, m.name, m.phone
                FROM members m
                WHERE EXISTS (
                    SELECT 1 FROM subscriptions s
                    WHERE s.member_id = m.member_id
                      AND date(s.start_date) <= date('now', 'localtime')
                      AND date(s.end_date) >= date('now', 'localtime')
                )
                ORDER BY m.name COLLATE NOCASE
            """).fetchall()
        except Exception as error:
            messagebox.showerror("Member Loading Error", str(error), parent=self.window)
            rows = []
        finally:
            conn.close()

        self.member_map = {}
        labels = []
        for member_id, name, phone in rows:
            label = f"{member_id} - {name} ({phone})"
            self.member_map[label] = member_id
            labels.append(label)
        self.member_combo["values"] = labels
        if labels and self.member_var.get() not in self.member_map:
            self.member_var.set(labels[0])
        elif not labels:
            self.member_var.set("")

    def get_selected_member_id(self):
        member_id = self.member_map.get(self.member_var.get())
        if not member_id:
            messagebox.showwarning(
                "Select Member", "No active member selected. Add a member and assign an active membership first.",
                parent=self.window
            )
        return member_id

    @staticmethod
    def valid_date(value):
        try:
            datetime.strptime(value, "%Y-%m-%d")
            return True
        except ValueError:
            return False

    def check_in(self):
        member_id = self.get_selected_member_id()
        if not member_id:
            return
        attendance_date = self.date_var.get().strip()
        if not self.valid_date(attendance_date):
            messagebox.showwarning("Invalid Date", "Enter date in YYYY-MM-DD format.", parent=self.window)
            return
        if attendance_date != date.today().isoformat():
            messagebox.showwarning("Check-in Date", "Check-in is allowed only for today's date.", parent=self.window)
            return

        now = datetime.now().strftime("%H:%M:%S")
        conn = create_connection()
        try:
            existing = conn.execute(
                "SELECT attendance_id FROM attendance WHERE member_id = ? AND attendance_date = ?",
                (member_id, attendance_date)
            ).fetchone()
            if existing:
                messagebox.showwarning("Already Checked In", "This member already has an attendance record for today.", parent=self.window)
                return
            conn.execute(
                "INSERT INTO attendance (member_id, attendance_date, check_in) VALUES (?, ?, ?)",
                (member_id, attendance_date, now)
            )
            conn.commit()
        except Exception as error:
            messagebox.showerror("Check-in Error", str(error), parent=self.window)
            return
        finally:
            conn.close()

        log_activity("CHECK_IN", "Attendance", f"Member ID {member_id} checked in at {now}")
        messagebox.showinfo("Check-in Successful", "Member attendance recorded successfully.", parent=self.window)
        self.refresh_all()

    def check_out(self):
        member_id = self.get_selected_member_id()
        if not member_id:
            return
        attendance_date = self.date_var.get().strip()
        if not self.valid_date(attendance_date):
            messagebox.showwarning("Invalid Date", "Enter date in YYYY-MM-DD format.", parent=self.window)
            return
        if attendance_date != date.today().isoformat():
            messagebox.showwarning("Check-out Date", "Check-out is allowed only for today's date.", parent=self.window)
            return

        now = datetime.now().strftime("%H:%M:%S")
        conn = create_connection()
        try:
            row = conn.execute(
                "SELECT attendance_id, check_out FROM attendance WHERE member_id = ? AND attendance_date = ?",
                (member_id, attendance_date)
            ).fetchone()
            if not row:
                messagebox.showwarning("No Check-in", "This member has not checked in today.", parent=self.window)
                return
            if row[1]:
                messagebox.showwarning("Already Checked Out", "This member has already checked out today.", parent=self.window)
                return
            conn.execute("UPDATE attendance SET check_out = ? WHERE attendance_id = ?", (now, row[0]))
            conn.commit()
        except Exception as error:
            messagebox.showerror("Check-out Error", str(error), parent=self.window)
            return
        finally:
            conn.close()

        log_activity("CHECK_OUT", "Attendance", f"Member ID {member_id} checked out at {now}")
        messagebox.showinfo("Check-out Successful", "Member check-out recorded successfully.", parent=self.window)
        self.refresh_all()

    def load_attendance(self):
        for item in self.table.get_children():
            self.table.delete(item)

        search = self.search_var.get().strip()
        filter_date = self.filter_date_var.get().strip()
        params = [f"%{search}%"] * 3
        date_clause = ""
        if filter_date:
            if not self.valid_date(filter_date):
                messagebox.showwarning("Invalid Filter Date", "Use YYYY-MM-DD or click All Dates.", parent=self.window)
                return
            date_clause = "AND a.attendance_date = ?"
            params.append(filter_date)

        conn = create_connection()
        try:
            rows = conn.execute(f"""
                SELECT a.attendance_id, a.member_id, m.name, a.attendance_date,
                       a.check_in, COALESCE(a.check_out, '-'),
                       CASE WHEN a.check_out IS NULL THEN 'Inside Gym' ELSE 'Completed' END
                FROM attendance a
                JOIN members m ON m.member_id = a.member_id
                WHERE (CAST(a.member_id AS TEXT) LIKE ? OR m.name LIKE ? OR m.phone LIKE ?)
                  {date_clause}
                ORDER BY a.attendance_date DESC, a.attendance_id DESC
            """, params).fetchall()
            for row in rows:
                self.table.insert("", "end", values=row)
        except Exception as error:
            messagebox.showerror("Attendance Loading Error", str(error), parent=self.window)
        finally:
            conn.close()

    def show_all_dates(self):
        self.filter_date_var.set("")
        self.load_attendance()

    def load_summary(self):
        today = date.today().isoformat()
        conn = create_connection()
        try:
            total, checked_out = conn.execute("""
                SELECT COUNT(*), SUM(CASE WHEN check_out IS NOT NULL THEN 1 ELSE 0 END)
                FROM attendance WHERE attendance_date = ?
            """, (today,)).fetchone()
            total = total or 0
            checked_out = checked_out or 0
            self.today_count_var.set(str(total))
            self.checked_out_var.set(str(checked_out))
            self.inside_var.set(str(total - checked_out))
        finally:
            conn.close()

    def refresh_all(self):
        self.load_members()
        self.load_attendance()
        self.load_summary()

    def export_csv(self):
        rows = [self.table.item(item, "values") for item in self.table.get_children()]
        if not rows:
            messagebox.showwarning("No Data", "There are no attendance records to export.", parent=self.window)
            return
        path = filedialog.asksaveasfilename(
            parent=self.window, title="Export Attendance", defaultextension=".csv",
            initialfile="Gym_Attendance_Report.csv", filetypes=[("CSV Files", "*.csv")]
        )
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as file:
                writer = csv.writer(file)
                writer.writerow(("Attendance ID", "Member ID", "Member Name", "Date", "Check In", "Check Out", "Status"))
                writer.writerows(rows)
            messagebox.showinfo("Export Successful", "Attendance report exported successfully.", parent=self.window)
        except Exception as error:
            messagebox.showerror("Export Error", str(error), parent=self.window)
