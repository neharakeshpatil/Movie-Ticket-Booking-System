import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
import tkinter.font as tkFont
import mysql.connector
from datetime import datetime, timedelta
import seat
import re

def open_main(parent):
    parent.destroy()  # Close the current window
    import main  # Import main module here to avoid circular import issues
    main.main()

# Define moviechoosen and date_entry as global variables
moviechoosen = None
date_entry = None
var2 = None
var1 = None
screen_entry = None
movie_type = None
tickets_entry = None
price_entry = None

def open_seat_selection(parent):
    parent.destroy()  # Close the booking form window
    seat.main()

def insert_booking(parent, user_id):
    global moviechoosen, date_entry, var2, var1, screen_entry, movie_type, tickets_entry, price_entry

    try:
        mydb = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="ticketbooking"
        )

        cursor = mydb.cursor()

        movie = moviechoosen.get()
        date = date_entry.get()
        time = get_time_from_radio(var2.get())
        language = get_language_from_radio(var1.get())
        screen = screen_entry.get()
        selected_movie_type = movie_type.get()
        tickets = tickets_entry.get()
        price = price_entry.get()

        # Insert data into the database
        sql = """INSERT INTO booking 
            (user_id, movie_name, date, time, language, screen_type, movie_type, num_ticket, price) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)"""
        values = (user_id, movie, date, time, language, screen, selected_movie_type, tickets, price)
        cursor.execute(sql, values)
        ticket_no = cursor.lastrowid

        mydb.commit()
        cursor.close()
        mydb.close()

        messagebox.showinfo("Success", f"Booking Successful!\nYour ticket number is: {ticket_no}")
        open_seat_selection(parent)

    except mysql.connector.Error as error:
        messagebox.showerror("Database Error", f"Error: {error}")


# Function to get language from radio button value
def get_language_from_radio(value):
    if value == 1:
        return "Hindi"
    elif value == 2:
        return "Marathi"
    elif value == 3:
        return "English"
    else:
        return ""

# Function to get time from radio button value
def get_time_from_radio(value):
    if value == 1:
        return "9AM to 12PM"
    elif value == 2:
        return "1PM to 4PM"
    elif value == 3:
        return "7PM to 10PM"
    else:
        return ""

def choose_date():
    # Get the current date
    current_date = datetime.now().date()
    
    # Get tomorrow's date
    tomorrow_date = current_date + timedelta(days=1)

    # Update the combobox values
    date_entry['values'] = (current_date.strftime('%Y-%m-%d'), tomorrow_date.strftime('%Y-%m-%d'))
    date_entry.current(0)

def main(user_id):
    global moviechoosen, date_entry, var2, var1, screen_entry, movie_type, tickets_entry, price_entry  # Declare moviechoosen and date_entry as global variables
    parent = tk.Tk()
    parent.geometry("800x600")
    ft = tkFont.Font(family='Times', size=26)
    parent.title("Registration Form")

    nav_bar = tk.Frame(parent, bg="#9f2230", height=160)
    nav_bar.pack(fill=tk.X)

    theatre_name = tk.Button(nav_bar, text="Cinemagic", font=(" MS Serif", 32, 'bold'), bg="#9f2230", bd=0, fg="white", command=lambda parent=parent: open_main(parent))
    theatre_name.pack(side=tk.LEFT, padx=30)

    about_us = tk.Button(nav_bar, text="About Us", font=("Times", 16), bg="#9f2230", fg="white", bd=0)
    about_us.pack(side=tk.LEFT, padx=15)

    book_ticket = tk.Button(nav_bar, text="Book Ticket", font=("Times", 16), bg="#9f2230", fg="white", bd=0)
    book_ticket.pack(side=tk.LEFT, padx=15)

    cancel = tk.Button(nav_bar, text="Cancel Ticket", font=("Times", 16), bg="#9f2230", fg="white", bd=0)
    cancel.pack(side=tk.LEFT, padx=15)

    lb1 = tk.Label(parent, text="Enter Movie Details:", width=20, font=("bold", 20))  
    lb1.place(x=220, y=85)  

    movie_label = tk.Label(parent, text="Select Movie:", width=12, font=("bold", 15), anchor="e")
    movie_label.place(x=150, y=130)
    n = tk.StringVar() 
    moviechoosen = ttk.Combobox(parent, font=("bold", 13), textvariable=n) 
    moviechoosen['values'] = (' Select Movie ',  
                              ' MS Dhoni', 
                              ' Uri: The Surgical Strike', 
                              ' Harry Potter', 
                              ' Shershaah', 
                              ' 3 idiots',  
                              ' Bhool Bhulaiyaa 2',  
                              ' Shaitaan',  
                              ' Housefull 2') 
      
    moviechoosen.place(x=300, y=130, height=30, width=300)
    moviechoosen.current(0)

    date_label = tk.Label(parent, text="Date of Show:", width=12, font=("bold", 15), anchor="e")
    date_label.place(x=150, y=180)
    n5 = tk.StringVar() 
    date_entry = ttk.Combobox(parent, font=("bold", 12), textvariable=n5) 
    choose_date()
    date_entry.place(x=300, y=180, height=30, width=300)

    time_label = tk.Label(parent, text="Time of Show:", width=12, font=("bold", 15), anchor="e")
    time_label.place(x=150, y=230)
    var2 = tk.IntVar()  
    tk.Radiobutton(parent, text="9AM to 12PM", variable=var2, value=1, font=("bold", 12)).place(x=300, y=230)  
    tk.Radiobutton(parent, text="1PM to 4PM", variable=var2, value=2, font=("bold", 12)).place(x=430, y=230)  
    tk.Radiobutton(parent, text="7PM to 10PM", variable=var2, value=3, font=("bold", 12)).place(x=560, y=230)  

    language_label = tk.Label(parent, text="Language:", width=12, font=("bold", 15), anchor="e")
    language_label.place(x=150, y=280)
    var1 = tk.IntVar()  
    tk.Radiobutton(parent, text="Hindi", variable=var1, value=1, font=("bold", 12)).place(x=300, y=280)  
    tk.Radiobutton(parent, text="Marathi", variable=var1, value=2, font=("bold", 12)).place(x=400, y=280)  
    tk.Radiobutton(parent, text="English", variable=var1, value=3, font=("bold", 12)).place(x=500, y=280)  

    screen_label = tk.Label(parent, text="Screen:", width=12, font=("bold", 15), anchor="e")
    screen_label.place(x=150, y=330)
    n4 = tk.StringVar() 
    screen_entry = ttk.Combobox(parent, font=("bold", 13), textvariable=n4) 
    screen_entry['values'] = (' Select Screen Type: ',  
                              ' Balcony',
                              ' Platinum Recliner',  
                              ' Silver') 
    screen_entry.place(x=300, y=330, height=30, width=300)
    screen_entry.current(0)

    movie_type_label = tk.Label(parent, text="Movie Type:", width=12, font=("bold", 15), anchor="e")
    movie_type_label.place(x=150, y=380)
    n2 = tk.StringVar() 
    movie_type = ttk.Combobox(parent, font=("bold", 13), textvariable=n2) 
    movie_type['values'] = (' Select Movie Type: ',  
                              ' 2D',  
                              ' 3D') 
    movie_type.place(x=300, y=380, height=30, width=300)
    movie_type.current(0)

    def update_price():
        num_tickets = int(tickets_entry.get())
        price = num_tickets * 200 
        price_entry.config(state=tk.NORMAL)  # Make the entry editable
        price_entry.delete(0, tk.END)  # Clear any previous value
        price_entry.insert(0, str(price))  # Insert the new price
        price_entry.config(state=tk.DISABLED)  # Disable the entry again

    tickets_label = tk.Label(parent, text="Number of Tickets:", width=14, font=("bold", 15), anchor="e")
    tickets_label.place(x=125, y=430)
    tickets_entry = tk.Spinbox(parent, font=("bold", 14), from_=0, to=30, command=update_price)
    tickets_entry.place(x=300, y=430, height=30, width=300)

    price_label = tk.Label(parent, text="Price:", width=12, font=("bold", 15), anchor="e")
    price_label.place(x=150, y=480)
    price_entry = tk.Entry(parent, state=tk.DISABLED)  # Initially disabled
    price_entry.place(x=300, y=480, height=30, width=300)

    book_button = tk.Button(parent, text='Book', bg='#9f2230', fg='white', font=("Arial", 18), command=lambda: insert_booking(parent, user_id))
    book_button.place(x=370, y=520)

    parent.mainloop()

if __name__ == "__main__":
    main()
