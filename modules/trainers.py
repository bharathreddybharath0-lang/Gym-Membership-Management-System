
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date


from database import create_connection
from modules.activity_logger import log_activity


class TrainersWindow:

    def __init__(self, parent):

        self.window = tk.Toplevel(parent)
        self.window.title("Gym Trainer Management")
        self.window.geometry("1050x680")
        self.window.minsize(900, 600)
        self.window.configure(bg="#F4F6FA")

        self.selected_trainer_id = None

        self.create_trainer_table()
        self.create_interface()
        self.load_trainers()

    # Create trainer database table
    def create_trainer_table(self):

        conn = create_connection()

        try:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS trainers (
                    trainer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    phone TEXT NOT NULL,
                    email TEXT,
                    specialization TEXT NOT NULL,
                    salary REAL NOT NULL,
                    join_date TEXT NOT NULL
                )
            """)

            conn.commit()

        finally:
            conn.close()

    # Create interface
    def create_interface(self):

        heading = tk.Label(
            self.window,
            text="Trainer Management",
            font=("Arial", 22, "bold"),
            bg="#F4F6FA",
            fg="#172554"
        )

        heading.pack(
            anchor="w",
            padx=25,
            pady=20
        )

        # Registration form
        form = tk.LabelFrame(
            self.window,
            text="Trainer Registration",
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

        self.name_var = tk.StringVar()
        self.phone_var = tk.StringVar()
        self.email_var = tk.StringVar()
        self.specialization_var = tk.StringVar()
        self.salary_var = tk.StringVar()
        self.join_date_var = tk.StringVar(
            value=date.today().isoformat()
        )

        fields = [
            ("Full Name", self.name_var),
            ("Phone Number", self.phone_var),
            ("Email Address", self.email_var),
            ("Specialization", self.specialization_var),
            ("Monthly Salary", self.salary_var),
            ("Joining Date (YYYY-MM-DD)", self.join_date_var)
        ]

        for i, (label, variable) in enumerate(fields):

            row = i // 2
            col = (i % 2) * 2

            tk.Label(
                form,
                text=label,
                bg="white",
                font=("Arial", 10)
            ).grid(
                row=row,
                column=col,
                sticky="w",
                padx=10,
                pady=10
            )

            if label == "Specialization":

                widget = ttk.Combobox(
                    form,
                    textvariable=variable,
                    values=[
                        "Strength Training",
                        "Cardio",
                        "Yoga",
                        "CrossFit",
                        "Personal Training",
                        "Zumba",
                        "General Fitness"
                    ],
                    state="readonly",
                    width=27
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
                pady=10
            )

        # Buttons
        buttons = tk.Frame(
            form,
            bg="white"
        )

        buttons.grid(
            row=3,
            column=0,
            columnspan=4,
            pady=15
        )

        tk.Button(
            buttons,
            text="Add Trainer",
            command=self.add_trainer,
            bg="#059669",
            fg="white",
            width=14,
            cursor="hand2"
        ).pack(side="left", padx=5)

        tk.Button(
            buttons,
            text="Update",
            command=self.update_trainer,
            bg="#2563EB",
            fg="white",
            width=12,
            cursor="hand2"
        ).pack(side="left", padx=5)

        tk.Button(
            buttons,
            text="Delete",
            command=self.delete_trainer,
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

        # Trainer records
        table_frame = tk.LabelFrame(
            self.window,
            text="Registered Trainers",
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
            "Name",
            "Phone",
            "Email",
            "Specialization",
            "Salary",
            "Joining Date"
        )

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        for column in columns:

            self.table.heading(
                column,
                text=column
            )

            self.table.column(
                column,
                anchor="center",
                width=130
            )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.table.yview
        )

        self.table.configure(
            yscrollcommand=scrollbar.set
        )

        self.table.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        self.table.bind(
            "<<TreeviewSelect>>",
            self.select_trainer
        )

    # Validate form fields
    def validate_fields(self):

        name = self.name_var.get().strip()
        phone = self.phone_var.get().strip()
        email = self.email_var.get().strip()
        specialization = self.specialization_var.get().strip()
        salary = self.salary_var.get().strip()
        join_date = self.join_date_var.get().strip()

        if not all([
            name,
            phone,
            specialization,
            salary,
            join_date
        ]):

            messagebox.showwarning(
                "Validation",
                "Please fill all required fields."
            )
            return None

        if not all(
            character.isalpha() or character.isspace()
            for character in name
        ):

            messagebox.showwarning(
                "Invalid Name",
                "Please enter a valid trainer name."
            )
            return None

        if not phone.isdigit() or len(phone) != 10:

            messagebox.showwarning(
                "Invalid Phone",
                "Phone number must contain 10 digits."
            )
            return None

        if email and (
            "@" not in email or "." not in email.split("@")[-1]
        ):

            messagebox.showwarning(
                "Invalid Email",
                "Please enter a valid email address."
            )
            return None

        try:
            salary_value = float(salary)

            if salary_value <= 0:
                raise ValueError

        except ValueError:

            messagebox.showwarning(
                "Invalid Salary",
                "Enter a valid salary greater than zero."
            )
            return None

        try:
            date.fromisoformat(join_date)

        except ValueError:

            messagebox.showwarning(
                "Invalid Date",
                "Use YYYY-MM-DD date format."
            )
            return None

        return (
            name,
            phone,
            email,
            specialization,
            salary_value,
            join_date
        )

    # Add trainer
    def add_trainer(self):

        data = self.validate_fields()

        if not data:
            return

        conn = create_connection()

        try:

            conn.execute("""
                INSERT INTO trainers
                (
                    name,
                    phone,
                    email,
                    specialization,
                    salary,
                    join_date
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, data)

            conn.commit()

            log_activity("CREATE", "Trainers", f"Added trainer: {data[0]}")

            messagebox.showinfo(
                "Success",
                "Trainer registered successfully!"
            )

            self.clear_fields()
            self.load_trainers()

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:
            conn.close()

    # Display trainer records
    def load_trainers(self):

        for item in self.table.get_children():
            self.table.delete(item)

        conn = create_connection()

        try:

            cursor = conn.cursor()

            cursor.execute("""
                SELECT
                    trainer_id,
                    name,
                    phone,
                    email,
                    specialization,
                    salary,
                    join_date
                FROM trainers
                ORDER BY trainer_id DESC
            """)

            records = cursor.fetchall()

            for record in records:

                self.table.insert(
                    "",
                    "end",
                    values=record
                )

        finally:
            conn.close()

    # Select trainer
    def select_trainer(self, event=None):

        selected = self.table.selection()

        if not selected:
            return

        values = self.table.item(
            selected[0],
            "values"
        )

        self.selected_trainer_id = values[0]

        self.name_var.set(values[1])
        self.phone_var.set(values[2])
        self.email_var.set(values[3] or "")
        self.specialization_var.set(values[4])
        self.salary_var.set(values[5])
        self.join_date_var.set(values[6])

    # Update trainer
    def update_trainer(self):

        if not self.selected_trainer_id:

            messagebox.showwarning(
                "Selection Required",
                "Please select a trainer first."
            )
            return

        data = self.validate_fields()

        if not data:
            return

        conn = create_connection()

        try:

            conn.execute("""
                UPDATE trainers
                SET
                    name = ?,
                    phone = ?,
                    email = ?,
                    specialization = ?,
                    salary = ?,
                    join_date = ?
                WHERE trainer_id = ?
            """, (*data, self.selected_trainer_id))

            conn.commit()

            log_activity("UPDATE", "Trainers", f"Updated trainer ID: {self.selected_trainer_id}")

            messagebox.showinfo(
                "Success",
                "Trainer details updated successfully!"
            )

            self.clear_fields()
            self.load_trainers()

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:
            conn.close()

    # Delete trainer
    def delete_trainer(self):

        if not self.selected_trainer_id:

            messagebox.showwarning(
                "Selection Required",
                "Please select a trainer first."
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this trainer?"
        )

        if not confirm:
            return

        conn = create_connection()

        try:

            conn.execute(
                "DELETE FROM trainers WHERE trainer_id = ?",
                (self.selected_trainer_id,)
            )

            conn.commit()

            log_activity("DELETE", "Trainers", f"Deleted trainer ID: {self.selected_trainer_id}")

            messagebox.showinfo(
                "Success",
                "Trainer deleted successfully!"
            )

            self.clear_fields()
            self.load_trainers()

        except Exception as error:

            messagebox.showerror(
                "Database Error",
                str(error)
            )

        finally:
            conn.close()

    # Clear form
    def clear_fields(self):

        self.selected_trainer_id = None

        self.name_var.set("")
        self.phone_var.set("")
        self.email_var.set("")
        self.specialization_var.set("")
        self.salary_var.set("")
        self.join_date_var.set(date.today().isoformat())

        for item in self.table.selection():
            self.table.selection_remove(item)
