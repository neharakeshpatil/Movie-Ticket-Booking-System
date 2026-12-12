import tkinter as tk

def open_main(parent):
    parent.destroy()  # Close the current window
    import main  # Import main module here to avoid circular import issues
    main.main()

def main():
    parent = tk.Tk()
    parent.geometry("800x600")
    #ft = tkFont.Font(family='Times', size=26)
    parent.title("Registration Form")

    nav_bar = tk.Frame(parent , bg="#9f2230", height=160)
    nav_bar.pack(fill=tk.X)

    theatre_name = tk.Button(nav_bar, text="Cinemagic", font=(" MS Serif", 32, 'bold'), bg="#9f2230",bd=0, fg="white",command=lambda parent=parent: open_main(parent))
    theatre_name.pack(side=tk.LEFT, padx=30)

    about_us = tk.Button(nav_bar, text="About Us", font=("Times", 16), bg="#9f2230", fg="white",bd=0)
    about_us.pack(side=tk.LEFT, padx=15)

    book_ticket = tk.Button(nav_bar, text="Book Ticket", font=("Times", 16), bg="#9f2230", fg="white",bd=0)
    book_ticket.pack(side=tk.LEFT, padx=15)

    cancel = tk.Button(nav_bar, text="Cancel Ticket", font=("Times", 16), bg="#9f2230", fg="white",bd=0)
    cancel.pack(side=tk.LEFT, padx=15)

    about_label = tk.Label(parent, text="Welcome to Cinemagic Theatre!", font=("Helvetica", 18, "bold")) 
    about_label.place(x=220, y=100)
    
    about_text = """
    Established in 2005, Cinemagic Theatre has been a beacon for movie enthusiasts, delivering top-notch 
    cinematic experiences. Our commitment to excellence is evident in our state-of-the-art facilities and 
    diverse film selection, ensuring every visit is unforgettable. With a focus on providing the best in 
    audiovisual quality and customer service, we invite you to join us and immerse yourself in the magic of
     the movies. Whether it's action-packed blockbusters, heartwarming dramas, or captivating documentaries, 
     Cinemagic promises to captivate audiences of all ages and tastes.
    """
    about_text_label = tk.Label(parent, text=about_text, font=("Times", 13))
    about_text_label.place(y=130)
    
    about_text2 = """At Cinemagic Theatre, we specialize in private screenings, tailoring each experience to your desires. Whether
     it's an old classic or a cherished favorite, our exclusive setting ensures an unforgettable cinematic journey.
    We offer customizable features such as themed decorations and interactive activities to enhance your event. 
     Let us bring your vision to life at Cinemagic Theatre.
    """
    about_text_label2 = tk.Label(parent, text=about_text2, font=("Times", 13))
    about_text_label2.place(y=330)

    # Footer - Contact Information
    footer = tk.Frame(parent, bg="#9f2230", height=100)
    footer.pack(side=tk.BOTTOM, fill=tk.X)

    contact_info_text = """
    Address:
    CineMagic Cinema Hall, Mahatma Gandhi Rd, opposite Shaan Cinema, Vishnu Prasad Society, Navpada,
     Vile Parle East, Vile Parle, Mumbai, Maharashtra 400057

    Contact Us:
     Instagram - @cinemagictheatre    |    Phone - +91 123-456-7890    |    Email - info@cinemagic.com
     """
    contact_info_label = tk.Label(footer, text=contact_info_text, font=("Helvetica", 12), fg="white", bg="#9f2230")
    contact_info_label.pack(side=tk.BOTTOM)#, padx=10, pady=5, anchor="e")

    
    parent.mainloop()

if __name__ == "__main__":
    main()