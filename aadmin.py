import tkinter as tk
from tkinter import messagebox, ttk
import tkinter.font as tkFont
import mysql.connector

def open_main(root):
    root.destroy()  # Close the current window
    import main  # Import main module here to avoid circular import issues
    main.main()

# Establish connection to the database
def connect_to_database():
    try:
        mydb = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",  # Replace with your MySQL password
            database="ticketbooking"
        )
        return mydb
    except mysql.connector.Error as error:
        messagebox.showerror("Database Error", f"Error: {error}")
        return None

# Retrieve booking data from the database
def retrieve_booking_data():
    mydb = connect_to_database()
    if mydb:
        try:
            cursor = mydb.cursor()
            cursor.execute("SELECT * FROM booking")
            booking_data = cursor.fetchall()
            cursor.close()
            mydb.close()
            return booking_data
        except mysql.connector.Error as error:
            messagebox.showerror("Database Error", f"Error: {error}")
            return []
    else:
        return []

# Display booking data in a Treeview widget
def display_booking_data(parent, booking_data):
    booking_frame = tk.Frame(parent)
    booking_frame.grid(row=0, column=0, sticky="nsew")

    tree = ttk.Treeview(booking_frame)
    tree["columns"] = ("Date", "Time", "Language", "Screen Type", "Movie Type","Price","Seat number","Status","Ticket ID")
    tree.heading("#0", text="Movie Name")
    tree.column("#0", minwidth=0, width=120, stretch=tk.NO)
    for column in tree["columns"]:
        tree.heading(column, text=column)
        tree.column(column, minwidth=0, width=70, stretch=tk.NO)
    for booking in booking_data:
        tree.insert("", "end", text=booking[0], values=booking[1:])
    tree.grid(row=0, column=0, sticky="nsew")
    booking_frame.grid_rowconfigure(0, weight=1)
    booking_frame.grid_columnconfigure(0, weight=1)

def delete_movie_details(movie_name):
    mydb = connect_to_database()
    if mydb:
        try:
            cursor = mydb.cursor()
            cursor.execute("DELETE FROM movie WHERE movie_name = %s", (movie_name,))
            mydb.commit()
            cursor.close()
            mydb.close()
            messagebox.showinfo("Success", f"Movie '{movie_name}' deleted successfully!")
        except mysql.connector.Error as error:
            messagebox.showerror("Database Error", f"Error: {error}")

def delete_movie_data(parent):
    delete_movie_frame = tk.Frame(parent)
    delete_movie_frame.grid(row=0, column=0, sticky="nsew")

    # Movie Name
    movie_name_label = tk.Label(delete_movie_frame, text="Movie Name:", font=("Times", 15, 'bold'))
    movie_name_label.grid(row=1, column=1, padx=10, pady=7, sticky="e")
    movie_name_entry = tk.Entry(delete_movie_frame, font=("Times", 15))
    movie_name_entry.grid(row=1, column=2, padx=10, pady=5, sticky="w")

    # Delete Button
    delete_button = tk.Button(delete_movie_frame, text="Delete", font=("Times", 18, 'bold'), command=lambda: delete_movie_details(movie_name_entry.get()))
    delete_button.grid(row=2, column=1, columnspan=2, padx=10, pady=10)


# Get ratio of total tickets sold and total price for each movie
def get_ratio(parent):
    booking_data = retrieve_booking_data()
    if booking_data:
        for widget in parent.winfo_children():
            widget.destroy()
        ratio_frame = tk.Frame(parent)
        ratio_frame.grid(row=1, column=0, sticky="nsew")
        header_label = tk.Label(ratio_frame, text="Movie Name\tTotal Tickets\t Total Price", font=("Times", 12, 'bold'))
        header_label.grid(row=0, column=0, columnspan=3, sticky="w")
        movie_stats = {}
        for booking in booking_data:
            movie_name = booking[0]
            num_tickets = int(booking[10])
            price = int(booking[6])
            if movie_name in movie_stats:
                movie_stats[movie_name]["Total Tickets Sold"] += num_tickets
                movie_stats[movie_name]["Total Price"] += price
            else:
                movie_stats[movie_name] = {"Total Tickets Sold": num_tickets, "Total Price": price}
        row_index = 1
        for movie, stats in movie_stats.items():
            tickets_label = tk.Label(ratio_frame, text=f"{stats['Total Tickets Sold']}", anchor="e")
            tickets_label.grid(row=row_index, column=1, sticky="w")
            price_label = tk.Label(ratio_frame, text=f"{stats['Total Price']}", anchor="e")
            price_label.grid(row=row_index, column=2, sticky="w")
            movie_label = tk.Label(ratio_frame, text=f"{movie}", anchor="w")
            movie_label.grid(row=row_index, column=0, sticky="w")
            row_index += 1
        total_tickets_sold = sum(stats["Total Tickets Sold"] for stats in movie_stats.values())
        total_price = sum(stats["Total Price"] for stats in movie_stats.values())
        tk.Label(ratio_frame, text=f"Total Tickets Sold: {total_tickets_sold}\tTotal Price: {total_price}", font=("Times", 12, 'bold')).grid(row=row_index, column=0, columnspan=3, sticky="w")

# Save movie details into the database
def save_movie_details(description, movie_name, director, language, producer, actor, running_time, cinematography, production_company, movie_type):
    mydb = connect_to_database()
    if mydb:
        try:
            cursor = mydb.cursor()
            sql = "INSERT INTO movie (description, movie_name, director, language, producer, actor, runningtime, cinematography, production, type) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"
            val = (description, movie_name, director, language, producer, actor, running_time, cinematography, production_company, movie_type)
            cursor.execute(sql, val)
            mydb.commit()
            cursor.close()
            mydb.close()
            messagebox.showinfo("Success", "Movie details saved successfully!")
        except mysql.connector.Error as error:
            messagebox.showerror("Database Error", f"Error: {error}")


def update_movie_details(movie_name, attribute=None, new_value=None):
    mydb = connect_to_database()
    if mydb:
        try:
            cursor = mydb.cursor()
            # Check if the movie already exists in the database
            cursor.execute("SELECT * FROM movie WHERE movie_name = %s", (movie_name,))
            existing_movie = cursor.fetchone()
            if existing_movie:
                # If the movie exists and attribute is provided, update the specified attribute
                if attribute and new_value:
                    sql = f"UPDATE movie SET {attribute} = %s WHERE movie_name = %s"
                    val = (new_value, movie_name)
                    cursor.execute(sql, val)
                    mydb.commit()
                    messagebox.showinfo("Success", f"{attribute.capitalize()} for '{movie_name}' updated successfully!")
                else:
                    messagebox.showwarning("Update Error", "Attribute and new value are required for updating.")
            else:
                messagebox.showerror("Movie Not Found", "The movie does not exist in the database.")
            cursor.close()
            mydb.close()
        except mysql.connector.Error as error:
            messagebox.showerror("Database Error", f"Error: {error}")

def retrieve_movie_data():
    mydb = connect_to_database()
    if mydb:
        try:
            cursor = mydb.cursor()
            cursor.execute("SELECT * FROM movie")
            movie_data = cursor.fetchall()
            cursor.close()
            mydb.close()
            return movie_data
        except mysql.connector.Error as error:
            messagebox.showerror("Database Error", f"Error: {error}")
            return []
    else:
        return []

def display_movie_data(parent):
    movie_data = retrieve_movie_data()
    if movie_data:
        for widget in parent.winfo_children():
            widget.destroy()
        movie_frame = tk.Frame(parent)
        movie_frame.grid(row=0, column=0, sticky="nsew")
        tree = ttk.Treeview(movie_frame)
        tree["columns"] = ("Actor","Director","Producer", "Running Time", "Cinematography","Production Company","Language", "Movie Type")
        tree.heading("#0", text="Movie Name")
        tree.column("#0", minwidth=0, width=120, stretch=tk.NO)
        for column in tree["columns"]:
            tree.heading(column, text=column)
            tree.column(column, minwidth=0, width=93, stretch=tk.NO)
        for movie in movie_data:
            tree.insert("", "end", text=movie[9], values=movie[1:])
        #for movie in movie_data:
        #    tree.insert("", "end", values=(movie[1], movie[2], movie[3], movie[4], movie[5], movie[6], movie[7], movie[8]))
        tree.grid(row=0, column=0, sticky="nsew")
        movie_frame.grid_rowconfigure(0, weight=1)
        movie_frame.grid_columnconfigure(0, weight=1)


# Update movie details in the database
def update_movie_data(parent):
    def update_movie():
        movie_name = movie_name_entry.get()
        attribute = attribute_combo.get()
        new_value = new_value_entry.get()
        update_movie_details(movie_name, attribute, new_value)

    update_movie_frame = tk.Frame(parent)
    update_movie_frame.grid(row=0, column=0, sticky="nsew")

    # Movie Name
    movie_name_label = tk.Label(update_movie_frame, text="Movie Name:", font=("Times", 15, 'bold'))
    movie_name_label.grid(row=1, column=1, padx=10, pady=7, sticky="e")
    movie_name_entry = tk.Entry(update_movie_frame, font=("Times", 15))
    movie_name_entry.grid(row=1, column=2, padx=10, pady=5, sticky="w")

    # Attribute
    attribute_label = tk.Label(update_movie_frame, text="Attribute:", font=("Times", 15, 'bold'))
    attribute_label.grid(row=2, column=1, padx=10, pady=7, sticky="e")
    attributes = ["Description", "Director", "Language", "Producer", "Actor", "RunningTime", "Cinematography", "Production", "Type"]
    attribute_combo = ttk.Combobox(update_movie_frame, values=attributes, font=("Times", 15))
    attribute_combo.grid(row=2, column=2, padx=10, pady=5, sticky="w")

    # New Value
    new_value_label = tk.Label(update_movie_frame, text="New Value:", font=("Times", 15, 'bold'))
    new_value_label.grid(row=3, column=1, padx=10, pady=7, sticky="e")
    new_value_entry = tk.Entry(update_movie_frame, font=("Times", 15))
    new_value_entry.grid(row=3, column=2, padx=10, pady=5, sticky="w")

    # Update Button
    update_button = tk.Button(update_movie_frame, text="Update", font=("Times", 18, 'bold'), command=update_movie)
    update_button.grid(row=4, column=1, columnspan=2, padx=10, pady=10)

def add_movie_data(parent):
    add_movie_frame = tk.Frame(parent)
    add_movie_frame.grid(row=0, column=0, sticky="nsew")

    # Create labels and entry fields
    labels = ["Description:","Movie Name:", "Director:", "Language:", "Producer:", "Actor:", "Running Time:", "Cinematography:", "Production Company:", "Movie Type:"]
    entries = []

    for i, label_text in enumerate(labels):
        tk.Label(add_movie_frame, text=label_text, font=("Times", 15, 'bold')).grid(row=i+1, column=1, padx=10, pady=7, sticky="e")
        entry = tk.Entry(add_movie_frame, font=("Times", 15))
        entry.grid(row=i+1, column=2, padx=10, pady=5, sticky="w")
        entries.append(entry)

    # Adjust size of entry fields
    for entry in entries:
        entry.config(width=30)

    # Create Save button
    save_button = tk.Button(add_movie_frame, text="Add", font=("Times", 18, 'bold'), command=lambda: save_movie_details(*[entry.get() for entry in entries]))
    save_button.grid(row=len(labels)+1, column=1,  padx=10, pady=10)

def admin_main():
    parent = tk.Tk()
    parent.geometry("800x600")
    ft = tkFont.Font(family='Times', size=26)
    parent.title("Admin Module")

    nav_bar = tk.Frame(parent, bg="#9f2230", height=160)
    nav_bar.pack(fill=tk.X)

    theatre_name = tk.Button(nav_bar, text="Cinemagic", font=("MS Serif", 32, 'bold'), bg="#9f2230", bd=0, fg="white", command=lambda: open_main(parent))
    theatre_name.pack()

    btn_frame = tk.Frame(parent)

    ratio = tk.Button(btn_frame, text="Get Ratio", font=("Times", 12, 'bold'), command=lambda: get_ratio(booking_frame))
    ratio.pack(side=tk.LEFT)

    display_booking_btn = tk.Button(btn_frame, text="Display Booking Data", font=("Times", 12, 'bold'), command=lambda: display_booking_data(booking_frame, retrieve_booking_data()))
    display_booking_btn.pack(side=tk.LEFT)

    add_movie = tk.Button(btn_frame, text="Add Movie", font=("Times", 12, 'bold'), command=lambda: add_movie_data(booking_frame))
    add_movie.pack(side=tk.LEFT)

    update_movie = tk.Button(btn_frame, text="Update Movie", font=("Times", 12, 'bold'),command=lambda: update_movie_data(booking_frame))#, command=lambda: add_movie_data(booking_frame))
    update_movie.pack(side=tk.LEFT)

    delete_movie = tk.Button(btn_frame, text="Delete Movie Details", font=("Times", 12, 'bold'),command=lambda: delete_movie_data(booking_frame))#, command=lambda: add_movie_data(booking_frame))
    delete_movie.pack(side=tk.LEFT)

    view_movie = tk.Button(btn_frame, text="View Movie Details", font=("Times", 12, 'bold'),command=lambda: display_movie_data(booking_frame))#, command=lambda: add_movie_data(booking_frame))
    view_movie.pack(side=tk.LEFT)

    btn_frame.pack()

    data_frame = tk.Frame(parent)
    data_frame.pack(expand=True, fill="both")

    booking_frame = tk.Frame(data_frame)
    booking_frame.grid(row=0, column=0, sticky="nsew")

    parent.mainloop()

if __name__ == "__main__":
    admin_main()
