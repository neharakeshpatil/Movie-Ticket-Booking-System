import tkinter as tk
from tkinter import simpledialog, messagebox
from PIL import Image, ImageTk
import viewmovie
import cancelTicket
import bookingForm
import aboutus
import aadmin
import Login

def open_aboutus(parent):
    parent.destroy()  # Close the main window
    aboutus.main()  # Open the viewmovie window

def open_cancelTicket(parent):
    parent.destroy()  # Close the main window
    cancelTicket.main()  # Open the viewmovie window

def open_bookTicket(parent):
    parent.destroy()  # Close the main window
    Login.main()   # Open the viewmovie window

def open_viewmovie(parent):
    parent.destroy()  # Close the main window
    viewmovie.main()  # Open the viewmovie window

def open_admin(parent):
    login_info = simpledialog.askstring("Admin Login", "Enter Password: ",show="*")

    # Check if password is correct
    if login_info == "2510":
        parent.destroy()  # Close the main window
        aadmin.admin_main()  # Open the admin module
        return  # Exit the function if login successful

    # Display an error message if credentials are incorrect or if cancelled
    messagebox.showerror("Login Error", "Incorrect password. Please try again.")

def main():
    parent = tk.Tk()
    parent.geometry("800x600")
    parent.title("CineMagic")

    # Navigation bar
    nav_bar = tk.Frame(parent, bg="#9f2230", height=160)
    nav_bar.pack(fill=tk.X)

    theatre_name = tk.Button(nav_bar, text="Cinemagic", font=("MS Serif", 32, 'bold'), bg="#9f2230", bd=0, fg="white")
    theatre_name.pack(side=tk.LEFT, padx=30)

    about_us = tk.Button(nav_bar, text="About Us", font=("Times", 16), bg="#9f2230", fg="white", bd=0,command=lambda parent=parent:open_aboutus(parent))
    about_us.pack(side=tk.LEFT, padx=15)

    book_ticket = tk.Button(nav_bar, text="Book Ticket", font=("Times", 16), bg="#9f2230", fg="white", bd=0,command=lambda parent=parent:open_bookTicket(parent))
    book_ticket.pack(side=tk.LEFT, padx=15)

    cancel = tk.Button(nav_bar, text="Cancel Ticket", font=("Times", 16), bg="#9f2230", fg="white", bd=0,command=lambda parent=parent: open_cancelTicket(parent))
    cancel.pack(side=tk.LEFT, padx=15)

    admin = tk.Button(nav_bar, text="Admin", font=("Times", 16), bg="#9f2230", fg="white", bd=0,command=lambda parent=parent: open_admin(parent))
    admin.pack(side=tk.LEFT, padx=15)

    image_path = "harrypotter1.jpg"
    image = Image.open(image_path)
    photo_image = ImageTk.PhotoImage(image)
    image1 = tk.Label(parent, image=photo_image)
    image1.place(x=10, y=110, width=240, height=165)
    movie1 = tk.Button(parent, text="Harry Potter", bd=0, font=("Times", 15), command=lambda: open_viewmovie(parent))
    movie1.place(x=65, y=275)

    image_path2 = "uri.jpg"
    image2 = Image.open(image_path2)
    photo_image2 = ImageTk.PhotoImage(image2)
    image_label2 = tk.Label(parent, image=photo_image2)
    image_label2.place(x=280,y=110,width=240,height=165)
    movie2 = tk.Button(parent, text="Uri:The Surgical Strike",bd=0, font=("Times", 15),command=lambda: open_viewmovie(parent))
    movie2.place(x=295, y=275)

    image_path3 = "bb2.jpg"
    image3 = Image.open(image_path3)
    photo_image3 = ImageTk.PhotoImage(image3)
    image_label3 = tk.Label(parent, image=photo_image3)
    image_label3.place(x=545,y=110,width=240,height=165)
    movie3 = tk.Button(parent, text="Bhool Bhulaiyaa 2",bd=0, font=("Times", 15),command=lambda: open_viewmovie(parent))
    movie3.place(x=575, y=275)

    image_path4 = "msdhoni1.jpg"
    image4 = Image.open(image_path4)
    photo_image4 = ImageTk.PhotoImage(image4)
    image_label4 = tk.Label(parent, image=photo_image4)
    image_label4.place(x=10,y=350,width=240,height=165)
    movie4 = tk.Button(parent, text="MS Dhoni:The Untold Story",bd=0, font=("Times", 15),command=lambda: open_viewmovie(parent))
    movie4.place(x=6, y=515)

    image_path5 = "3idiots.jpg"
    image5 = Image.open(image_path5)
    photo_image5 = ImageTk.PhotoImage(image5)
    image_label5 = tk.Label(parent, image=photo_image5)
    image_label5.place(x=280,y=350,width=240,height=165)
    movie5 = tk.Button(parent, text="3 Idiots",bd=0, font=("Times", 15),command=lambda: open_viewmovie(parent))
    movie5.place(x=360, y=515)

    image_path6 = "shershah.jpg"
    image6 = Image.open(image_path6)
    photo_image6 = ImageTk.PhotoImage(image6)
    image_label6 = tk.Label(parent, image=photo_image6)
    image_label6.place(x=545,y=350,width=240,height=165)
    movie6 = tk.Button(parent, text="Shershah",bd=0, font=("Times", 15),command=lambda: open_viewmovie(parent))
    movie6.place(x=605, y=515)

    parent.mainloop()

if __name__ == "__main__":
    main()
