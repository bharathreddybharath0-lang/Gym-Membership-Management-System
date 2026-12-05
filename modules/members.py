
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
import re

from database import create_connection
from modules.activity_logger import log_activity


class MembersWindow:

    def __init__(self, parent):
        self.window = tk.Toplevel(parent)
        self.window.title("Gym Member Management")
        self.window.geometry("1000x650")
        self.window.configure(bg="#F4F6FA")

        self.selected_member_id = None

        self.create_interface()
        self.load_members()

    def create_interface(self):

        heading = tk.Label(
            self.window,
            text="Member Management",
            font=("Arial", 22, "bold"),
            bg="#F4F6FA",
            fg="#172554"
        )
        heading.pack(anchor="w", padx=25, pady=20)

        form = tk.LabelFrame(
            self.window,
            text="Member Registration",
            font=("Arial", 12, "bold"),
            bg="white",
            padx=20,
            pady=15
        )
        form.pack(fill="x", padx=25, pady=10)

        self.name_var = tk.StringVar()
        self.phone_var = tk.StringVar()
        self.emergency_var = tk.StringVar()
        self.date_var = tk.StringVar(
            value=date.today().isoformat()
        )

        fields = [
            ("Full Name", self.name_var),
            ("Phone Number", self.phone_var),
            ("Emergency Contact", self.emergency_var),
            ("Joining Date (YYYY-MM-DD)", self.date_var)
        ]

        for i, (label, variable) in enumerate(fields):
            row = i // 2
            col = (i % 2) * 2

            tk.Label(
                form,
                text=label,
                bg="white",
                font=("Arial", 10)
            ).grid(row=row, column=col, sticky="w",
                   padx=10, pady=10)

            tk.Entry(
                form,
                textvariable=variable,
                font=("Arial", 11),
                width=28
            ).grid(row=row, column=col + 1,
                   padx=10, pady=10)

        buttons = tk.Frame(form, bg="white")
        buttons.grid(row=2, column=0, columnspan=4, pady=15)

        tk.Button(
            buttons, text="Add Member",
            command=self.add_member,
            bg="#059669", fg="white", width=14
        ).pack(side="left", padx=5)

        tk.Button(
            buttons, text="Update",
            command=self.update_member,
            bg="#2563EB", fg="white", width=12
        ).pack(side="left", padx=5)

        tk.Button(
            buttons, text="Delete",
            command=self.delete_member,
            bg="#DC2626", fg="white", width=12
        ).pack(side="left", padx=5)

        tk.Button(
            buttons, text="Clear",
            command=self.clear_fields,
            bg="#64748B", fg="white", width=12
        ).pack(side="left", padx=5)

        table_frame = tk.LabelFrame(
            self.window,
            text="Registered Gym Members",
            font=("Arial", 12, "bold"),
            bg="white",
            padx=10,
            pady=10
        )
        table_frame.pack(
            fill="both", expand=True, padx=25, pady=15
        )

        columns = (
            "ID", "Name", "Phone",
            "Emergency Contact", "Joining Date"
        )

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        for column in columns:
            self.table.heading(column, text=column)
            self.table.column(
                column, anchor="center", width=160
            )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.table.yview
        )

        self.table.configure(yscrollcommand=scrollbar.set)

        self.table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.table.bind(
            "<<TreeviewSelect>>", self.select_member
        )

    def validate_fields(self):

        name = self.name_var.get().strip()
        phone = self.phone_var.get().strip()
        emergency = self.emergency_var.get().strip()
        join_date = self.date_var.get().strip()

        if not name or not phone or not join_date:
            messagebox.showwarning(
                "Validation", "Please fill all required fields."
            )
            return None

        if not re.fullmatch(r"[A-Za-z ]+", name):
            messagebox.showwarning(
                "Invalid Name", "Enter a valid name."
            )
            return None

        if not re.fullmatch(r"\d{10}", phone):
            messagebox.showwarning(
                "Invalid Phone", "Phone must contain 10 digits."
            )
            return None

        if emergency and not re.fullmatch(r"\d{10}", emergency):
            messagebox.showwarning(
                "Invalid Contact",
                "Emergency contact must contain 10 digits."
            )
            return None

        try:
            date.fromisoformat(join_date)
        except ValueError:
            messagebox.showwarning(
                "Invalid Date", "Use YYYY-MM-DD format."
            )
            return None

        return name, phone, emergency, join_date

    def add_member(self):

        data = self.validate_fields()
        if not data:
            return

        conn = create_connection()

        try:
            conn.execute("""
                INSERT INTO members
                (name, phone, emergency_contact, join_date)
                VALUES (?, ?, ?, ?)
            """, data)

            conn.commit()

            log_activity("CREATE", "Members", f"Added member: {data[0]} (Phone: {data[1]})")

            messagebox.showinfo(
                "Success", "Member registered successfully!"
            )

            self.clear_fields()
            self.load_members()

        except Exception as error:
            messagebox.showerror("Database Error", str(error))

        finally:
            conn.close()

    def load_members(self):

        for item in self.table.get_children():
            self.table.delete(item)

        conn = create_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT member_id, name, phone,
                   emergency_contact, join_date
            FROM members ORDER BY member_id DESC
        """)

        for record in cursor.fetchall():
            self.table.insert("", "end", values=record)

        conn.close()

    def select_member(self, event):

        selected = self.table.selection()
        if not selected:
            return

        values = self.table.item(
            selected[0], "values"
        )

        self.selected_member_id = values[0]
        self.name_var.set(values[1])
        self.phone_var.set(values[2])
        self.emergency_var.set(values[3] or "")
        self.date_var.set(values[4])

    def update_member(self):

        if not self.selected_member_id:
            messagebox.showwarning(
                "Selection Required", "Select a member first."
            )
            return

        data = self.validate_fields()
        if not data:
            return

        conn = create_connection()

        try:
            conn.execute("""
                UPDATE members
                SET name=?, phone=?,
                    emergency_contact=?, join_date=?
                WHERE member_id=?
            """, (*data, self.selected_member_id))

            conn.commit()

            log_activity("UPDATE", "Members", f"Updated member ID: {self.selected_member_id}")

            messagebox.showinfo(
                "Success", "Member updated successfully!"
            )

            self.clear_fields()
            self.load_members()

        except Exception as error:
            messagebox.showerror("Database Error", str(error))

        finally:
            conn.close()

    def delete_member(self):

        if not self.selected_member_id:
            messagebox.showwarning(
                "Selection Required", "Select a member first."
            )
            return

        if not messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this member?"
        ):
            return

        conn = create_connection()

        try:
            conn.execute(
                "DELETE FROM members WHERE member_id=?",
                (self.selected_member_id,)
            )

            conn.commit()

            log_activity("DELETE", "Members", f"Deleted member ID: {self.selected_member_id}")

            messagebox.showinfo(
                "Success", "Member deleted successfully!"
            )

            self.clear_fields()
            self.load_members()

        except Exception as error:
            messagebox.showerror(
                "Database Error",
                "Cannot delete this member. Check related records.\n"
                + str(error)
            )

        finally:
            conn.close()

    def clear_fields(self):

        self.selected_member_id = None
        self.name_var.set("")
        self.phone_var.set("")
        self.emergency_var.set("")
        self.date_var.set(date.today().isoformat())

        for item in self.table.selection():
            self.table.selection_remove(item)
