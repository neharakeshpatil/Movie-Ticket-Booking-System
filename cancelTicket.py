
import tkinter as tk
from tkinter import messagebox
import tkinter.font as tkFont
from PIL import Image, ImageTk
import mysql.connector

def open_main(parent):
    parent.destroy()  # Close the current window
    import main  # Import main module here to avoid circular import issues
    main.main()

def cancel_ticket(cancel_entry):
    ticket_id = cancel_entry.get()
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="", 
            database="ticketbooking"
        )
        cursor = connection.cursor()

        # Check if the ticket exists
        cursor.execute("SELECT ticket_id FROM booking WHERE ticket_id = %s", (ticket_id,))
        result = cursor.fetchone()

        if result is None:
            messagebox.showinfo("Error", "Ticket does not exist.")
        elif messagebox.askyesno("Confirmation", "Are you sure you want to cancel this ticket?"):
            # Execute SQL query to delete the ticket
            sql = "DELETE FROM booking WHERE ticket_id = %s"
            cursor.execute(sql, (ticket_id,))
            connection.commit()
            messagebox.showinfo("Success", "Ticket canceled successfully!")
    except mysql.connector.Error as error:
        messagebox.showerror("Error", f"Failed to cancel ticket: {error}")
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()


def main():
    parent = tk.Tk()
    parent.geometry("800x600")
    ft = tkFont.Font(family='Times', size=26)
    parent.title("Registration Form")

    """image = Image.open("girlwithticket.jpg")
    photo_image = ImageTk.PhotoImage(image)
    image_label = tk.Label(parent, image=photo_image)
    image_label.place(x=0,y=200,width=800,height=400)"""

    nav_bar = tk.Frame(parent, bg="#9f2230", height=160)
    nav_bar.pack(fill=tk.X)

    theatre_name = tk.Button(nav_bar, text="Cinemagic", font=(" MS Serif", 32, 'bold'), bg="#9f2230",bd=0, fg="white",command=lambda parent=parent: open_main(parent))
    theatre_name.pack(side=tk.LEFT, padx=30)

    about_us = tk.Button(nav_bar, text="About Us", font=("Times", 16), bg="#9f2230", fg="white",bd=0)
    about_us.pack(side=tk.LEFT, padx=15)

    book_ticket = tk.Button(nav_bar, text="Book Ticket", font=("Times", 16), bg="#9f2230", fg="white",bd=0)
    book_ticket.pack(side=tk.LEFT, padx=15)

    cancel = tk.Button(nav_bar, text="Cancel Ticket", font=("Times", 16), bg="#9f2230", fg="white",bd=0)
    cancel.pack(side=tk.LEFT, padx=15)

    frame=tk.Frame(parent)
    frame.pack()

    image = Image.open("cancel.jpg")
    photo_image = ImageTk.PhotoImage(image)
    image_label = tk.Label(parent, image=photo_image)
    image_label.place(x=0,y=80,width=800,height=520)

    cancel_label = tk.Label(image_label, text="Enter Ticket ID:",bg="#51a3b3", width=14, font=("bold", 16))
    cancel_label.place(x=15, y=130)
    cancel_entry = tk.Entry(image_label,bg='SystemButtonFace')
    cancel_entry.place(x=185, y=130, height=30, width=250)   

    cancel_button = tk.Button(image_label, text='Cancel', command=lambda: cancel_ticket(cancel_entry), bg='#9f2230', fg='white', font=("Arial", 18))
    cancel_button.place(x=135, y=175)

    parent.mainloop()

if __name__ == "__main__":
    main()
