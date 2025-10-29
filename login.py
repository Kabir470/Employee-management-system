from subprocess import call

from customtkinter import *
from tkinter import messagebox
import os


USER_FILE = "users.txt"


user_data = {}

def load_user_data():
    if not os.path.exists(USER_FILE):
        with open(USER_FILE, "w") as file:
            pass
    else:
        with open(USER_FILE, "r") as file:
            for line in file:
                username, password = line.strip().split(",")
                user_data[username] = password

def save_user_data(username, password):
    with open(USER_FILE, "a") as file:
        file.write(f"{username},{password}\n")


def login_user():
    username = login_username.get()
    password = login_password.get()

    if username in user_data and user_data[username] == password:
        messagebox.showinfo("Success", "Login successful!")
        show_close_button()
    else:
        messagebox.showerror("Error", "Invalid username or password!")

def register_user():
    username = reg_username.get()
    password = reg_password.get()

    if username in user_data:
        messagebox.showerror("Error", "Username already exists!")
    elif username == "" or password == "":
        messagebox.showerror("Error", "Please fill in all fields!")
    else:
        user_data[username] = password
        save_user_data(username, password)
        messagebox.showinfo("Success", "Registration successful!")
        show_login_form()


def show_login_form():
    register_frame.pack_forget()
    login_frame.pack(expand=True)


def show_register_form():
    login_frame.pack_forget()
    register_frame.pack(expand=True)


def show_close_button():
    login_frame.pack_forget()
    close_button.pack(pady=20)


def close_app():
    call(["python", "employee.py"])
    window.quit()


window = CTk()
window.geometry('930x650+60+60')
window.resizable(0, 0)
window.title("Employee Management System")
window.configure(fg_color='#161C30')


load_user_data()

login_frame = CTkFrame(window)
login_label = CTkLabel(login_frame, text="Login", font=('Arial', 24))
login_label.pack(pady=20)

login_username_label = CTkLabel(login_frame, text="Username")
login_username_label.pack(pady=5)
login_username = CTkEntry(login_frame)
login_username.pack(pady=5)

login_password_label = CTkLabel(login_frame, text="Password")
login_password_label.pack(pady=5)
login_password = CTkEntry(login_frame, show="*")
login_password.pack(pady=5)

login_submit_button = CTkButton(login_frame, text="Login", command=login_user)
login_submit_button.pack(pady=20)

register_button = CTkButton(login_frame, text="Register", command=show_register_form)
register_button.pack(pady=10)

register_frame = CTkFrame(window)
register_label = CTkLabel(register_frame, text="Register", font=('Arial', 24))
register_label.pack(pady=20)

reg_username_label = CTkLabel(register_frame, text="Username")
reg_username_label.pack(pady=5)
reg_username = CTkEntry(register_frame)
reg_username.pack(pady=5)

reg_password_label = CTkLabel(register_frame, text="Password")
reg_password_label.pack(pady=5)
reg_password = CTkEntry(register_frame, show="*")
reg_password.pack(pady=5)

register_submit_button = CTkButton(register_frame, text="Register", command=register_user)
register_submit_button.pack(pady=20)

back_to_login_button = CTkButton(register_frame, text="Back to Login", command=show_login_form)
back_to_login_button.pack(pady=10)


close_button = CTkButton(window, text="Click here to enter the app", command=close_app,font=("Arial",12,'bold'))

login_frame.pack(expand=True)

window.mainloop()