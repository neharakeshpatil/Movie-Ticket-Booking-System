import tkinter as tk
from tkinter import messagebox
import mysql.connector
from tkinter import simpledialog

def open_main(root):
    root.destroy()  # Close the current window
    import main  # Import main module here to avoid circular import issues
    main.main()

def open_ticket(root):
    root.destroy()  # Close the current window
    import viewticket  # Import main module here to avoid circular import issues
    viewticket.main()

def load_seat_status_from_database():
    try:
        # Connect to the MySQL database
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",  # Replace with your MySQL password
            database="ticketbooking"
        )
        cursor = conn.cursor()

        # Execute a query to fetch seat statuses
        cursor.execute("SELECT seat_number, status FROM booking")
        seat_data = cursor.fetchall()

        # Create a dictionary to store seat statuses
        seats = {}
        for seat_number, status in seat_data:
            seats[seat_number] = status

        # Close cursor and connection
        cursor.close()
        conn.close()

        return seats
    except mysql.connector.Error as e:
        print(f"Error connecting to MySQL database or executing query: {e}")
        return None

def update_seat_status_in_database(seat, status):
    try:
        # Connect to the MySQL database
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",  # Replace with your MySQL password
            database="ticketbooking"
        )
        cursor = conn.cursor()

        # Update the status of the seat in the database
        cursor.execute("UPDATE booking SET status = %s WHERE seat_number = %s", (status, seat))
        conn.commit()

        # Close cursor and connection
        cursor.close()
        conn.close()
    except mysql.connector.Error as e:
        print(f"Error updating seat status in MySQL database: {e}")

def book_seat(seat_number):
    try:
        # Connect to the MySQL database
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",  # Replace with your MySQL password
            database="ticketbooking"
        )
        cursor = conn.cursor()

        # Retrieve the most recent booking details
        cursor.execute("SELECT user_id FROM booking ORDER BY ticket_id DESC LIMIT 1")
        user_id = cursor.fetchone()[0]

        # Check if the seat is already booked
        if seats[seat_number] == 'booked':
            messagebox.showerror("Error", f"Seat {seat_number} is already booked.")
            return



        # Update the status of the seat in the database to 'booked'
        update_seat_status_in_database(seat_number, 'booked')

        # Update the seat_number and status in the database for the most recent booking
        cursor.execute("UPDATE booking SET seat_number = %s, status = 'booked' WHERE ticket_id = (SELECT MAX(ticket_id) FROM booking)", (seat_number,))
        conn.commit()

        # Close cursor and connection
        cursor.close()
        conn.close()

        # Update button color to green for selected seat
        buttons[seat_number].config(bg='green')

        # Prompt messagebox after updating button color
        messagebox.showinfo("Booking Successful", f"Seat {seat_number} has been booked for user ID {user_id}.")

    except mysql.connector.Error as e:
        print(f"Error updating seat status in MySQL database: {e}")
        messagebox.showerror("Error", "Failed to book seat. Please try again later.")


def main():
    root = tk.Tk()
    root.title("Movie Ticket Booking System")
    root.geometry("800x600")

    nav_bar = tk.Frame(root, bg="#9f2230", height=160)
    nav_bar.pack(fill=tk.X)

    theatre_name = tk.Button(nav_bar, text="Cinemagic", font=("MS Serif", 32, 'bold'), bg="#9f2230", bd=0, fg="white", command=lambda root=root: open_main(root))
    theatre_name.pack(side=tk.LEFT, padx=30)

    about_us = tk.Button(nav_bar, text="About Us", font=("Times", 16), bg="#9f2230", fg="white", bd=0)
    about_us.pack(side=tk.LEFT, padx=15)

    book_ticket = tk.Button(nav_bar, text="Book Ticket", font=("Times", 16), bg="#9f2230", fg="white", bd=0)
    book_ticket.pack(side=tk.LEFT, padx=15)

    cancel = tk.Button(nav_bar, text="Cancel Ticket", font=("Times", 16), bg="#9f2230", fg="white", bd=0)
    cancel.pack(side=tk.LEFT, padx=15)

    frame = tk.Frame(root)
    frame.pack(pady=35)
    
    global seats
    seats = load_seat_status_from_database()

    if seats is None:
        messagebox.showerror("Error", "Failed to load seat status from the database.")
        root.destroy()  # Exit the application if seat status cannot be loaded
        return  # Exit the function to prevent further execution

    global buttons
    buttons = {}

    row_labels = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I']
    
    for row in range(9):  # Increase the number of rows to add more seats
        for col in range(12):  # Increase the number of columns to add more seats
            seat_number = f"{row_labels[row]}{col+1}"  # Convert column index to 1-based and add row label
            bg_color = 'grey'
            state = 'normal'
            if seats.get(seat_number) == 'booked':
                bg_color = 'red'
                state = 'disabled'
            button = tk.Button(frame, text=seat_number, width=5, height=2, bg=bg_color, state=state,
                               command=lambda seat_number=seat_number: book_seat(seat_number))
            button.grid(row=row, column=col*2, padx=4, pady=4)
            buttons[seat_number] = button
            seats[seat_number] = 'available'

            # Add space after each set of 5 buttons
            if col == 5:  # Adjust the number of buttons per block here
                tk.Label(frame, width=10, height=2, bg='SystemButtonFace', bd=0).grid(row=row, column=col*2+1)  # Making background transparent

    select_seat_label = tk.Label(root, text="Select Seat:", font=("Times", 18))
    select_seat_label.place(in_=frame, x=295, y=-35)

    book_button1 = tk.Button(root, text="Book", font=("Times", 18), bg="#9f2230", fg="white", bd=0,command=lambda root=root: open_ticket(root))
    book_button1.place(in_=frame, x=320, y=440)

    root.mainloop()

if __name__ == "__main__":
    main()
