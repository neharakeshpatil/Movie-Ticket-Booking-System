import tkinter as tk
from tkinter import messagebox
import tkinter.font as tkFont
from PIL import Image, ImageTk
import Login
import cv2
import mysql.connector

def open_main(root):
    root.destroy()  # Close the current window
    import main  # Import main module here to avoid circular import issues
    main.main()
    
def open_login(parent):
    parent.destroy()  # Close the viewmovie window
    Login.main()  # Open the login window

def play_video(parent):
    video_path = "harry.mp4"  # Path to your video file
    cap = cv2.VideoCapture(video_path)

    # Get the dimensions of the video
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    # Create a label to display the video
    video_label = tk.Label(parent)
    video_label.place(x=10, y=110, width=300, height=400)  # Adjust position and size as needed

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame = Image.fromarray(frame)
        frame = ImageTk.PhotoImage(frame)
        video_label.config(image=frame)
        video_label.image = frame
        parent.update()

    cap.release()

def fetch_movie_details():
    # Connect to the MySQL database
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",  # Replace with your MySQL password
            database="ticketbooking"
        )
        if connection.is_connected():
            cursor = connection.cursor()
            cursor.execute("SELECT * FROM movie WHERE movie_name = 'Harry Potter'")
            movie_data = cursor.fetchone()
            return movie_data
    except mysql.connector.Error as error:
        print("Error while connecting to MySQL", error)
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

def main():
    parent = tk.Tk()
    parent.geometry("800x600")
    ft = tkFont.Font(family='Times', size=26)
    parent.title("View Movie - Harry Potter")

    nav_bar = tk.Frame(parent, bg="#9f2230", height=160)
    nav_bar.pack(fill=tk.X)

    theatre_name = tk.Button(nav_bar, text="Cinemagic", font=(" MS Serif", 32, 'bold'), bg="#9f2230", bd=0, fg="white",command=lambda: open_main(parent))
    theatre_name.pack(side=tk.LEFT, padx=30)

    about_us = tk.Button(nav_bar, text="About Us", font=("Times", 16), bg="#9f2230", fg="white", bd=0)
    about_us.pack(side=tk.LEFT, padx=15)

    book_ticket = tk.Button(nav_bar, text="Book Ticket", font=("Times", 16), bg="#9f2230", fg="white", bd=0)
    book_ticket.pack(side=tk.LEFT, padx=15)

    cancel = tk.Button(nav_bar, text="Cancel Ticket", font=("Times", 16), bg="#9f2230", fg="white", bd=0)
    cancel.pack(side=tk.LEFT, padx=15)

    # Fetch movie details from the database
    movie_data = fetch_movie_details()

    image_path = "harrypotter.webp"
    image = Image.open(image_path)
    photo_image = ImageTk.PhotoImage(image)

    image_label = tk.Label(parent, image=photo_image)
    image_label.place(x=10, y=110, width=300, height=400)

    movie_name = tk.Label(parent, text="Harry Potter", font=(" MS Serif", 22, 'bold'))
    movie_name.place(x=70, y=515)

    # Display movie details fetched from the database
    if movie_data:
        movie_desc = tk.Label(parent, text=movie_data[1], font=("bold", 13), wraplength=400)
        movie_desc.place(x=320, y=115)

        movie_actors = tk.Label(parent, text="Actor: " + movie_data[6], font=("bold", 13))
        movie_actors.place(x=320, y=240)

        movie_director = tk.Label(parent, text="Directed By: " + movie_data[3], font=("bold", 13))
        movie_director.place(x=320, y=270)

        movie_pro = tk.Label(parent, text="Produced By: " + movie_data[5], font=("bold", 13))
        movie_pro.place(x=320, y=300)

        movie_time = tk.Label(parent, text="Running Time: " + movie_data[7], font=("bold", 13))
        movie_time.place(x=320, y=330)

        movie_cine = tk.Label(parent, text="Cinematography: " + movie_data[8], font=("bold", 13))
        movie_cine.place(x=320, y=360)

        movie_procom = tk.Label(parent, text="Production companies: " + movie_data[9], font=("bold", 13))
        movie_procom.place(x=320, y=390)

        movie_lan = tk.Label(parent, text="Language: " + movie_data[4], font=("bold", 13))
        movie_lan.place(x=320, y=420)

        movie_type = tk.Label(parent, text="Type: " + movie_data[10], font=("bold", 13))
        movie_type.place(x=320, y=450)

    else:
        messagebox.showerror("Error", "Failed to fetch movie details from the database.")

    book_button2 = tk.Button(parent, text='Book', bg='#9f2230', fg='white', font=("Arial", 18), command=lambda: open_login(parent))
    book_button2.place(x=500, y=515)

    # Play the video above the image
    play_video(parent)

    parent.mainloop()

if __name__ == "__main__":
    main()
