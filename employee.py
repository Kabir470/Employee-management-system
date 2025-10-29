from logging import *
from math import trunc
from tkinter.ttk import Treeview

from customtkinter import *
from PIL import Image
from tkinter import ttk, Button
from tkinter import Toplevel
from tkcalendar import DateEntry
import mysql.connector as mysql
import datetime
import re
from tkinter import messagebox



# FUNCTION: Function to auto-fill the selected employee's details into the form


#notice window
def open_notice_window():
    notice_window = Toplevel(window)
    notice_window.geometry("600x400")
    notice_window.title("Notice Management")
    notice_window.configure(background='#161C30')

    # Title and Description Labels and Entries
    title_label = CTkLabel(notice_window, text="Notice Title", font=("arial", 18, "bold"), text_color='white')
    title_label.grid(row=0, column=0, pady=20)

    title_entry = CTkEntry(notice_window, font=("arial", 15, "bold"))
    title_entry.grid(row=0, column=1, pady=20)

    description_label = CTkLabel(notice_window, text="Notice Description", font=("arial", 18, "bold"), text_color='white')
    description_label.grid(row=1, column=0, pady=20)

    description_entry = CTkEntry(notice_window, font=("arial", 15, "bold"))
    description_entry.grid(row=1, column=1, pady=20)

    notice_date_label = CTkLabel(notice_window, text="Notice Date", font=("arial", 18, "bold"), text_color='white')
    notice_date_label.grid(row=2, column=0, pady=20)

    notice_date_entry = DateEntry(notice_window, width=20, font=("arial", 15, "bold"), date_pattern='yyyy-mm-dd')
    notice_date_entry.grid(row=2, column=1, pady=20)

    # Add Notice Button
    def add_notice():
        title = title_entry.get()
        description = description_entry.get()
        notice_date = notice_date_entry.get()

        if not title or not description or not notice_date:
            messagebox.showerror("Input Error", "Please fill all fields.")
            return

        db = connect_to_db()
        if db is None:
            return

        cursor = db.cursor()
        try:
            query = "INSERT INTO notices (title, description, notice_date) VALUES (%s, %s, %s)"
            cursor.execute(query, (title, description, notice_date))
            db.commit()
            messagebox.showinfo("Success", "Notice added successfully!")
            load_notices()
        except mysql.Error as e:
            messagebox.showerror("Database Error", f"Error adding notice: {e}")
        finally:
            db.close()

    add_button = CTkButton(notice_window, text="Add Notice", font=("arial", 15, "bold"), command=add_notice)
    add_button.grid(row=3, column=1, pady=20)

    # Display Notices in a Treeview
    notice_tree = ttk.Treeview(notice_window, height=10)
    notice_tree.grid(row=4, column=0, columnspan=2, padx=20, pady=20)
    notice_tree["columns"] = ("ID", "Title", "Description", "Date")
    notice_tree.heading("ID", text="ID")
    notice_tree.heading("Title", text="Title")
    notice_tree.heading("Description", text="Description")
    notice_tree.heading("Date", text="Date")
    notice_tree.config(show="headings")

    notice_tree.column("ID", width=50)
    notice_tree.column("Title", width=150)
    notice_tree.column("Description", width=200)
    notice_tree.column("Date", width=100)

    # Load Notices into the Treeview
    def load_notices():
        db = connect_to_db()
        if db is None:
            return
        cursor = db.cursor()
        try:
            cursor.execute("SELECT * FROM notices")
            notices = cursor.fetchall()

            # Clear the treeview before inserting new data
            for row in notice_tree.get_children():
                notice_tree.delete(row)

            for row in notices:
                notice_tree.insert("", "end", values=row)

        except mysql.Error as e:
            messagebox.showerror("Database Error", f"Error loading notices: {e}")
        finally:
            db.close()

    load_notices()

    def update_notice():
        selected_item = notice_tree.selection()
        if not selected_item:
            messagebox.showerror("Selection Error", "Please select a notice to update.")
            return

        notice_id = notice_tree.item(selected_item)["values"][0]
        title = title_entry.get()
        description = description_entry.get()
        notice_date = notice_date_entry.get()

        if not title or not description or not notice_date:
            messagebox.showerror("Input Error", "Please fill all fields.")
            return

        db = connect_to_db()
        if db is None:
            return

        cursor = db.cursor()
        try:
            query = """UPDATE notices SET title = %s, description = %s, notice_date = %s 
                       WHERE id = %s"""
            cursor.execute(query, (title, description, notice_date, notice_id))
            db.commit()
            messagebox.showinfo("Success", "Notice updated successfully!")
            load_notices()
        except mysql.Error as e:
            messagebox.showerror("Database Error", f"Error updating notice: {e}")
        finally:
            db.close()
    def delete_notice():
        selected_item = notice_tree.selection()
        if not selected_item:
            messagebox.showerror("Selection Error", "Please select a notice to delete.")
            return

        notice_id = notice_tree.item(selected_item)["values"][0]

        confirm = messagebox.askyesno("Confirm Deletion", f"Are you sure you want to delete notice with ID {notice_id}?")
        if not confirm:
            return

        db = connect_to_db()
        if db is None:
            return

        cursor = db.cursor()
        try:
            cursor.execute("DELETE FROM notices WHERE id = %s", (notice_id,))
            db.commit()
            messagebox.showinfo("Success", "Notice deleted successfully!")
            load_notices()
        except mysql.Error as e:
            messagebox.showerror("Database Error", f"Error deleting notice: {e}")
        finally:
            db.close()
    update_button = CTkButton(notice_window, text="Update Notice", font=("arial", 15, "bold"), command=update_notice)
    update_button.grid(row=5, column=0, pady=20)

    delete_button = CTkButton(notice_window, text="Delete Notice", font=("arial", 15, "bold"), command=delete_notice)
    delete_button.grid(row=5, column=1, pady=20)

#payroll system window


import mysql.connector as mysql
import datetime
from tkinter import messagebox
from customtkinter import CTkLabel, CTkEntry, CTkButton, CTkComboBox
from PIL import Image
from customtkinter import CTkImage

def load_payroll(month, payroll_tree):
    db = connect_to_db()
    if db is None:
        messagebox.showerror("Database Error", "Failed to connect to the database.")
        return

    cursor = db.cursor()
    try:
        # Fetch payroll details for the selected month
        cursor.execute("""
            SELECT e.id, e.name, e.salary, p.bonus, p.deductions, p.total_salary 
            FROM employees e 
            LEFT JOIN payroll p ON e.id = p.employee_id AND p.month = %s
        """, (month,))
        employees = cursor.fetchall()

        # Clear the treeview before inserting new data
        for row in payroll_tree.get_children():
            payroll_tree.delete(row)

        # Insert payroll data for the selected month
        for row in employees:
            payroll_tree.insert("", "end", values=row)

    except mysql.connector.Error as e:
        messagebox.showerror("Database Error", f"Error loading payroll: {e}")
    finally:
        db.close()

# Function to update payroll for a specific employee
def update_payroll(payroll_tree, bonus_entry, deductions_entry, month_combobox):
    selected_item = payroll_tree.selection()
    if not selected_item:
        messagebox.showerror("Selection Error", "Please select an employee to update payroll.")
        return

    employee_id = payroll_tree.item(selected_item)["values"][0]
    bonus = bonus_entry.get()
    deductions = deductions_entry.get()

    if not bonus or not deductions:
        messagebox.showerror("Input Error", "Please fill all fields.")
        return

    try:
        bonus = float(bonus)  # Convert bonus to float
        deductions = float(deductions)  # Convert deductions to float
    except ValueError:
        messagebox.showerror("Input Error", "Bonus and Deductions must be numeric values.")
        return

    # Get the salary of the selected employee from the treeview
    salary = payroll_tree.item(selected_item)["values"][2]

    try:
        salary = float(salary)  # Convert salary to float
    except ValueError:
        messagebox.showerror("Input Error", "Salary must be a numeric value.")
        return

    # Calculate the total salary after applying bonus and deductions
    total_salary = salary + bonus - deductions

    month = month_combobox.get()  # Get selected month for payroll

    # Insert or update payroll data in the database
    db = connect_to_db()
    if db is None:
        return

    cursor = db.cursor()
    try:
        # Check if payroll data already exists for the selected month and employee
        cursor.execute("""
            SELECT * FROM payroll WHERE employee_id = %s AND month = %s
        """, (employee_id, month))
        existing_payroll = cursor.fetchone()

        if existing_payroll:
            # Update the existing payroll entry
            query = """UPDATE payroll SET bonus = %s, deductions = %s, total_salary = %s 
                       WHERE employee_id = %s AND month = %s"""
            cursor.execute(query, (bonus, deductions, total_salary, employee_id, month))
        else:
            # Insert a new payroll entry
            query = """INSERT INTO payroll (employee_id, month, salary, bonus, deductions, total_salary)
                       VALUES (%s, %s, %s, %s, %s, %s)"""
            cursor.execute(query, (employee_id, month, salary, bonus, deductions, total_salary))

        db.commit()
        messagebox.showinfo("Success", "Payroll updated successfully!")
        load_payroll(month, payroll_tree)  # Reload payroll data

    except mysql.connector.Error as e:
        messagebox.showerror("Database Error", f"Error updating payroll: {e}")
    finally:
        db.close()

# Function to create the payroll window
def open_payroll_window():
    payroll_window = Toplevel(window)
    payroll_window.geometry("900x600")
    payroll_window.title("Payroll Management")
    payroll_window.configure(background='#161C30')

    # Label for Month Selection
    month_label = CTkLabel(payroll_window, text="Select Month", font=("arial", 18, "bold"), text_color='white')
    month_label.grid(row=0, column=0, pady=20)

    # Month options dropdown
    month_option = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
    month_combobox = CTkComboBox(payroll_window, values=month_option, state='normal', font=("arial", 15, "bold"))
    month_combobox.grid(row=0, column=1, pady=20)
    month_combobox.set(datetime.datetime.now().strftime('%B'))  # Set the default month to the current month

    # Treeview for displaying employee payroll details
    payroll_tree = ttk.Treeview(payroll_window, height=10)
    payroll_tree.grid(row=2, column=0, columnspan=4, padx=20, pady=20)
    payroll_tree["columns"] = ("Employee ID", "Name", "Salary", "Bonus", "Deductions", "Total Salary")
    payroll_tree.heading("Employee ID", text="Employee ID")
    payroll_tree.heading("Name", text="Name")
    payroll_tree.heading("Salary", text="Salary")
    payroll_tree.heading("Bonus", text="Bonus")
    payroll_tree.heading("Deductions", text="Deductions")
    payroll_tree.heading("Total Salary", text="Total Salary")
    payroll_tree.config(show="headings")

    payroll_tree.column("Employee ID", width=100)
    payroll_tree.column("Name", width=200)
    payroll_tree.column("Salary", width=100)
    payroll_tree.column("Bonus", width=100)
    payroll_tree.column("Deductions", width=100)
    payroll_tree.column("Total Salary", width=150)

    # Load payroll data for the selected month
    def load_payroll_button_action():
        load_payroll(month_combobox.get(), payroll_tree)

    load_button = CTkButton(payroll_window, text="Load Payroll", font=("arial", 15, "bold"), command=load_payroll_button_action)
    load_button.grid(row=1, column=2, pady=20)

    # Input fields for bonus and deductions
    bonus_label = CTkLabel(payroll_window, text="Bonus", font=("arial", 15, "bold"), text_color='white')
    bonus_label.grid(row=3, column=0, pady=10, padx=10, sticky="W")
    bonus_entry = CTkEntry(payroll_window, font=("arial", 15, "bold"))
    bonus_entry.grid(row=3, column=1, pady=10, padx=10)

    deductions_label = CTkLabel(payroll_window, text="Deductions", font=("arial", 15, "bold"), text_color='white')
    deductions_label.grid(row=4, column=0, pady=10, padx=10, sticky="W")
    deductions_entry = CTkEntry(payroll_window, font=("arial", 15, "bold"))
    deductions_entry.grid(row=4, column=1, pady=10, padx=10)

    # Update payroll button
    update_button = CTkButton(payroll_window, text="Update Payroll", font=("arial", 15, "bold"),
                              command=lambda: update_payroll(payroll_tree, bonus_entry, deductions_entry, month_combobox))
    update_button.grid(row=5, column=1, pady=20)


def open_attendance_window():
    attendance_window = Toplevel(window)
    attendance_window.geometry('1000x600')
    attendance_window.title("Mark Employee Attendance")
    attendance_window.configure(background='#161C30')

    # Treeview for Attendance
    tree_attendance = Treeview(attendance_window)
    tree_attendance.pack(fill='both', expand=True)

    tree_attendance['columns'] = ('Id', 'Name', 'Role', 'Attendance', 'Date')
    tree_attendance.heading('Id', text='Id')
    tree_attendance.heading('Name', text='Name')
    tree_attendance.heading('Role', text='Role')
    tree_attendance.heading('Attendance', text='Attendance')
    tree_attendance.heading('Date', text='Date')

    tree_attendance.column('Id', width=100)
    tree_attendance.column('Name', width=200)
    tree_attendance.column('Role', width=200)
    tree_attendance.column('Attendance', width=150)
    tree_attendance.column('Date', width=150)

    # Load employees into Treeview
    db = connect_to_db()
    if db is None:
        return
    cursor = db.cursor()
    try:
        cursor.execute("SELECT id, name, role FROM employees")
        employees = cursor.fetchall()

        # Default to 'Absent' and current date for new entries
        for employee in employees:
            tree_attendance.insert('', 'end', values=employee + ('Absent', str(datetime.date.today())))
    except mysql.Error as e:
        messagebox.showerror("Database Error", f"Error fetching employees: {e}")
    finally:
        db.close()

    # Attendance Selection ComboBox
    def add_attendance_combobox(event):
        selected_item = tree_attendance.selection()
        if selected_item:
            # ComboBox for Attendance
            attendance_options = ['Present', 'Absent', 'Late Entry']
            combo = ttk.Combobox(attendance_window, values=attendance_options, width=15, font=('arial', 12, 'bold'))

            # Set current value or default to 'Absent'
            current_value = tree_attendance.item(selected_item)['values'][3]
            combo.set(current_value)

            # Place ComboBox dynamically
            combo.place(x=400, y=400)

            def on_combobox_select(event):
                # Update attendance status in Treeview
                tree_attendance.item(selected_item, values=(
                    tree_attendance.item(selected_item)['values'][0],  # ID
                    tree_attendance.item(selected_item)['values'][1],  # Name
                    tree_attendance.item(selected_item)['values'][2],  # Role
                    combo.get(),                                       # Attendance
                    str(date_entry.get_date())                        # Date
                ))
                combo.destroy()  # Destroy ComboBox after selection

            combo.bind("<<ComboboxSelected>>", on_combobox_select)

    tree_attendance.bind('<Double-1>', add_attendance_combobox)

    # Date Entry for Attendance Date
    date_label = CTkLabel(attendance_window, text="Select Date:", font=('arial', 15, 'bold'), text_color='white')
    date_label.pack(pady=10)
    date_entry = DateEntry(attendance_window, date_pattern='yyyy-mm-dd', font=('arial', 15, 'bold'))
    date_entry.set_date(datetime.date.today())
    date_entry.pack(pady=10)

    # Save Attendance to the Database
    def save_attendance():
        for item in tree_attendance.get_children():
            employee_id = tree_attendance.item(item)['values'][0]
            attendance = tree_attendance.item(item)['values'][3]
            date = str(date_entry.get_date())

            db = connect_to_db()
            if db is None:
                return
            cursor = db.cursor()
            try:
                query = """INSERT INTO attendance (employee_id, date, attendance_status)
                           VALUES (%s, %s, %s)
                           ON DUPLICATE KEY UPDATE attendance_status = %s"""
                cursor.execute(query, (employee_id, date, attendance, attendance))
                db.commit()
            except mysql.Error as e:
                messagebox.showerror("Database Error", f"Error saving attendance: {e}")
            finally:
                db.close()

        messagebox.showinfo("Success", "Attendance marked successfully.")

    save_button = CTkButton(attendance_window, text="Save Attendance", font=('arial', 15, 'bold'), command=save_attendance)
    save_button.pack(pady=10)

# FUNCTION: Add Mark Attendance Button to Main Window
def mark_attendance_button():
    open_attendance_window()


def open_task_window():
    # Create a new window for task management
    task_window = Toplevel(window)
    task_window.geometry("1500x1000")
    task_window.title("Task Management")
    task_window.configure(background="#161C30")

    # Treeview for task data
    task_tree = ttk.Treeview(task_window, height=13)
    task_tree.grid(row=0, column=0, columnspan=4, padx=280, pady=10)
    task_tree["columns"] = ("Task ID", "Employee ID", "Name", "Task", "Status", "Due Date")
    task_tree.heading("Task ID", text="Task ID")
    task_tree.heading("Employee ID", text="Employee ID")
    task_tree.heading("Name", text="Name")
    task_tree.heading("Task", text="Task")
    task_tree.heading("Status", text="Status")
    task_tree.heading("Due Date", text="Due Date")
    task_tree.config(show="headings")

    task_tree.column("Task ID", width=150)
    task_tree.column("Employee ID", width=160)
    task_tree.column("Name", width=150)
    task_tree.column("Task", width=250)
    task_tree.column("Status", width=150)
    task_tree.column("Due Date", width=150)

    # Load tasks from the database
    def load_tasks():
        db = connect_to_db()
        if db is None:
            return
        cursor = db.cursor()
        try:
            cursor.execute("""
                SELECT t.task_id, t.employee_id, e.name, t.task_description, t.status, t.due_date
                FROM tasks t
                JOIN employees e ON t.employee_id = e.id
            """)
            tasks = cursor.fetchall()

            # Clear existing rows
            for item in task_tree.get_children():
                task_tree.delete(item)

            for row in tasks:
                task_tree.insert("", "end", values=row)
        except mysql.Error as e:
            messagebox.showerror("Database Error", f"Error loading tasks: {e}")
        finally:
            db.close()

    load_tasks()

    # Add a new task
    def add_task():
        employee_id = employee_id_entry.get()
        task_description = task_entry.get()
        status = status_box.get()
        due_date = due_date_entry.get()

        if not employee_id.isdigit():
            messagebox.showerror("Input Error", "Employee ID must be a number.")
            return

        if not task_description.strip() or not status.strip() or not due_date.strip():
            messagebox.showerror("Input Error", "All fields must be filled.")
            return

        db = connect_to_db()
        if db is None:
            return

        cursor = db.cursor()
        try:
            query = """
                INSERT INTO tasks (employee_id, task_description, status, due_date)
                VALUES (%s, %s, %s, %s)
            """
            cursor.execute(query, (employee_id, task_description, status, due_date))
            db.commit()
            messagebox.showinfo("Success", "Task added successfully!")
            load_tasks()
        except mysql.Error as e:
            messagebox.showerror("Database Error", f"Error adding task: {e}")
        finally:
            db.close()

    # Update an existing task
    def update_task():
        selected_item = task_tree.selection()
        if not selected_item:
            messagebox.showerror("Selection Error", "Please select a task to update.")
            return

        task_id = task_tree.item(selected_item)["values"][0]
        task_description = task_entry.get()
        status = status_box.get()
        due_date = due_date_entry.get()

        if not task_description.strip() or not status.strip() or not due_date.strip():
            messagebox.showerror("Input Error", "All fields must be filled.")
            return

        db = connect_to_db()
        if db is None:
            return

        cursor = db.cursor()
        try:
            query = """
                UPDATE tasks
                SET task_description=%s, status=%s, due_date=%s
                WHERE task_id=%s
            """
            cursor.execute(query, (task_description, status, due_date, task_id))
            db.commit()
            messagebox.showinfo("Success", "Task updated successfully!")
            load_tasks()
        except mysql.Error as e:
            messagebox.showerror("Database Error", f"Error updating task: {e}")
        finally:
            db.close()

    # Task input fields
    employee_id_label = CTkLabel(task_window, text="Employee ID", font=("arial", 15, "bold"), text_color="white")
    employee_id_label.grid(row=1, column=0, pady=10, padx=10, sticky="W")
    employee_id_entry = CTkEntry(task_window, font=("arial", 15, "bold"))
    employee_id_entry.grid(row=1, column=1, pady=10, padx=10)

    task_label = CTkLabel(task_window, text="Task", font=("arial", 15, "bold"), text_color="white")
    task_label.grid(row=2, column=0, pady=10, padx=10, sticky="W")
    task_entry = CTkEntry(task_window, font=("arial", 15, "bold"), width=300)
    task_entry.grid(row=2, column=1, pady=10, padx=10)

    status_label = CTkLabel(task_window, text="Status", font=("arial", 15, "bold"), text_color="white")
    status_label.grid(row=3, column=0, pady=10, padx=10, sticky="W")
    status_box = CTkComboBox(task_window, values=["Pending", "In Progress", "Completed"], font=("arial", 15, "bold"))
    status_box.grid(row=3, column=1, pady=10, padx=10)

    due_date_label = CTkLabel(task_window, text="Due Date (YYYY-MM-DD)", font=("arial", 15, "bold"), text_color="white")
    due_date_label.grid(row=4, column=0, pady=10, padx=10, sticky="W")

    # Use the tkcalendar DateEntry for due date selection
    due_date_entry = DateEntry(task_window, width=15, font=("arial", 15, "bold"), date_pattern="yyyy-mm-dd")
    due_date_entry.grid(row=4, column=1, pady=10, padx=10)

    add_task_button = CTkButton(task_window, text="Add Task", command=add_task)
    add_task_button.grid(row=5, column=0, pady=10, padx=10)

    update_task_button = CTkButton(task_window, text="Update Task", command=update_task)
    update_task_button.grid(row=5, column=1, pady=10, padx=10)


def open_performance_window():
    # Create a new window for employee performance
    performance_window = Toplevel(window)
    performance_window.geometry("800x600")
    performance_window.title("Employee Performance")
    performance_window.configure(background="#161C30")

    # Treeview for performance data
    performance_tree = ttk.Treeview(performance_window, height=13)
    performance_tree.grid(row=0, column=0, columnspan=4, padx=10, pady=10)
    performance_tree["columns"] = ("Id", "Name", "Performance", "Rating")
    performance_tree.heading("Id", text="Id")
    performance_tree.heading("Name", text="Name")
    performance_tree.heading("Performance", text="Performance")
    performance_tree.heading("Rating", text="Rating")
    performance_tree.config(show="headings")

    performance_tree.column("Id", width=100)
    performance_tree.column("Name", width=200)
    performance_tree.column("Performance", width=300)
    performance_tree.column("Rating", width=100)

    # Load performance data
    def load_performance_data():
        db = connect_to_db()
        if db is None:
            return
        cursor = db.cursor()
        try:
            cursor.execute("""
                SELECT e.id, e.name, COALESCE(p.performance, 'No Data'), COALESCE(p.rating, 'No Data')
                FROM employees e
                LEFT JOIN performance p ON e.id = p.employee_id
            """)
            performance_data = cursor.fetchall()

            # Clear existing data in the Treeview
            for item in performance_tree.get_children():
                performance_tree.delete(item)

            for row in performance_data:
                performance_tree.insert("", "end", values=row)
        except mysql.Error as e:
            messagebox.showerror("Database Error", f"Error loading performance data: {e}")
        finally:
            db.close()

    load_performance_data()

    # Add Performance
    def add_performance():
        selected_item = performance_tree.selection()
        if not selected_item:
            messagebox.showerror("Selection Error", "Please select an employee.")
            return

        employee_id = performance_tree.item(selected_item)["values"][0]
        performance = performance_entry.get()
        rating = rating_box.get()

        if not performance.strip():
            messagebox.showerror("Input Error", "Performance field cannot be empty.")
            return

        if not rating.isdigit() or int(rating) < 1 or int(rating) > 5:
            messagebox.showerror("Input Error", "Rating must be a number between 1 and 5.")
            return

        db = connect_to_db()
        if db is None:
            return

        cursor = db.cursor()
        try:
            query = """
                INSERT INTO performance (employee_id, performance, rating)
                VALUES (%s, %s, %s)
                ON DUPLICATE KEY UPDATE performance=%s, rating=%s
            """
            cursor.execute(query, (employee_id, performance, rating, performance, rating))
            db.commit()
            messagebox.showinfo("Success", "Performance data saved successfully!")
            load_performance_data()
        except mysql.Error as e:
            messagebox.showerror("Database Error", f"Error saving performance data: {e}")
        finally:
            db.close()

    # Add fields for performance entry
    performance_label = CTkLabel(performance_window, text="Performance", font=("arial", 15, "bold"), text_color='white')
    performance_label.grid(row=1, column=0, pady=10, padx=10, sticky="W")
    performance_entry = CTkEntry(performance_window, font=("arial", 15, "bold"))
    performance_entry.grid(row=1, column=1, pady=10, padx=10)

    rating_label = CTkLabel(performance_window, text="Rating (1-5)", font=("arial", 15, "bold"), text_color='white')
    rating_label.grid(row=1, column=2, pady=10, padx=10, sticky="W")
    rating_box = CTkComboBox(performance_window, values=["1", "2", "3", "4", "5"], font=("arial", 15, "bold"))
    rating_box.grid(row=1, column=3, pady=10, padx=10)

    save_button = CTkButton(performance_window, text="Save Performance", command=add_performance, font=("arial", 15, "bold"))
    save_button.grid(row=2, column=0, columnspan=4, pady=10)



def showall():
    db = connect_to_db()
    if db is None:
        return

    cursor = db.cursor()
    try:
        cursor.execute("SELECT * FROM employees")
        employees = cursor.fetchall()

        for employee in employees:
            tree.insert('', 'end', values=employee)
    except mysql.Error as e:
        messagebox.showerror("Database Error", f"Error fetching employees: {e}")
    finally:
        db.close()



def search_employee():
    search_value = searchEntry.get()
    search_field = searchBox.get()

    if not search_value:
        messagebox.showerror('Error', 'Enter value to search')
        return

    if search_field == 'Search By':
        messagebox.showerror('Error', 'Please select a search option')
        return

    # Mapping for each search option to column names in the database
    search_columns = {
        'Id': 'id',
        'Name': 'name',
        'Phone': 'phone',
        'Role': 'role',
        'Gender': 'gender',
        'Salary': 'salary'
    }

    # Check if the selected search field is valid
    if search_field not in search_columns:
        messagebox.showerror('Error', 'Invalid search field selected')
        return

    db = connect_to_db()
    if db is None:
        return

    cursor = db.cursor()
    try:
        column = search_columns[search_field]
        query = f"SELECT * FROM employees WHERE {column} LIKE %s"
        cursor.execute(query, ('%' + search_value + '%',))  # Using % for partial matching
        employees = cursor.fetchall()

        # Clear existing rows in Treeview
        for row in tree.get_children():
            tree.delete(row)

        # Insert the search results into the Treeview
        if employees:
            for employee in employees:
                tree.insert('', 'end', values=employee)
        else:
            messagebox.showinfo("No Results", f"No employees found for {search_field} '{search_value}'.")

    except mysql.Error as e:
        messagebox.showerror("Database Error", f"Error searching for employees: {e}")
    finally:
        db.close()

def selection(event):
    selected_item = tree.selection()
    if selected_item:
        row = tree.item(selected_item)['values']
        # Set the values in the entry fields based on the selected row
        NameEntry.delete(0, 'end')
        NameEntry.insert(0, row[1])  # Name is in column 1
        phoneEntry.delete(0, 'end')
        phoneEntry.insert(0, row[2])  # Phone is in column 2
        roleBox.set(row[3])  # Role is in column 3
        genderBox.set(row[4])  # Gender is in column 4
        salaryEntry.delete(0, 'end')
        salaryEntry.insert(0, row[5])  # Salary is in column 5

# FUNCTION: Connect to the database
import mysql.connector
from mysql.connector import Error
from tkinter import messagebox

import mysql.connector
from mysql.connector import Error
from tkinter import messagebox


def connect_to_db():
    """
    Connects to the `notice_board` database and ensures necessary tables exist.

    Returns:
        db: A connection object to the `notice_board` database.
    """
    try:
        # Connect to MySQL server
        db = mysql.connector.connect(
            host="localhost",  # Replace with your host
            user="root",  # Replace with your username
            password="02140731",  # Replace with your password
            port=3306  # Replace with your port, default is 3306
        )
        cursor = db.cursor()

        # Ensure the database exists
        cursor.execute("CREATE DATABASE IF NOT EXISTS notice_board")
        cursor.execute("USE notice_board")

        # Create `employees` table if it doesn't exist
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS employees (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                phone VARCHAR(15) NOT NULL UNIQUE,
                role VARCHAR(100) NOT NULL,
                gender ENUM('Male', 'Female', 'Other') NOT NULL,
                salary DECIMAL(10, 2) NOT NULL
            )
        """)

        # Create `attendance` table if it doesn't exist
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                id INT AUTO_INCREMENT PRIMARY KEY,
                employee_id INT NOT NULL,
                date DATE NOT NULL,
                attendance_status ENUM('Present', 'Absent', 'Late Entry') NOT NULL,
                UNIQUE(employee_id, date),
                FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE CASCADE
            )
        """)
        # Include this in the connect_to_db() function
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS performance (
                id INT AUTO_INCREMENT PRIMARY KEY,
                employee_id INT NOT NULL,
                performance TEXT NOT NULL,
                rating INT NOT NULL CHECK (rating BETWEEN 1 AND 5),
                UNIQUE(employee_id),
                FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE CASCADE
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                task_id INT AUTO_INCREMENT PRIMARY KEY,
                employee_id INT NOT NULL,
                task_description TEXT NOT NULL,
                status ENUM('Pending', 'In Progress', 'Completed') NOT NULL,
                due_date DATE NOT NULL,
                FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE CASCADE
            )
        """)
        cursor.execute("""
                    CREATE TABLE IF NOT EXISTS payroll (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        employee_id INT,
                        month VARCHAR(20),
                        salary DECIMAL(10, 2),
                        bonus DECIMAL(10, 2),
                        deductions DECIMAL(10, 2),
                        total_salary DECIMAL(10, 2),
                        FOREIGN KEY (employee_id) REFERENCES employees(id)
                    )
                """)

        db.commit()
        return db

    except Error as e:
        messagebox.showerror("Database Error", f"Error connecting to or initializing the database: {e}")
        return None


# FUNCTION: Get the next available Employee ID (sequential)
def get_next_employee_id():
    """
    Retrieves the next available employee ID from the `employees` table.
    Returns:
        int: The next employee ID.
    """
    db = connect_to_db()
    if db is None:
        return None

    cursor = db.cursor()
    try:
        cursor.execute("SELECT MAX(id) FROM employees")
        max_id = cursor.fetchone()[0]
        return max_id + 1 if max_id is not None else 1
    except mysql.Error as e:
        messagebox.showerror("Database Error", f"Error fetching next employee ID: {e}")
        return None
    finally:
        db.close()


# FUNCTION: Fetch and show all employees in the Treeview
def show_all_employees():
    db = connect_to_db()
    if db is None:
        return
    cursor = db.cursor()
    try:
        cursor.execute("SELECT * FROM employees")
        employees = cursor.fetchall()

        # Clear the existing rows in the Treeview
        for row in tree.get_children():
            tree.delete(row)

        # Insert all employees into the Treeview
        for employee in employees:
            tree.insert('', 'end', values=employee)

    except mysql.Error as e:
        messagebox.showerror("Database Error", f"Error fetching all employees: {e}")
    finally:
        db.close()

# FUNCTION: Add Employee to the database
# FUNCTION: Add Employee to the database with exact duplicate check

def add_employee():
    name = NameEntry.get()
    phone = phoneEntry.get()
    role = roleBox.get()
    gender = genderBox.get()
    salary = salaryEntry.get()

    # Validate if all fields are filled
    if not name or not phone or not role or not gender or not salary:
        messagebox.showerror("Input Error", "Please fill all fields.")
        return

    # Validate name (should only contain alphabetic characters and spaces)
    if not re.match(r"^[A-Za-z\s]+$", name):  # Use raw string here
        messagebox.showerror("Name Error", "Name can only contain alphabets and spaces.")
        return

    # Validate phone number (should start with '0' and be exactly 11 digits long)
    if not re.match(r"^0\d{10}$", phone):  # 11 digits, starting with '0'
        messagebox.showerror("Phone Error", "Phone number must start with '0' and be 11 digits long.")
        return

    # Validate salary (should be a valid number)
    if not salary.replace(".", "", 1).isdigit() or float(salary) <= 0:
        messagebox.showerror("Salary Error", "Salary should be a valid positive number.")
        return

    # Check if an employee with the same name, phone, role, gender, and salary already exists
    db = connect_to_db()
    if db is None:
        return

    cursor = db.cursor()
    try:
        # Check for an exact duplicate employee in the database
        query = """SELECT * FROM employees 
                   WHERE name = %s AND phone = %s AND role = %s AND gender = %s AND salary = %s"""
        cursor.execute(query, (name, phone, role, gender, salary))
        existing_employee = cursor.fetchone()

        if existing_employee:
            messagebox.showerror("Duplicate Employee", "This employee already exists in the system.")
            return

        # Generate next employee ID
        emp_id = get_next_employee_id()

        # Insert new employee data into the database
        query = "INSERT INTO employees (id, name, phone, role, gender, salary) VALUES (%s, %s, %s, %s, %s, %s)"
        cursor.execute(query, (emp_id, name, phone, role, gender, salary))
        db.commit()

        messagebox.showinfo("Success", "Employee added successfully.")
        show_all_employees()  # Refresh employee list
    except exception() as e:
        messagebox.showerror("Database Error", f"Error adding employee: {e}")
    finally:
        db.close()


# FUNCTION: Update Employee in the database
def update_employee():
    selected_item = tree.selection()
    if not selected_item:
        messagebox.showerror("Selection Error", "Please select an employee to update.")
        return

    employee_id = tree.item(selected_item)['values'][0]
    name = NameEntry.get()
    phone = phoneEntry.get()
    role = roleBox.get()
    gender = genderBox.get()
    salary = salaryEntry.get()

    if not name or not phone or not role or not gender or not salary:
        messagebox.showerror("Input Error", "Please fill all fields.")
        return

    db = connect_to_db()
    if db is None:
        return

    cursor = db.cursor()
    try:
        query = "UPDATE employees SET name=%s, phone=%s, role=%s, gender=%s, salary=%s WHERE id=%s"
        cursor.execute(query, (name, phone, role, gender, salary, employee_id))
        db.commit()
        messagebox.showinfo("Success", "Employee updated successfully.")
        show_all_employees()  # Refresh employee list
    except mysql.Error as e:
        messagebox.showerror("Database Error", f"Error updating employee: {e}")
    finally:
        db.close()

# FUNCTION: Delete Employee from the database
def delete_employee():
    selected_item = tree.selection()
    if not selected_item:
        messagebox.showerror("Selection Error", "Please select an employee to delete.")
        return

    employee_id = tree.item(selected_item)['values'][0]

    # Show confirmation message before proceeding with deletion
    confirm = messagebox.askyesno("Confirm Deletion", f"Are you sure you want to delete employee with ID {employee_id}?")
    if not confirm:
        return  # If user selects "No", exit the function

    db = connect_to_db()
    if db is None:
        return

    cursor = db.cursor()
    try:
        cursor.execute("DELETE FROM employees WHERE id=%s", (employee_id,))
        db.commit()
        messagebox.showinfo("Success", "Employee deleted successfully.")
        show_all_employees()  # Refresh employee list
    except:
        messagebox.showerror("Database Error", f"Error deleting employee")
    finally:
        db.close()
# FUNCTION: Delete All Employees from the database
def delete_all_employees():
    # Show confirmation message before proceeding with deletion
    confirm = messagebox.askyesno("Confirm Deletion", "Are you sure you want to delete all employees?")
    if not confirm:
        return  # If user selects "No", exit the function

    db = connect_to_db()
    if db is None:
        return

    cursor = db.cursor()
    try:
        cursor.execute("DELETE FROM employees")
        db.commit()
        messagebox.showinfo("Success", "All employees deleted successfully.")
        show_all_employees()  # Refresh employee list
    except mysql.Error as e:
        messagebox.showerror("Database Error", f"Error deleting employees: {e}")
    finally:
        db.close()

# GUI setup
window = CTk()
window.geometry('1135x650+60+60')
window.resizable(True, True)
window.title("Employee Management System")
window.configure(fg_color='#161C30')

# Load and display logo image
#logo = CTkImage(Image.open("D:\men-4451375_1280.png"), size=(930, 158))

#logolabel = CTkLabel(window, image=logo, text='')
#logolabel.grid(row=0, column=0, columnspan=2)

# Left frame for input fields
leftFrame = CTkFrame(window, fg_color='#161C30')
leftFrame.grid(row=1, column=0)

NameLabel = CTkLabel(leftFrame, text='Name', font=('arial', 18, 'bold'), text_color='white')
NameLabel.grid(row=0, column=0, padx=(0, 0), pady=15, sticky='W')
NameEntry = CTkEntry(leftFrame, font=('arial', 15, 'bold'), width=180)
NameEntry.grid(row=0, column=1)

phoneLabel = CTkLabel(leftFrame, text='Phone', font=('arial', 18, 'bold'), text_color='white')
phoneLabel.grid(row=1, column=0, padx=(0, 0), pady=15, sticky='W')
phoneEntry = CTkEntry(leftFrame, font=('arial', 15, 'bold'), width=180)
phoneEntry.grid(row=1, column=1)

roleLabel = CTkLabel(leftFrame, text='Role', font=('arial', 18, 'bold'), text_color='white')
roleLabel.grid(row=2, column=0, padx=(0, 0), pady=15, sticky='W')
role_option = ['Web Developer', 'Cloud Architect', 'Technical Writer', 'Network Engineer', 'Data Scientist', 'Business Analyst', 'IT Consultant', 'UX/UI Designer']
roleBox = CTkComboBox(leftFrame, values=role_option, width=180, font=('arial', 15, 'bold'))
roleBox.grid(row=2, column=1)
roleBox.set(role_option[0])

genderLabel = CTkLabel(leftFrame, text='Gender', font=('arial', 18, 'bold'), text_color='white')
genderLabel.grid(row=3, column=0, padx=(0, 0), pady=15, sticky='W')
gender_option = ['Male', 'Female']
genderBox = CTkComboBox(leftFrame, values=gender_option, width=180, font=('arial', 15, 'bold'))
genderBox.grid(row=3, column=1)

salaryLabel = CTkLabel(leftFrame, text='Salary', font=('arial', 18, 'bold'), text_color='white')
salaryLabel.grid(row=4, column=0, padx=(0, 20), pady=15)
salaryEntry = CTkEntry(leftFrame, font=('arial', 15, 'bold'), width=180)
salaryEntry.grid(row=4, column=1)

# Button frame for action buttons
buttonframe = CTkFrame(window, fg_color='#161C30')
buttonframe.grid(row=2, column=0, columnspan=2)

mark_attendance_button = CTkButton(buttonframe, text="Mark Attendance", font=('arial', 15, 'bold'),corner_radius=15, command=mark_attendance_button)
mark_attendance_button.grid(row=0, column=0, pady=5,padx=5)

Addbutton = CTkButton(buttonframe, text='Add Employee', font=('arial', 15, 'bold'), width=160, corner_radius=15, command=add_employee)
Addbutton.grid(row=0, column=1, pady=5, padx=5)
def clear_fields():
    NameEntry.delete(0, 'end')
    phoneEntry.delete(0, 'end')
    roleBox.set(role_option[0])
    salaryEntry.delete(0, 'end')
    genderBox.set

clearbutton = CTkButton(buttonframe, text='Clear Fields',fg_color="green", font=('arial', 15, 'bold'), width=160, corner_radius=15, command=clear_fields)
clearbutton.grid(row=0, column=0, pady=5, padx=5)

Updatebutton = CTkButton(buttonframe, text='Update Employee', font=('arial', 15, 'bold'), width=160, corner_radius=15, command=update_employee)
Updatebutton.grid(row=0, column=2, pady=5, padx=5)

removebutton = CTkButton(buttonframe, text='Delete Employee', font=('arial', 15, 'bold'), width=160, corner_radius=15, command=delete_employee)
removebutton.grid(row=0, column=3, pady=5, padx=5)

deleteallbutton = CTkButton(buttonframe, text='Delete All',fg_color="red", font=('arial', 15, 'bold'), width=160, corner_radius=15, command=delete_all_employees)
deleteallbutton.grid(row=0, column=4, pady=30, padx=5)

# Button to open Payroll window




performance_button = CTkButton(
    buttonframe,
    text='Employee Performance',
    font=('arial', 15, 'bold'),
    width=160,
    corner_radius=15,
    command=open_performance_window
)
performance_button.grid(row=1, column=0, pady=5, padx=5)

task_button = CTkButton(buttonframe, text='Task Management', font=('arial', 15, 'bold'), width=160, corner_radius=15, command=open_task_window)
task_button.grid(row=1, column=1, pady=5, padx=5)

payroll_button = CTkButton(buttonframe, text="Payroll", command=open_payroll_window, font=("arial", 15, "bold"), width=160, corner_radius=15)
payroll_button.grid(row=1, column=2, pady=5,padx=5)

notice_button = CTkButton(buttonframe, text="Manage Notices", font=("arial", 15, "bold"), width=160, corner_radius=15, command=open_notice_window)
notice_button.grid(row=1, column=3, pady=5,padx=5)


# Right frame for Treeview and search section
RIGHTFrame = CTkFrame(window)
RIGHTFrame.grid(row=1, column=1)
search_option = ['Id', "Name", 'Phone', 'Role', 'Gender', 'Salary']
searchBox = CTkComboBox(RIGHTFrame, values=search_option, state='readonly')
searchBox.grid(row=0, column=0)
searchBox.set('Search By')
searchEntry = CTkEntry(RIGHTFrame)
searchEntry.grid(row=0, column=1)

searchButton = CTkButton(RIGHTFrame, text='Search', width=100,command=search_employee)
searchButton.grid(row=0, column=2)
showButton = CTkButton(RIGHTFrame, text='Show All', width=100, command=show_all_employees)
showButton.grid(row=0, column=3, pady=5)

# Treeview for displaying employees
tree = ttk.Treeview(RIGHTFrame, height=13)
tree.grid(row=1, column=0, columnspan=4)
tree['column'] = ('Id', 'Name', 'Phone', 'Role', 'Gender', 'Salary')
tree.heading('Id', text='Id')
tree.heading('Name', text='Name')
tree.heading('Phone', text='Phone')
tree.heading('Role', text='Role')
tree.heading('Gender', text='Gender')
tree.heading('Salary', text='Salary')
tree.config(show='headings')

tree.column('Id', width=100)
tree.column('Name', width=160)
tree.column('Phone', width=160)
tree.column('Role', width=200)
tree.column('Gender', width=100)
tree.column('Salary', width=140)
style = ttk.Style()
style.configure('Treeview.Heading', font=('arial', 18, 'bold'))
style.configure('Treeview', font=('arial', 15, 'bold'), rowheight=30, background='#161C30', foreground='white')

# Scrollbar for Treeview
scrollbar = ttk.Scrollbar(RIGHTFrame, orient="vertical", command=tree.yview)
scrollbar.grid(row=1, column=4, sticky='NS')
tree.configure(yscrollcommand=scrollbar.set)

window.bind('<ButtonRelease>', selection)

window.mainloop()

