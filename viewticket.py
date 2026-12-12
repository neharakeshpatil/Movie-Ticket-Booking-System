import tkinter as tk
from tkinter import messagebox
import tkinter.font as tkFont
from PIL import Image, ImageTk
import mysql.connector

def open_main(parent):
    parent.destroy()  # Close the current window
    import main  # Import main module here to avoid circular import issues
    main.main()

def retrieve_data(ticket_id):
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",  # Replace with your MySQL password if any
            database="ticketbooking"
        )
        cursor = conn.cursor()

        # Retrieve booking data for the given ticket_id
        cursor.execute("SELECT * FROM booking WHERE ticket_id = %s", (ticket_id,))
        booking_data = cursor.fetchall()

        if booking_data:
            user_id = booking_data[0][1]  # user_id is at index 1 in booking table

            # Retrieve user data from register table, assuming primary key column is user_id
            cursor.execute("SELECT * FROM register WHERE user_id = %s", (user_id,))
            register_data = cursor.fetchall()
        else:
            register_data = None

        cursor.close()
        conn.close()

        return booking_data, register_data
    except mysql.connector.Error as e:
        print(f"Error retrieving data from MySQL database: {e}")
        return None, None

def main():
    parent = tk.Tk()
    parent.geometry("800x600")
    ft = tkFont.Font(family='Times', size=26)
    parent.title("Booking Details")

    # Load image
    image = Image.open("ticket2.png")
    photo_image = ImageTk.PhotoImage(image)
    image_label = tk.Label(parent, image=photo_image)
    image_label.place(x=0, y=155, width=800, height=500)

    nav_bar = tk.Frame(parent, bg="#9f2230", height=160)
    nav_bar.pack(fill=tk.X)

    theatre_name = tk.Button(nav_bar, text="Cinemagic", font=("MS Serif", 32, 'bold'), bg="#9f2230", bd=0, fg="white",
                            command=lambda parent=parent: open_main(parent))
    theatre_name.pack(side=tk.LEFT, padx=30)

    about_us = tk.Button(nav_bar, text="About Us", font=("Times", 16), bg="#9f2230", fg="white", bd=0)
    about_us.pack(side=tk.LEFT, padx=15)

    book_ticket = tk.Button(nav_bar, text="Book Ticket", font=("Times", 16), bg="#9f2230", fg="white", bd=0)
    book_ticket.pack(side=tk.LEFT, padx=15)

    cancel = tk.Button(nav_bar, text="Cancel Ticket", font=("Times", 16), bg="#9f2230", fg="white", bd=0)
    cancel.pack(side=tk.LEFT, padx=15)

    def view_data():
        ticket_id = view_entry.get().strip()
        if not ticket_id:
            messagebox.showerror("Error", "Please enter a Ticket ID.")
            return

        try:
            ticket_id_int = int(ticket_id)
        except ValueError:
            messagebox.showerror("Error", "Invalid Ticket ID. Please enter a valid integer.")
            return

        booking_data, register_data = retrieve_data(ticket_id_int)
        if booking_data:
            # Clear previous labels to avoid overlap on repeated searches
            for widget in image_label.winfo_children():
                widget.destroy()

            # Booking details labels and their corresponding booking_data indexes
            movie_details_labels = ["Movie Name:", "Date", "Time", "Language", "Screen Type", "Movie Type", "Price", "Number of Tickets:"]
            booking_indexes = [2, 3, 4, 5, 6, 7, 9, 8]

            for idx, label in enumerate(movie_details_labels):
                tk.Label(image_label, text=label, bg='#eed459', font=("bold", 14)).place(x=150, y=20 + idx * 30)
                tk.Label(image_label, text=str(booking_data[0][booking_indexes[idx]]), bg='#eed459', font=("Arial", 12)).place(x=320, y=20 + idx * 30)

            if register_data:
                user_details_labels = ["Full Name:", "Age", "Email:", "User ID:"]
                for idx, label in enumerate(user_details_labels):
                    tk.Label(image_label, text=label, bg='#eed459', font=("bold", 14)).place(x=500, y=20 + idx * 30)
                    tk.Label(image_label, text=str(register_data[0][idx]), bg='#eed459', font=("Arial", 12)).place(x=610, y=20 + idx * 30)
            else:
                tk.Label(image_label, text="User details not found", bg='#eed459', font=("bold", 14), fg="red").place(x=500, y=150)
        else:
            messagebox.showerror("Error", "No booking found for the given Ticket ID.")

    view_label = tk.Label(parent, text="Enter Ticket ID:", width=20, font=("bold", 16))
    view_label.place(x=105, y=130)
    view_entry = tk.Entry(parent)
    view_entry.place(x=325, y=130, height=30, width=350)

    view_button = tk.Button(parent, text='View', bg='#9f2230', fg='white', font=("Arial", 18), command=view_data)
    view_button.place(x=370, y=165)

    parent.mainloop()

if __name__ == "__main__":
    main()
