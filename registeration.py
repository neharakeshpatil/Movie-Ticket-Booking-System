import tkinter as tk
from tkinter import messagebox
import tkinter.font as tkFont
import mysql.connector
import Login

def open_login(register_window):
    register_window.destroy()
    Login.main() 

def register_user(register_window):
    try:
        # Establish connection to the database
        mydb = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="ticketbooking"
        )

        cursor = mydb.cursor()

        # Retrieve data from entry widgets
        full_name = username_entry.get()
        email = email_entry.get()
        gender = "Male" if var.get() == 1 else "Female"
        age = age_entry.get()
        password = password1_entry.get()

        # Insert data into the database
        sql = "INSERT INTO register (full_name, email, gender, age, password) VALUES (%s, %s, %s, %s, %s)"
        values = (full_name, email, gender, age, password)
        cursor.execute(sql, values)

        mydb.commit()
        cursor.close()
        mydb.close()

        messagebox.showinfo("Success", "Registration Successful")
        open_login(register_window)  # Open login window after successful registration
    except mysql.connector.Error as error:
        messagebox.showerror("Database Error", f"Error: {error}")

def main():
    register_window = tk.Tk()
    register_window.geometry("800x600")
    ft = tkFont.Font(family='Times', size=26)
    register_window.title("Registration Form")

    nav_bar = tk.Frame(register_window, bg="#9f2230", height=160)
    nav_bar.pack(fill=tk.X)

    theatre_name = tk.Button(nav_bar, text="Cinemagic", font=(" MS Serif", 32, 'bold'), bg="#9f2230",bd=0, fg="white")
    theatre_name.pack(side=tk.LEFT, padx=30)

    about_us = tk.Button(nav_bar, text="About Us", font=("Times", 16), bg="#9f2230", fg="white",bd=0)
    about_us.pack(side=tk.LEFT, padx=15)

    book_ticket = tk.Button(nav_bar, text="Book Ticket", font=("Times", 16), bg="#9f2230", fg="white",bd=0)
    book_ticket.pack(side=tk.LEFT, padx=15)

    cancel = tk.Button(nav_bar, text="Cancel Ticket", font=("Times", 16), bg="#9f2230", fg="white",bd=0)
    cancel.pack(side=tk.LEFT, padx=15)

    global username_entry, email_entry, age_entry, password1_entry, password2_entry, var

    username_label = tk.Label(register_window, text="Full Name:", width=10, font=("bold", 16), anchor="e")
    username_label.place(x=175, y=150)
      
    username_entry = tk.Entry(register_window)
    username_entry.place(x=325, y=150, height=30, width=350)  
      
    email_label = tk.Label(register_window, text="Email:", width=10, font=("bold", 16), anchor="e")
    email_label.place(x=175, y=200)
      
    email_entry = tk.Entry(register_window)
    email_entry.place(x=325, y=200, height=30, width=350)   

    gender_label = tk.Label(register_window, text="Gender:", width=10, font=("bold", 16), anchor="e")
    gender_label.place(x=175, y=250)
    var = tk.IntVar()  
    tk.Radiobutton(register_window, text="Male", variable=var, value=1, font=("bold", 14)).place(x=325, y=250)  
    tk.Radiobutton(register_window, text="Female", variable=var, value=2, font=("bold", 14)).place(x=424, y=250)  

    age_label = tk.Label(register_window, text="Age:", width=10, font=("bold", 16), anchor="e")
    age_label.place(x=175, y=300)
    age_entry = tk.Entry(register_window)
    age_entry.place(x=325, y=300, height=30, width=350)   

    password1_label = tk.Label(register_window, text="Enter Password:", width=13, font=("bold", 16), anchor="e")
    password1_label.place(x=140, y=350) 
    password1_entry = tk.Entry(register_window, show='*')
    password1_entry.place(x=325, y=350, height=30, width=350)   
      
    password2_label = tk.Label(register_window, text="Re-Enter Password:", width=17, font=("bold", 16), anchor="e")
    password2_label.place(x=90, y=400) 
    password2_entry = tk.Entry(register_window, show='*')
    password2_entry.place(x=325, y=400, height=30, width=350)  

    register_button = tk.Button(register_window, text='Register', bg='#9f2230', fg='white', font=("Arial", 20), command=lambda: register_user(register_window))
    register_button.place(x=325, y=450)

    register_window.mainloop()

if __name__ == "__main__":
    main()
