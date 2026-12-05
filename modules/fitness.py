
import csv
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date

from database import create_connection
from modules.activity_logger import log_activity


class FitnessWindow:

    def __init__(self, parent):

        self.window = tk.Toplevel(parent)
        self.window.title("Gym Fitness Tracking")
        self.window.geometry("1100x700")
        self.window.minsize(950, 600)
        self.window.configure(bg="#F4F6FA")

        self.selected_record_id = None
        self.member_map = {}

        self.create_fitness_table()
        self.create_interface()
        self.load_members()
        self.load_records()

    # ---------------------------------
    # CREATE FITNESS DATABASE TABLE
    # ---------------------------------

    def create_fitness_table(self):

        conn = create_connection()

        try:

            conn.execute("""
                CREATE TABLE IF NOT EXISTS fitness_records (

                    record_id INTEGER PRIMARY KEY AUTOINCREMENT,

                    member_id INTEGER NOT NULL,

                    height REAL NOT NULL,

                    weight REAL NOT NULL,

                    bmi REAL NOT NULL,

                    workout TEXT NOT NULL,

                    duration INTEGER NOT NULL,

                    calories INTEGER NOT NULL,

                    record_date TEXT NOT NULL,

                    FOREIGN KEY (member_id)
                    REFERENCES members(member_id)
                )
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS fitness_goals (
                    goal_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    member_id INTEGER NOT NULL UNIQUE,
                    target_weight REAL NOT NULL,
                    target_date TEXT NOT NULL,
                    notes TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (member_id) REFERENCES members(member_id)
                )
            """)

            conn.commit()

        finally:
            conn.close()

    # ---------------------------------
    # CREATE USER INTERFACE
    # ---------------------------------

    def create_interface(self):

        heading = tk.Label(
            self.window,
            text="Fitness Tracking",
            font=("Arial", 22, "bold"),
            bg="#F4F6FA",
            fg="#172554"
        )

        heading.pack(
            anchor="w",
            padx=25,
            pady=20
        )

        # Fitness form

        form = tk.LabelFrame(
            self.window,
            text="Fitness Record Entry",
            font=("Arial", 12, "bold"),
            bg="white",
            padx=20,
            pady=15
        )

        form.pack(
            fill="x",
            padx=25,
            pady=10
        )

        # Form variables

        self.member_var = tk.StringVar()
        self.height_var = tk.StringVar()
        self.weight_var = tk.StringVar()
        self.bmi_var = tk.StringVar()
        self.workout_var = tk.StringVar()
        self.duration_var = tk.StringVar()
        self.calories_var = tk.StringVar()
        self.date_var = tk.StringVar(
            value=date.today().isoformat()
        )

        # Form fields

        fields = [
            ("Select Member", self.member_var),
            ("Height (cm)", self.height_var),
            ("Weight (kg)", self.weight_var),
            ("BMI", self.bmi_var),
            ("Workout Type", self.workout_var),
            ("Duration (minutes)", self.duration_var),
            ("Calories Burned", self.calories_var),
            ("Record Date (YYYY-MM-DD)", self.date_var)
        ]

        self.member_combo = ttk.Combobox(
            form,
            textvariable=self.member_var,
            state="readonly",
            width=27
        )

        self.workout_combo = ttk.Combobox(
            form,
            textvariable=self.workout_var,
            values=[
                "Cardio",
                "Strength Training",
                "Weight Training",
                "Yoga",
                "Cycling",
                "Running",
                "Zumba",
                "Other"
            ],
            state="readonly",
            width=27
        )

        for i, (label, variable) in enumerate(fields):

            row = i // 2
            col = (i % 2) * 2

            tk.Label(
                form,
                text=label,
                font=("Arial", 10),
                bg="white"
            ).grid(
                row=row,
                column=col,
                sticky="w",
                padx=10,
                pady=9
            )

            if label == "Select Member":

                widget = self.member_combo

            elif label == "Workout Type":

                widget = self.workout_combo

            elif label == "BMI":

                widget = tk.Entry(
                    form,
                    textvariable=variable,
                    width=30,
                    state="readonly",
                    font=("Arial", 11)
                )

            else:

                widget = tk.Entry(
                    form,
                    textvariable=variable,
                    width=30,
                    font=("Arial", 11)
                )

            widget.grid(
                row=row,
                column=col + 1,
                padx=10,
                pady=9
            )

        # Automatic BMI calculation

        self.height_var.trace_add(
            "write",
            self.calculate_bmi
        )

        self.weight_var.trace_add(
            "write",
            self.calculate_bmi
        )

        # Buttons

        buttons = tk.Frame(
            form,
            bg="white"
        )

        buttons.grid(
            row=4,
            column=0,
            columnspan=4,
            pady=15
        )

        tk.Button(
            buttons,
            text="Add Record",
            command=self.add_record,
            bg="#059669",
            fg="white",
            width=14,
            cursor="hand2"
        ).pack(side="left", padx=5)

        tk.Button(
            buttons,
            text="Update",
            command=self.update_record,
            bg="#2563EB",
            fg="white",
            width=12,
            cursor="hand2"
        ).pack(side="left", padx=5)

        tk.Button(
            buttons,
            text="Delete",
            command=self.delete_record,
            bg="#DC2626",
            fg="white",
            width=12,
            cursor="hand2"
        ).pack(side="left", padx=5)

        tk.Button(
            buttons,
            text="Clear",
            command=self.clear_fields,
            bg="#64748B",
            fg="white",
            width=12,
            cursor="hand2"
        ).pack(side="left", padx=5)

        tk.Button(
            buttons,
            text="Progress Analytics",
            command=self.open_progress_analytics,
            bg="#7C3AED",
            fg="white",
            width=17,
            cursor="hand2"
        ).pack(side="left", padx=5)

        tk.Button(
            buttons,
            text="Fitness Goals",
            command=self.open_fitness_goals,
            bg="#0F766E",
            fg="white",
            width=13,
            cursor="hand2"
        ).pack(side="left", padx=5)

        # Fitness records table

        table_frame = tk.LabelFrame(
            self.window,
            text="Fitness Progress Records",
            font=("Arial", 12, "bold"),
            bg="white",
            padx=10,
            pady=10
        )

        table_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=15
        )

        columns = (
            "ID",
            "Member",
            "Height",
            "Weight",
            "BMI",
            "Workout",
            "Duration",
            "Calories",
            "Date"
        )

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        widths = {
            "ID": 50,
            "Member": 120,
            "Height": 75,
            "Weight": 75,
            "BMI": 75,
            "Workout": 140,
            "Duration": 90,
            "Calories": 90,
            "Date": 110
        }

        for column in columns:

            self.table.heading(
                column,
                text=column
            )

            self.table.column(
                column,
                width=widths[column],
                anchor="center"
            )

        # Scrollbars

        vertical_scroll = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.table.yview
        )

        horizontal_scroll = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=self.table.xview
        )

        self.table.configure(
            yscrollcommand=vertical_scroll.set,
            xscrollcommand=horizontal_scroll.set
        )

        self.table.pack(
            side="top",
            fill="both",
            expand=True
        )

        horizontal_scroll.pack(
            side="bottom",
            fill="x"
        )

        vertical_scroll.pack(
            side="right",
            fill="y"
        )

        self.table.bind(
            "<<TreeviewSelect>>",
            self.select_record
        )

    # ---------------------------------
    # LOAD REGISTERED MEMBERS
    # ---------------------------------

    def load_members(self):

        conn = create_connection()

        try:

            cursor = conn.cursor()

            cursor.execute("""
                SELECT member_id, name
                FROM members
                ORDER BY name
            """)

            records = cursor.fetchall()

            self.member_map = {
                f"{member_id} - {name}": member_id
                for member_id, name in records
            }

            self.member_combo["values"] = list(
                self.member_map.keys()
            )

            if records:
                self.member_combo.current(0)

        finally:
            conn.close()

    # ---------------------------------
    # AUTOMATIC BMI CALCULATION
    # ---------------------------------

    def calculate_bmi(self, *args):

        try:

            height = float(
                self.height_var.get().strip()
            )

            weight = float(
                self.weight_var.get().strip()
            )

            if height <= 0 or weight <= 0:

                self.bmi_var.set("")
                return

            height_m = height / 100

            bmi = weight / (height_m ** 2)

            self.bmi_var.set(
                f"{bmi:.2f}"
            )

        except (ValueError, ZeroDivisionError):

            self.bmi_var.set("")

    # ---------------------------------
    # VALIDATE FORM INPUT
    # ---------------------------------

    def validate_fields(self):

        member = self.member_var.get().strip()

        height = self.height_var.get().strip()

        weight = self.weight_var.get().strip()

        workout = self.workout_var.get().strip()

        duration = self.duration_var.get().strip()

        calories = self.calories_var.get().strip()

        record_date = self.date_var.get().strip()

        if not all([
            member,
            height,
            weight,
            workout,
            duration,
            calories,
            record_date
        ]):

            messagebox.showwarning(
                "Missing Information",
                "Please fill all required fields."
            )

            return None

        try:

            height_value = float(height)

            weight_value = float(weight)

            duration_value = int(duration)

            calories_value = int(calories)

            # Height validation

            if not 50 <= height_value <= 250:

                raise ValueError(
                    "Height must be between 50 and 250 cm."
                )

            # Weight validation

            if not 10 <= weight_value <= 500:

                raise ValueError(
                    "Weight must be between 10 and 500 kg."
                )

            # Duration validation

            if duration_value <= 0:

                raise ValueError(
                    "Workout duration must be greater than zero."
                )

            # Calories validation

            if calories_value < 0:

                raise ValueError(
                    "Calories cannot be negative."
                )

            # Date validation

            date.fromisoformat(record_date)

        except ValueError as error:

            messagebox.showwarning(
                "Invalid Input",
                str(error) or
                "Enter valid numeric values and YYYY-MM-DD date."
            )

            return None

        # Calculate BMI

        bmi = weight_value / (
            (height_value / 100) ** 2
        )

        member_id = self.member_map.get(member)

        if member_id is None:

            messagebox.showwarning(
                "Member Required",
                "Please select a registered member."
            )

            return None

        return (
            member_id,
            height_value,
            weight_value,
            bmi,
            workout,
            duration_value,
            calories_value,
            record_date
        )

    # ---------------------------------
    # ADD FITNESS RECORD
    # ---------------------------------

    def add_record(self):

        data = self.validate_fields()

        if data is None:
            return

        conn = create_connection()

        try:

            conn.execute("""
                INSERT INTO fitness_records (
                    member_id,
                    height,
                    weight,
                    bmi,
                    workout,
                    duration,
                    calories,
                    record_date
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, data)

            conn.commit()

            log_activity("CREATE", "Fitness", f"Added fitness record for member ID: {data[0]}")

            messagebox.showinfo(
                "Success",
                "Fitness record added successfully!"
            )

            self.clear_fields()

            self.load_records()

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:
            conn.close()

    # ---------------------------------
    # LOAD FITNESS RECORDS
    # ---------------------------------

    def load_records(self):

        for item in self.table.get_children():

            self.table.delete(item)

        conn = create_connection()

        try:

            cursor = conn.cursor()

            cursor.execute("""
                SELECT
                    f.record_id,
                    m.name,
                    f.height,
                    f.weight,
                    f.bmi,
                    f.workout,
                    f.duration,
                    f.calories,
                    f.record_date

                FROM fitness_records f

                JOIN members m
                    ON f.member_id = m.member_id

                ORDER BY f.record_id DESC
            """)

            records = cursor.fetchall()

            for record in records:

                record = list(record)

                # Display BMI with 2 decimal places

                record[4] = f"{float(record[4]):.2f}"

                record[2] = f"{float(record[2]):.1f}"

                record[3] = f"{float(record[3]):.1f}"

                self.table.insert(
                    "",
                    "end",
                    values=record
                )

        finally:
            conn.close()

    # ---------------------------------
    # SELECT FITNESS RECORD
    # ---------------------------------

    def select_record(self, event=None):

        selected = self.table.selection()

        if not selected:
            return

        values = self.table.item(
            selected[0],
            "values"
        )

        self.selected_record_id = values[0]

        conn = create_connection()

        try:

            cursor = conn.cursor()

            cursor.execute("""
                SELECT
                    f.member_id,
                    m.name,
                    f.height,
                    f.weight,
                    f.workout,
                    f.duration,
                    f.calories,
                    f.record_date

                FROM fitness_records f

                JOIN members m
                    ON f.member_id = m.member_id

                WHERE f.record_id = ?
            """, (self.selected_record_id,))

            record = cursor.fetchone()

            if record is None:
                return

            member_id = record[0]

            member_name = record[1]

            member_key = f"{member_id} - {member_name}"

            self.member_var.set(member_key)

            self.height_var.set(str(record[2]))

            self.weight_var.set(str(record[3]))

            self.workout_var.set(record[4])

            self.duration_var.set(str(record[5]))

            self.calories_var.set(str(record[6]))

            self.date_var.set(record[7])

            # Recalculate BMI for selected record

            self.calculate_bmi()

        finally:
            conn.close()

    # ---------------------------------
    # UPDATE FITNESS RECORD
    # ---------------------------------

    def update_record(self):

        if self.selected_record_id is None:

            messagebox.showwarning(
                "Selection Required",
                "Please select a fitness record first."
            )

            return

        data = self.validate_fields()

        if data is None:
            return

        conn = create_connection()

        try:

            conn.execute("""
                UPDATE fitness_records

                SET
                    member_id = ?,
                    height = ?,
                    weight = ?,
                    bmi = ?,
                    workout = ?,
                    duration = ?,
                    calories = ?,
                    record_date = ?

                WHERE record_id = ?
            """, (*data, self.selected_record_id))

            conn.commit()

            log_activity("UPDATE", "Fitness", f"Updated fitness record ID: {self.selected_record_id}")

            messagebox.showinfo(
                "Success",
                "Fitness record updated successfully!"
            )

            self.clear_fields()

            self.load_records()

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:
            conn.close()

    # ---------------------------------
    # DELETE FITNESS RECORD
    # ---------------------------------

    def delete_record(self):

        if self.selected_record_id is None:

            messagebox.showwarning(
                "Selection Required",
                "Please select a fitness record first."
            )

            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this fitness record?"
        )

        if not confirm:
            return

        conn = create_connection()

        try:

            conn.execute("""
                DELETE FROM fitness_records
                WHERE record_id = ?
            """, (self.selected_record_id,))

            conn.commit()

            log_activity("DELETE", "Fitness", f"Deleted fitness record ID: {self.selected_record_id}")

            messagebox.showinfo(
                "Success",
                "Fitness record deleted successfully!"
            )

            self.clear_fields()

            self.load_records()

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:
            conn.close()

    # ---------------------------------
    # CLEAR FORM
    # ---------------------------------

    def clear_fields(self):

        self.selected_record_id = None

        self.height_var.set("")

        self.weight_var.set("")

        self.bmi_var.set("")

        self.workout_var.set("")

        self.duration_var.set("")

        self.calories_var.set("")

        self.date_var.set(
            date.today().isoformat()
        )

        if self.member_combo["values"]:

            self.member_combo.current(0)

        for item in self.table.selection():

            self.table.selection_remove(item)


    # ---------------------------------
    # MEMBER FITNESS PROGRESS ANALYTICS
    # ---------------------------------

    def open_progress_analytics(self):
        window = tk.Toplevel(self.window)
        window.title("Member Fitness Progress Analytics")
        window.geometry("1100x760")
        window.minsize(900, 620)
        window.configure(bg="#F4F6FA")

        tk.Label(
            window,
            text="Member Fitness Progress Analytics",
            font=("Arial", 22, "bold"),
            bg="#F4F6FA",
            fg="#172554"
        ).pack(anchor="w", padx=25, pady=(20, 5))

        tk.Label(
            window,
            text="Review weight changes, BMI history and workout records for each member.",
            font=("Arial", 10),
            bg="#F4F6FA",
            fg="#64748B"
        ).pack(anchor="w", padx=25, pady=(0, 15))

        selector = tk.Frame(window, bg="#F4F6FA")
        selector.pack(fill="x", padx=25, pady=5)

        tk.Label(
            selector, text="Select Member:", bg="#F4F6FA",
            font=("Arial", 10, "bold")
        ).pack(side="left", padx=(0, 10))

        member_var = tk.StringVar()
        member_combo = ttk.Combobox(
            selector, textvariable=member_var,
            state="readonly", width=35
        )
        member_combo.pack(side="left")

        summary = tk.Frame(window, bg="#F4F6FA")
        summary.pack(fill="x", padx=20, pady=10)

        summary_labels = {}
        summary_items = [
            ("Starting Weight", "start"),
            ("Latest Weight", "latest"),
            ("Weight Change", "change"),
            ("Latest BMI", "bmi"),
            ("Fitness Records", "records")
        ]

        for title, key in summary_items:
            card = tk.Frame(
                summary, bg="white",
                highlightbackground="#DCE3ED",
                highlightthickness=1
            )
            card.pack(side="left", fill="both", expand=True, padx=5, ipady=10)
            tk.Label(
                card, text=title, bg="white", fg="#64748B",
                font=("Arial", 9)
            ).pack(anchor="w", padx=12, pady=(8, 3))
            value_label = tk.Label(
                card, text="—", bg="white", fg="#2563EB",
                font=("Arial", 17, "bold")
            )
            value_label.pack(anchor="w", padx=12, pady=(0, 8))
            summary_labels[key] = value_label

        chart_frame = tk.LabelFrame(
            window, text="Weight Progress (kg)",
            font=("Arial", 11, "bold"), bg="white",
            padx=10, pady=10
        )
        chart_frame.pack(fill="both", expand=True, padx=25, pady=10)

        chart = tk.Canvas(
            chart_frame, height=230, bg="white",
            highlightthickness=0
        )
        chart.pack(fill="both", expand=True)

        history_frame = tk.LabelFrame(
            window, text="Fitness History",
            font=("Arial", 11, "bold"), bg="white",
            padx=8, pady=8
        )
        history_frame.pack(fill="both", expand=True, padx=25, pady=(0, 10))

        columns = ("Date", "Height", "Weight", "BMI", "Workout", "Duration", "Calories")
        history = ttk.Treeview(
            history_frame, columns=columns, show="headings", height=7
        )
        widths = {
            "Date": 120, "Height": 90, "Weight": 90, "BMI": 80,
            "Workout": 180, "Duration": 110, "Calories": 100
        }
        for column in columns:
            history.heading(column, text=column)
            history.column(column, width=widths[column], anchor="center")
        history.pack(fill="both", expand=True, side="left")

        history_scroll = ttk.Scrollbar(
            history_frame, orient="vertical", command=history.yview
        )
        history.configure(yscrollcommand=history_scroll.set)
        history_scroll.pack(side="right", fill="y")

        def draw_chart(records):
            chart.delete("all")
            width = max(chart.winfo_width(), 500)
            height = max(chart.winfo_height(), 210)
            left, right, top, bottom = 55, width - 25, 20, height - 40

            if not records:
                chart.create_text(
                    width / 2, height / 2,
                    text="No fitness records available for this member.",
                    fill="#64748B", font=("Arial", 11)
                )
                return

            weights = [float(row[2]) for row in records]
            low = min(weights) - 2
            high = max(weights) + 2
            if high <= low:
                high = low + 4

            chart.create_line(left, top, left, bottom, fill="#94A3B8")
            chart.create_line(left, bottom, right, bottom, fill="#94A3B8")

            for step in range(5):
                value = low + (high - low) * step / 4
                y = bottom - (bottom - top) * step / 4
                chart.create_line(left, y, right, y, fill="#E2E8F0")
                chart.create_text(
                    left - 8, y, text=f"{value:.1f}",
                    anchor="e", fill="#64748B", font=("Arial", 8)
                )

            points = []
            count = len(records)
            for index, row in enumerate(records):
                x = left + (right - left) * (index / max(count - 1, 1))
                y = bottom - ((float(row[2]) - low) / (high - low)) * (bottom - top)
                points.extend([x, y])

            if len(points) >= 4:
                chart.create_line(
                    *points, fill="#2563EB", width=3,
                    smooth=False
                )

            for index, row in enumerate(records):
                x = left + (right - left) * (index / max(count - 1, 1))
                y = bottom - ((float(row[2]) - low) / (high - low)) * (bottom - top)
                chart.create_oval(
                    x - 4, y - 4, x + 4, y + 4,
                    fill="#059669", outline="white"
                )
                if count <= 8 or index in (0, count - 1):
                    chart.create_text(
                        x, bottom + 16, text=str(row[0])[5:],
                        fill="#64748B", font=("Arial", 8)
                    )

        current_records = []

        def load_member_progress(event=None):
            nonlocal current_records
            for item in history.get_children():
                history.delete(item)
            chart.delete("all")

            member_key = member_var.get()
            member_id = self.member_map.get(member_key)
            if member_id is None:
                for label in summary_labels.values():
                    label.config(text="—")
                draw_chart([])
                current_records = []
                return

            conn = create_connection()
            try:
                rows = conn.execute("""
                    SELECT record_date, height, weight, bmi,
                           workout, duration, calories
                    FROM fitness_records
                    WHERE member_id = ?
                    ORDER BY record_date ASC, record_id ASC
                """, (member_id,)).fetchall()

                goal = conn.execute("""
                    SELECT target_weight, target_date
                    FROM fitness_goals
                    WHERE member_id = ?
                """, (member_id,)).fetchone()
            finally:
                conn.close()

            current_records = rows
            if rows:
                first_weight = float(rows[0][2])
                latest_weight = float(rows[-1][2])
                change = latest_weight - first_weight
                summary_labels["start"].config(text=f"{first_weight:.1f} kg")
                summary_labels["latest"].config(text=f"{latest_weight:.1f} kg")
                summary_labels["change"].config(
                    text=f"{change:+.1f} kg",
                    fg="#059669" if change < 0 else "#2563EB"
                )
                summary_labels["bmi"].config(text=f"{float(rows[-1][3]):.2f}")
                summary_labels["records"].config(text=str(len(rows)))
            else:
                for label in summary_labels.values():
                    label.config(text="0" if label is summary_labels["records"] else "—")

            if goal:
                goal_text = f" | Goal: {float(goal[0]):.1f} kg by {goal[1]}"
            else:
                goal_text = ""

            for row in reversed(rows):
                history.insert(
                    "", "end",
                    values=(
                        row[0], f"{float(row[1]):.1f}",
                        f"{float(row[2]):.1f}", f"{float(row[3]):.2f}",
                        row[4], row[5], row[6]
                    )
                )

            draw_chart(rows)
            if goal_text:
                window.title(f"Fitness Progress Analytics{goal_text}")

        member_combo["values"] = list(self.member_map.keys())
        if self.member_combo["values"]:
            member_combo.current(0)
            load_member_progress()
        else:
            draw_chart([])

        member_combo.bind("<<ComboboxSelected>>", load_member_progress)

        actions = tk.Frame(window, bg="#F4F6FA")
        actions.pack(fill="x", padx=25, pady=(0, 15))

        def export_progress():
            if not current_records:
                messagebox.showwarning(
                    "No Data", "There are no fitness records to export.",
                    parent=window
                )
                return

            path = filedialog.asksaveasfilename(
                parent=window,
                title="Export Fitness Progress",
                defaultextension=".csv",
                initialfile="Fitness_Progress_Report.csv",
                filetypes=[("CSV Files", "*.csv")]
            )
            if not path:
                return

            try:
                with open(path, "w", newline="", encoding="utf-8-sig") as file:
                    writer = csv.writer(file)
                    writer.writerow(columns)
                    writer.writerows(current_records)
                messagebox.showinfo(
                    "Export Successful",
                    "Fitness progress report exported successfully.",
                    parent=window
                )
                log_activity(
                    "EXPORT", "Fitness",
                    f"Exported fitness progress for {member_var.get()}"
                )
            except Exception as error:
                messagebox.showerror("Export Error", str(error), parent=window)

        tk.Button(
            actions, text="Export Progress CSV",
            command=export_progress, bg="#7C3AED",
            fg="white", width=18, cursor="hand2"
        ).pack(side="right")

        tk.Button(
            actions, text="Refresh",
            command=load_member_progress, bg="#059669",
            fg="white", width=12, cursor="hand2"
        ).pack(side="right", padx=8)

    # ---------------------------------
    # FITNESS GOALS MANAGEMENT
    # ---------------------------------

    def open_fitness_goals(self):
        window = tk.Toplevel(self.window)
        window.title("Member Fitness Goals")
        window.geometry("850x560")
        window.minsize(700, 450)
        window.configure(bg="#F4F6FA")

        tk.Label(
            window, text="Member Fitness Goals",
            font=("Arial", 22, "bold"),
            bg="#F4F6FA", fg="#172554"
        ).pack(anchor="w", padx=25, pady=(20, 5))

        tk.Label(
            window,
            text="Set and update a target weight and target date for each member.",
            font=("Arial", 10), bg="#F4F6FA", fg="#64748B"
        ).pack(anchor="w", padx=25, pady=(0, 15))

        form = tk.LabelFrame(
            window, text="Set Fitness Goal",
            font=("Arial", 11, "bold"), bg="white",
            padx=18, pady=15
        )
        form.pack(fill="x", padx=25, pady=10)

        member_var = tk.StringVar()
        target_weight_var = tk.StringVar()
        target_date_var = tk.StringVar(value=date.today().isoformat())
        notes_var = tk.StringVar()

        tk.Label(form, text="Member", bg="white").grid(
            row=0, column=0, sticky="w", padx=8, pady=8
        )
        member_combo = ttk.Combobox(
            form, textvariable=member_var,
            values=list(self.member_map.keys()),
            state="readonly", width=28
        )
        member_combo.grid(row=0, column=1, padx=8, pady=8)

        tk.Label(form, text="Target Weight (kg)", bg="white").grid(
            row=0, column=2, sticky="w", padx=8, pady=8
        )
        tk.Entry(form, textvariable=target_weight_var, width=18).grid(
            row=0, column=3, padx=8, pady=8
        )

        tk.Label(form, text="Target Date (YYYY-MM-DD)", bg="white").grid(
            row=1, column=0, sticky="w", padx=8, pady=8
        )
        tk.Entry(form, textvariable=target_date_var, width=30).grid(
            row=1, column=1, padx=8, pady=8
        )

        tk.Label(form, text="Notes", bg="white").grid(
            row=1, column=2, sticky="w", padx=8, pady=8
        )
        tk.Entry(form, textvariable=notes_var, width=25).grid(
            row=1, column=3, padx=8, pady=8
        )

        columns = ("Member", "Target Weight", "Target Date", "Notes")
        table = ttk.Treeview(window, columns=columns, show="headings", height=10)
        for column, width in zip(columns, (220, 140, 150, 300)):
            table.heading(column, text=column)
            table.column(column, width=width, anchor="center")
        table.pack(fill="both", expand=True, padx=25, pady=12)

        def load_goals():
            for item in table.get_children():
                table.delete(item)
            conn = create_connection()
            try:
                rows = conn.execute("""
                    SELECT m.member_id, m.name, g.target_weight,
                           g.target_date, COALESCE(g.notes, '')
                    FROM fitness_goals g
                    JOIN members m ON m.member_id = g.member_id
                    ORDER BY m.name
                """).fetchall()
            finally:
                conn.close()
            for row in rows:
                table.insert("", "end", iid=str(row[0]), values=(
                    row[1], f"{float(row[2]):.1f} kg", row[3], row[4]
                ))

        def save_goal():
            member_id = self.member_map.get(member_var.get())
            if member_id is None:
                messagebox.showwarning(
                    "Member Required", "Please select a member.", parent=window
                )
                return
            try:
                target_weight = float(target_weight_var.get().strip())
                if not 10 <= target_weight <= 500:
                    raise ValueError("Target weight must be between 10 and 500 kg.")
                target_date = date.fromisoformat(target_date_var.get().strip())
                if target_date < date.today():
                    raise ValueError("Target date cannot be in the past.")
            except ValueError as error:
                messagebox.showwarning(
                    "Invalid Goal", str(error), parent=window
                )
                return

            conn = create_connection()
            try:
                conn.execute("""
                    INSERT INTO fitness_goals
                        (member_id, target_weight, target_date, notes)
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT(member_id) DO UPDATE SET
                        target_weight = excluded.target_weight,
                        target_date = excluded.target_date,
                        notes = excluded.notes
                """, (
                    member_id, target_weight,
                    target_date.isoformat(), notes_var.get().strip()
                ))
                conn.commit()
            except Exception as error:
                messagebox.showerror(
                    "Database Error", str(error), parent=window
                )
                return
            finally:
                conn.close()

            log_activity(
                "SAVE", "Fitness Goals",
                f"Saved fitness goal for member ID: {member_id}"
            )
            messagebox.showinfo(
                "Success", "Fitness goal saved successfully.", parent=window
            )
            load_goals()

        def select_goal(event=None):
            selected = table.selection()
            if not selected:
                return
            member_id = int(selected[0])
            conn = create_connection()
            try:
                row = conn.execute("""
                    SELECT target_weight, target_date, COALESCE(notes, '')
                    FROM fitness_goals WHERE member_id = ?
                """, (member_id,)).fetchone()
            finally:
                conn.close()
            if row:
                member_var.set(
                    next((key for key, value in self.member_map.items()
                          if value == member_id), "")
                )
                target_weight_var.set(str(row[0]))
                target_date_var.set(row[1])
                notes_var.set(row[2])

        def delete_goal():
            selected = table.selection()
            if not selected:
                messagebox.showwarning(
                    "Selection Required", "Select a goal to delete.", parent=window
                )
                return
            member_id = int(selected[0])
            if not messagebox.askyesno(
                "Confirm Delete", "Delete the selected fitness goal?", parent=window
            ):
                return
            conn = create_connection()
            try:
                conn.execute(
                    "DELETE FROM fitness_goals WHERE member_id = ?",
                    (member_id,)
                )
                conn.commit()
            finally:
                conn.close()
            log_activity(
                "DELETE", "Fitness Goals",
                f"Deleted fitness goal for member ID: {member_id}"
            )
            load_goals()

        table.bind("<<TreeviewSelect>>", select_goal)

        buttons = tk.Frame(window, bg="#F4F6FA")
        buttons.pack(fill="x", padx=25, pady=(0, 15))

        tk.Button(
            buttons, text="Save / Update Goal",
            command=save_goal, bg="#059669", fg="white",
            width=18, cursor="hand2"
        ).pack(side="left", padx=4)

        tk.Button(
            buttons, text="Delete Selected Goal",
            command=delete_goal, bg="#DC2626", fg="white",
            width=18, cursor="hand2"
        ).pack(side="left", padx=4)

        tk.Button(
            buttons, text="Refresh",
            command=load_goals, bg="#2563EB", fg="white",
            width=12, cursor="hand2"
        ).pack(side="right")

        if member_combo["values"]:
            member_combo.current(0)
        load_goals()

