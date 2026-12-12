# Cinemagic - Movie Ticket Booking System

A desktop movie booking app built with Python + Tkinter + SQLite.

## Run
```
pip install -r requirements.txt
python main.py
```
No database server needed - `cinemagic.db` is created automatically on first run
(movies and the next 3 days of shows are added for you).

## Admin login (first run)
Click **Admin** in the top bar (next to Login). First-run account: `admin@cinemagic.com` / `admin123`.
You are asked to change this password the first time you sign in. After that the **Admin Panel** button
appears in the top bar. Customer accounts cannot sign in on the admin page.

## Using an existing cinemagic.db
Copy your old `cinemagic.db` next to `main.py`. It is upgraded automatically on start-up (admin role, new movie columns, show clean-up); existing users, bookings and seats are kept.

## Features
### Customers
- Search movies by title, language or actor
- My Account (click "Hi, Name"): change your password
- Register / login (passwords hashed with scrypt, email is the login ID)
- Browse movies; full details page (cast, director, producer, cinematography, production, trailer)
- Choose date, show, language and 2D/3D, then pick seats on a per-show seat map
- Tiered pricing (Silver / Gold / Platinum), max 10 seats per booking
- Double booking is impossible (database UNIQUE constraint + one transaction)
- Ticket shown on a golden ticket image; My Tickets to view or cancel (seats are released)
- If you're logged out when you confirm, you log in and return to the same seats

### Admin
- **Dashboard**: tickets sold, revenue and share per movie, with a revenue bar chart (the old "Get Ratio")
- **All Bookings**: every customer's bookings, filter by Confirmed / Cancelled
- **Shows**: add shows (only the languages / types the movie has), change a show's base price, remove or restore a show (refused while it has confirmed bookings)
- **All Bookings** can also cancel any customer's booking (seats are released)
- **Movies**: add a movie (with poster upload), edit every field, hide / show it.
  Movies are hidden, not deleted, so tickets already sold stay valid.

## Project layout
```
main.py        entry point
app.py         main window, navbar, page switching, login session
db.py          ALL database code (schema, seed data, auth, booking, admin queries)
theme.py       colours, fonts, FlatButton, image + scroll helpers
pages/         home, movie, booking, auth, tickets, about, admin
assets/        posters, trailer, images
```
