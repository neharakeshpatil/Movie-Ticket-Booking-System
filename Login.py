import tkinter as tk
from tkinter import messagebox, ttk
import tkinter.font as tkFont
import mysql.connector
from PIL import Image, ImageTk
import registeration
import bookingForm

username_entry = None
password_entry = None

def open_registration(login_window):
    login_window.destroy()
    registeration.main()

def open_main(login_window):
    login_window.destroy()  # Close the current window
    import main  # Import main module here to avoid circular import issues
    main.main()

def open_bookingForm(login_window, user_id):  # Pass user_id as a parameter
    login_window.destroy()  # Close the login window
    bookingForm.main(user_id)  # Call the main function of the bookingForm module with user_id

def validate_login(login_window):
    global username_entry, password_entry
    
    username = username_entry.get()
    password = password_entry.get()

    try:
        # Establish connection to the database
        mydb = mysql.connector.connect(
            host="localhost",
            user="root",
            password="", 
            database="ticketbooking"
        )
        
        cursor = mydb.cursor()
        
        # Execute SELECT query to check user credentials
        sql = "SELECT user_id FROM register WHERE full_name = %s AND password = %s"
        cursor.execute(sql, (username, password))
        
        # Fetch the user's ID
        user = cursor.fetchone()
        
        if user:
            user_id = user[0]  # Fetch the first column from the result
            messagebox.showinfo("Login Successful", f"Welcome, {username}!")
            open_bookingForm(login_window,user_id)  # Call open_bookingForm with login_window
        else:
            messagebox.showerror("Login Failed", "Invalid username or password")
        
        # Close cursor after fetching results
        cursor.close()
        
        # Commit changes and close database connection
        mydb.commit()
        mydb.close()
        
    except mysql.connector.Error as error:
        messagebox.showerror("Database Error", f"Error: {error}")


        
def main():
    global username_entry, password_entry
    
    login_window = tk.Tk()
    login_window.geometry("800x600")
    ft = tkFont.Font(family='Times', size=20)
    login_window.title("Login Form")

    nav_bar = tk.Frame(login_window, bg="#9f2230", height=160)
    nav_bar.pack(fill=tk.X)

    theatre_name = tk.Button(nav_bar, text="Cinemagic", font=(" MS Serif", 32, 'bold'), bg="#9f2230",bd=0, fg="white",command=lambda login_window=login_window: open_main(login_window))
    theatre_name.pack(side=tk.LEFT, padx=30)

    about_us = tk.Button(nav_bar, text="About Us", font=("Times", 16), bg="#9f2230", fg="white",bd=0)
    about_us.pack(side=tk.LEFT, padx=15)

    book_ticket = tk.Button(nav_bar, text="Book Ticket", font=("Times", 16), bg="#9f2230", fg="white",bd=0)
    book_ticket.pack(side=tk.LEFT, padx=15)

    cancel = tk.Button(nav_bar, text="Cancel Ticket", font=("Times", 16), bg="#9f2230", fg="white",bd=0)
    cancel.pack(side=tk.LEFT, padx=15)

    image_path = "bg-removebg-preview.png"
    image = Image.open(image_path)
    photo_image = ImageTk.PhotoImage(image)
    image_label = tk.Label(login_window, image=photo_image)
    image_label.place(x=10,y=170,width=500,height=400)

    username_label = tk.Label(login_window, text="Userid:")
    username_label.place(x=465, y=170)
    username_label["font"] = ft

    username_entry = tk.Entry(login_window)
    username_entry.place(x=550, y=175, height=30, width=240)

    password_label = tk.Label(login_window, text="Password:")
    password_label.place(x=435, y=225)
    password_label["font"] = ft

    password_entry = tk.Entry(login_window, show="*")  
    password_entry.place(x=550, y=225, height=30, width=240)

    login_button = tk.Button(login_window, text="Login",bg="#9f2230",fg="white", font=("bold", 14),command=lambda: validate_login(login_window))
    login_button.place(x=630, y=280)

    register_label = tk.Label(login_window, font=14, text="Don't have an account?")
    register_label.place(x=480, y=550)
    register_button = tk.Button(login_window, text="Create One", bd=0, fg="#9f2230", font=("bold", 14), command=lambda: open_registration(login_window))
    register_button.place(x=643, y=545)

    login_window.mainloop()

if __name__ == "__main__":
    main()
