import tkinter as tk
from itertools import cycle
from PIL import Image, ImageTk

images = ["harrypotter1.jpg", "uri.jpg", "bb2.jpg", "msdhoni1.jpg"]
photos = cycle(ImageTk.PhotoImage(Image.open(image)) for image in images)

def slideShow():
    img = next(photos)
    displayCanvas.config(image=img)
    displayCanvas.image = img  # Keep a reference to avoid garbage collection
    slideshow_window.after(1000, slideShow)  # 1 second

slideshow_window = tk.Toplevel()
slideshow_window.overrideredirect(True)
slideshow_window.geometry('%dx%d' % (640, 480))
displayCanvas = tk.Label(slideshow_window)
displayCanvas.pack()
slideShow()  # Start slideshow
slideshow_window.mainloop()
