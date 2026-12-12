"""Database layer for Cinemagic (SQLite - no server needed, ships with Python).

All SQL lives here so the GUI code never touches the database directly.
"""
import hashlib
import hmac
import os
import re
import sqlite3
from datetime import date, datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cinemagic.db")

SLOTS = {1: ("9AM - 12PM", 9), 2: ("1PM - 4PM", 13), 3: ("7PM - 10PM", 19)}
ROWS = "ABCDEFGHI"
SEATS_PER_ROW = 12
MAX_SEATS_PER_BOOKING = 10
DAYS_AHEAD = 3  # how many days of shows are available (today + N-1)

# row -> (tier name, price multiplier)
TIERS = {}
for _r in "ABC":
    TIERS[_r] = ("Silver", 1.0)
for _r in "DEFG":
    TIERS[_r] = ("Gold", 1.3)
for _r in "HI":
    TIERS[_r] = ("Platinum", 1.6)

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name     TEXT NOT NULL,
    email         TEXT NOT NULL UNIQUE,
    gender        TEXT,
    age           INTEGER,
    password_hash TEXT NOT NULL,
    role          TEXT NOT NULL DEFAULT 'customer',   -- customer / admin
    created_at    TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);
CREATE TABLE IF NOT EXISTS movies (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    title       TEXT NOT NULL UNIQUE,
    description TEXT,
    actors      TEXT,
    director    TEXT,
    runtime     INTEGER,
    languages   TEXT,
    poster      TEXT,
    trailer     TEXT,
    producer    TEXT,
    cinematography TEXT,
    production  TEXT,
    formats     TEXT NOT NULL DEFAULT '2D',
    active      INTEGER NOT NULL DEFAULT 1          -- 0 = hidden from customers
);
CREATE TABLE IF NOT EXISTS shows (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    movie_id  INTEGER NOT NULL REFERENCES movies(id),
    show_date TEXT NOT NULL,            -- YYYY-MM-DD
    slot      INTEGER NOT NULL,         -- key of SLOTS
    language  TEXT NOT NULL,
    format    TEXT NOT NULL,            -- 2D / 3D
    base_price INTEGER NOT NULL,
    active    INTEGER NOT NULL DEFAULT 1,       -- 0 = removed by the admin
    UNIQUE (movie_id, show_date, slot, language, format)
);
CREATE TABLE IF NOT EXISTS bookings (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER NOT NULL REFERENCES users(id),
    show_id    INTEGER NOT NULL REFERENCES shows(id),
    total      INTEGER NOT NULL,
    status     TEXT NOT NULL DEFAULT 'confirmed',   -- confirmed / cancelled
    created_at TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);
-- One row per booked seat. UNIQUE(show_id, seat) is what makes double booking
-- impossible, even if two people click the same seat at the same moment.
CREATE TABLE IF NOT EXISTS booking_seats (
    booking_id INTEGER NOT NULL REFERENCES bookings(id) ON DELETE CASCADE,
    show_id    INTEGER NOT NULL REFERENCES shows(id),
    seat       TEXT NOT NULL,
    UNIQUE (show_id, seat)
);
"""

MOVIES = [
    # title, poster, trailer, runtime, languages, director, actors, description
    ("Harry Potter", "harrypotter1.jpg", "harry.mp4", 152, "Hindi,English",
     "Chris Columbus, Alfonso Cuaron, David Yates",
     "Daniel Radcliffe, Emma Watson, Rupert Grint",
     "Based on J. K. Rowling's novels, the Harry Potter film series follows a young wizard "
     "and his friends at Hogwarts as they face the dark wizard Lord Voldemort."),
    ("Uri: The Surgical Strike", "uri.jpg", None, 138, "Hindi",
     "Aditya Dhar", "Vicky Kaushal, Yami Gautam, Paresh Rawal",
     "Indian special forces carry out a covert cross-border operation in response to a "
     "terrorist attack on an army base."),
    ("Bhool Bhulaiyaa 2", "bb2.jpg", None, 143, "Hindi",
     "Anees Bazmee", "Kartik Aaryan, Kiara Advani, Tabu",
     "A horror-comedy where a man pretending to be a psychic must deal with a haunted "
     "mansion and its secret."),
    ("MS Dhoni: The Untold Story", "msdhoni1.jpg", None, 184, "Hindi,Marathi",
     "Neeraj Pandey", "Sushant Singh Rajput, Kiara Advani, Anupam Kher",
     "The life story of Indian cricket captain Mahendra Singh Dhoni, from a small-town "
     "boy to a World Cup winner."),
    ("3 Idiots", "3idiots.jpg", None, 170, "Hindi,English",
     "Rajkumar Hirani", "Aamir Khan, R. Madhavan, Sharman Joshi",
     "Three engineering students navigate friendship, pressure and the question of what "
     "an education is really for."),
    ("Shershaah", "shershah.jpg", None, 135, "Hindi",
     "Vishnuvardhan", "Sidharth Malhotra, Kiara Advani",
     "The story of Captain Vikram Batra, a Kargil War hero awarded the Param Vir Chakra."),
]


# producer, cinematography, production company, formats
EXTRA = {
    "Harry Potter": ("David Heyman, Chris Columbus, Mark Radcliffe", "John Seale",
                     "Warner Bros. Pictures, Heyday Films", "2D,3D"),
    "Uri: The Surgical Strike": ("Ronnie Screwvala", "Mitesh Mirchandani",
                                 "RSVP Movies", "2D"),
    "Bhool Bhulaiyaa 2": ("Bhushan Kumar, Murad Khetani", "Manu Anand",
                          "T-Series, Cine1 Studios", "2D"),
    "MS Dhoni: The Untold Story": ("Arun Pandey", "Sudeep Chatterjee",
                                   "Fox Star Studios", "2D"),
    "3 Idiots": ("Vidhu Vinod Chopra", "C. K. Muraleedharan",
                 "Vinod Chopra Films", "2D"),
    "Shershaah": ("Hiroo Yash Johar, Karan Johar", "Kamaljeet Negi",
                  "Dharma Productions, Kaash Entertainment", "2D"),
}
NEW_MOVIE_COLUMNS = {"producer": "TEXT", "cinematography": "TEXT", "production": "TEXT",
                     "formats": "TEXT NOT NULL DEFAULT '2D'",
                     "active": "INTEGER NOT NULL DEFAULT 1"}
ADMIN_EMAIL = "admin@cinemagic.com"
ADMIN_PASSWORD = "admin123"      # first-run default: change it before sharing the app


# --------------------------------------------------------------------------- connection
class _Conn(sqlite3.Connection):
    """`with connect() as conn:` now commits/rolls back AND closes the connection.
    (Plain sqlite3 only commits, so every connection used to be left open.)"""

    def __exit__(self, *exc):
        try:
            return super().__exit__(*exc)
        finally:
            self.close()


def connect():
    conn = sqlite3.connect(DB_PATH, timeout=10, factory=_Conn)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create tables, seed movies on first run, and make sure upcoming shows exist."""
    with connect() as conn:
        conn.executescript(SCHEMA)
        if conn.execute("SELECT COUNT(*) FROM movies").fetchone()[0] == 0:
            for title, poster, trailer, runtime, langs, director, actors, desc in MOVIES:
                conn.execute(
                    "INSERT INTO movies (title, description, actors, director, runtime, "
                    "languages, poster, trailer) VALUES (?,?,?,?,?,?,?,?)",
                    (title, desc, actors, director, runtime, langs, poster, trailer))
        # databases created by an older version don't have the newer columns yet
        have = {r["name"] for r in conn.execute("PRAGMA table_info(movies)")}
        if "role" not in {r["name"] for r in conn.execute("PRAGMA table_info(users)")}:
            conn.execute("ALTER TABLE users ADD COLUMN role TEXT NOT NULL DEFAULT 'customer'")
        if "active" not in {r["name"] for r in conn.execute("PRAGMA table_info(shows)")}:
            conn.execute("ALTER TABLE shows ADD COLUMN active INTEGER NOT NULL DEFAULT 1")
        for col, kind in NEW_MOVIE_COLUMNS.items():
            if col not in have:
                conn.execute(f"ALTER TABLE movies ADD COLUMN {col} {kind}")
        for title, (prod, cine, company, fmts) in EXTRA.items():
            conn.execute("UPDATE movies SET producer=?, cinematography=?, production=?, formats=? "
                         "WHERE title=? AND producer IS NULL", (prod, cine, company, fmts, title))
        if not conn.execute("SELECT 1 FROM users WHERE role = 'admin'").fetchone():
            conn.execute(
                "INSERT OR IGNORE INTO users (full_name, email, gender, age, password_hash, role) "
                "VALUES ('Administrator', ?, 'Other', 30, ?, 'admin')",
                (ADMIN_EMAIL, hash_password(ADMIN_PASSWORD)))
        _tidy_old_shows(conn)
        _generate_shows(conn)


_NO_BOOKINGS = "NOT EXISTS (SELECT 1 FROM bookings b WHERE b.show_id = {t}.id)"
_FORMAT_OK = ("instr(',' || (SELECT formats FROM movies m WHERE m.id = {t}.movie_id) || ',', "
              "',' || {t}.format || ',') > 0")


def _tidy_old_shows(conn):
    """Repair shows made by older versions. Safe to run every start-up, and it never
    touches a show that has bookings, so no customer's seats can disappear."""
    # a) an empty copy of a show whose original (with bookings) has an out-of-date format
    conn.execute(
        "UPDATE shows SET active = 0 WHERE active = 1 AND " + _NO_BOOKINGS.format(t="shows") +
        " AND EXISTS (SELECT 1 FROM shows o WHERE o.id <> shows.id AND o.active = 1 "
        " AND o.movie_id = shows.movie_id AND o.show_date = shows.show_date AND o.slot = shows.slot "
        " AND o.language = shows.language AND NOT EXISTS (SELECT 1 FROM bookings b WHERE b.show_id = shows.id)"
        " AND EXISTS (SELECT 1 FROM bookings b WHERE b.show_id = o.id) AND NOT (" +
        _FORMAT_OK.format(t="o") + "))")
    # b) an empty show whose format the movie doesn't have
    conn.execute(
        "UPDATE shows SET active = 0 WHERE active = 1 AND " + _NO_BOOKINGS.format(t="shows") +
        " AND NOT (" + _FORMAT_OK.format(t="shows") + ")")


def _generate_shows(conn):
    """Create shows for today .. today+DAYS_AHEAD-1 (idempotent)."""
    movies = conn.execute("SELECT id, languages, formats FROM movies").fetchall()
    for day in range(DAYS_AHEAD):
        d = (date.today() + timedelta(days=day)).isoformat()
        for m in movies:
            langs = m["languages"].split(",")
            for slot in SLOTS:
                lang = langs[(slot + m["id"]) % len(langs)]
                fmts = m["formats"].split(",")
                fmt = fmts[(slot + m["id"]) % len(fmts)]
                price = 200 + (50 if fmt == "3D" else 0)
                # one automatic show per movie/day/slot. Without this check, an older
                # database (whose shows were made with a different rule) got a second,
                # empty show next to the original one, and the booked seats looked free.
                if conn.execute("SELECT 1 FROM shows WHERE movie_id=? AND show_date=? AND slot=?",
                                (m["id"], d, slot)).fetchone():
                    continue
                conn.execute(
                    "INSERT OR IGNORE INTO shows (movie_id, show_date, slot, language, "
                    "format, base_price) VALUES (?,?,?,?,?,?)",
                    (m["id"], d, slot, lang, fmt, price))


# --------------------------------------------------------------------------- passwords
def hash_password(password, salt=None):
    """scrypt (stdlib) with a random salt. Stored as 'salt$hash' in hex."""
    salt = salt or os.urandom(16)
    h = hashlib.scrypt(password.encode(), salt=salt, n=2 ** 14, r=8, p=1)
    return salt.hex() + "$" + h.hex()


def verify_password(password, stored):
    salt_hex, hash_hex = stored.split("$")
    candidate = hash_password(password, bytes.fromhex(salt_hex)).split("$")[1]
    return hmac.compare_digest(candidate, hash_hex)


# --------------------------------------------------------------------------- users
class DBError(Exception):
    """Raised with a user-friendly message."""


EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def register_user(full_name, email, gender, age, password, password2):
    full_name, email = full_name.strip(), email.strip().lower()
    if not full_name:
        raise DBError("Please enter your full name.")
    if not EMAIL_RE.match(email):
        raise DBError("Please enter a valid email address.")
    if gender not in ("Male", "Female", "Other"):
        raise DBError("Please select a gender.")
    try:
        age = int(age)
        if not 5 <= age <= 120:
            raise ValueError
    except ValueError:
        raise DBError("Age must be a number between 5 and 120.")
    if len(password) < 6:
        raise DBError("Password must be at least 6 characters.")
    if password != password2:
        raise DBError("Passwords do not match.")
    try:
        with connect() as conn:
            conn.execute(
                "INSERT INTO users (full_name, email, gender, age, password_hash) "
                "VALUES (?,?,?,?,?)",
                (full_name, email, gender, age, hash_password(password)))
    except sqlite3.IntegrityError:
        raise DBError("An account with this email already exists.")


def get_user_by_email(email):
    with connect() as conn:
        return conn.execute("SELECT * FROM users WHERE email = ?", (email.strip().lower(),)).fetchone()


def login_user(email, password):
    """Return the user row, or raise DBError. Same message for both failures."""
    with connect() as conn:
        user = conn.execute("SELECT * FROM users WHERE email = ?",
                            (email.strip().lower(),)).fetchone()
    if not user or not verify_password(password, user["password_hash"]):
        raise DBError("Invalid email or password.")
    return user


# --------------------------------------------------------------------------- movies / shows
def get_movies(include_hidden=False):
    with connect() as conn:
        where = "" if include_hidden else "WHERE active = 1"
        return conn.execute(f"SELECT * FROM movies {where} ORDER BY id").fetchall()


def get_movie(movie_id):
    with connect() as conn:
        return conn.execute("SELECT * FROM movies WHERE id = ?", (movie_id,)).fetchone()


def get_shows(movie_id):
    """Upcoming shows (past slots today are hidden), ordered by date and time."""
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM shows WHERE movie_id = ? AND show_date >= ? AND active = 1 "
            "ORDER BY show_date, slot", (movie_id, date.today().isoformat())).fetchall()
    return [r for r in rows if show_start(r) > datetime.now()]


def get_show(show_id):
    with connect() as conn:
        return conn.execute(
            "SELECT s.*, m.title FROM shows s JOIN movies m ON m.id = s.movie_id "
            "WHERE s.id = ?", (show_id,)).fetchone()


def show_start(show):
    d = datetime.strptime(show["show_date"], "%Y-%m-%d")
    return d.replace(hour=SLOTS[show["slot"]][1])


def slot_label(slot):
    return SLOTS[slot][0]


def booked_seats(show_id):
    with connect() as conn:
        return {r["seat"] for r in conn.execute(
            "SELECT seat FROM booking_seats WHERE show_id = ?", (show_id,))}


def seat_price(show, seat):
    return round(show["base_price"] * TIERS[seat[0]][1])


# --------------------------------------------------------------------------- bookings
def create_booking(user_id, show_id, seats):
    """Book all seats in ONE transaction. Returns the new booking id.

    If any seat was taken in the meantime, nothing is saved (all-or-nothing).
    """
    if not seats:
        raise DBError("Please select at least one seat.")
    if len(seats) > MAX_SEATS_PER_BOOKING:
        raise DBError(f"You can book at most {MAX_SEATS_PER_BOOKING} seats at a time.")
    show = get_show(show_id)
    if show is None or not show["active"] or show_start(show) <= datetime.now():
        raise DBError("This show is no longer available.")
    total = sum(seat_price(show, s) for s in seats)
    conn = connect()
    try:
        conn.execute("BEGIN IMMEDIATE")
        cur = conn.execute("INSERT INTO bookings (user_id, show_id, total) VALUES (?,?,?)",
                           (user_id, show_id, total))
        booking_id = cur.lastrowid
        conn.executemany(
            "INSERT INTO booking_seats (booking_id, show_id, seat) VALUES (?,?,?)",
            [(booking_id, show_id, s) for s in seats])
        conn.commit()
        return booking_id
    except sqlite3.IntegrityError:
        conn.rollback()
        raise DBError("Sorry, one of those seats was just booked by someone else. "
                      "Please pick again.")
    finally:
        conn.close()


def get_user_bookings(user_id):
    with connect() as conn:
        rows = conn.execute(
            "SELECT b.id, b.total, b.status, b.created_at, s.show_date, s.slot, s.language, "
            "s.format, m.title, "
            "(SELECT group_concat(seat, ', ') FROM "
            "   (SELECT seat FROM booking_seats WHERE booking_id = b.id ORDER BY seat)) AS seats "
            "FROM bookings b JOIN shows s ON s.id = b.show_id "
            "JOIN movies m ON m.id = s.movie_id WHERE b.user_id = ? "
            "ORDER BY b.id DESC", (user_id,)).fetchall()
    return rows


def get_booking(booking_id, user_id):
    for b in get_user_bookings(user_id):
        if b["id"] == booking_id:
            return b
    return None


def cancel_booking(booking_id, user_id):
    """Cancel a booking (only the owner, only before the show starts). Frees the seats."""
    with connect() as conn:
        row = conn.execute(
            "SELECT b.status, s.show_date, s.slot FROM bookings b "
            "JOIN shows s ON s.id = b.show_id WHERE b.id = ? AND b.user_id = ?",
            (booking_id, user_id)).fetchone()
        if row is None:
            raise DBError("Booking not found.")
        if row["status"] == "cancelled":
            raise DBError("This booking is already cancelled.")
        if show_start(row) <= datetime.now():
            raise DBError("This show has already started - it can no longer be cancelled.")
        conn.execute("UPDATE bookings SET status = 'cancelled' WHERE id = ?", (booking_id,))
        conn.execute("DELETE FROM booking_seats WHERE booking_id = ?", (booking_id,))


# --------------------------------------------------------------------------- admin
MOVIE_KEYS = ("title", "description", "actors", "director", "producer", "cinematography",
              "production", "runtime", "languages", "formats", "poster", "trailer")


def _clean_movie(data):
    """Check the admin's form input. Returns clean values or raises DBError."""
    d = {k: str(data.get(k) or "").strip() for k in MOVIE_KEYS}
    if not d["title"]:
        raise DBError("Please enter the movie name.")
    if not d["description"]:
        raise DBError("Please enter a description.")
    try:
        d["runtime"] = int(d["runtime"])
        if not 1 <= d["runtime"] <= 400:
            raise ValueError
    except ValueError:
        raise DBError("Running time must be a number of minutes (1-400).")
    langs = [x.strip().title() for x in d["languages"].split(",") if x.strip()]
    if not langs:
        raise DBError("Please enter at least one language, e.g. Hindi, English.")
    fmts = {x.strip().upper() for x in d["formats"].split(",") if x.strip()}
    if not fmts or not fmts <= {"2D", "3D"}:
        raise DBError("Please tick at least one type (2D / 3D).")
    if not d["poster"] or not os.path.exists(os.path.join(os.path.dirname(DB_PATH), "assets", d["poster"])):
        raise DBError("Please choose a poster image.")
    d["languages"] = ",".join(langs)
    d["formats"] = ",".join(sorted(fmts))
    d["trailer"] = d["trailer"] or None
    return d


def add_movie(data):
    d = _clean_movie(data)
    try:
        with connect() as conn:
            cur = conn.execute(
                "INSERT INTO movies (title, description, actors, director, producer, cinematography, "
                "production, runtime, languages, formats, poster, trailer) "
                "VALUES (:title,:description,:actors,:director,:producer,:cinematography,"
                ":production,:runtime,:languages,:formats,:poster,:trailer)", d)
            _generate_shows(conn)          # so customers can book it straight away
            return cur.lastrowid
    except sqlite3.IntegrityError:
        raise DBError(f"A movie called '{d['title']}' already exists.")


def update_movie(movie_id, data):
    d = _clean_movie(data)
    d["id"] = movie_id
    try:
        with connect() as conn:
            conn.execute(
                "UPDATE movies SET title=:title, description=:description, actors=:actors, "
                "director=:director, producer=:producer, cinematography=:cinematography, "
                "production=:production, runtime=:runtime, languages=:languages, formats=:formats, "
                "poster=:poster, trailer=:trailer WHERE id=:id", d)
            _generate_shows(conn)
    except sqlite3.IntegrityError:
        raise DBError(f"A movie called '{d['title']}' already exists.")


def set_movie_active(movie_id, active):
    """Hide / show a movie. We hide instead of DELETE so customers' old
    tickets for it keep working."""
    with connect() as conn:
        conn.execute("UPDATE movies SET active = ? WHERE id = ?", (1 if active else 0, movie_id))


def admin_stats():
    """Per movie: bookings, tickets sold and revenue (confirmed bookings only)."""
    with connect() as conn:
        return conn.execute(
            "SELECT m.id, m.title, "
            " COUNT(CASE WHEN b.status = 'confirmed' THEN 1 END) AS bookings, "
            " COALESCE(SUM(CASE WHEN b.status = 'confirmed' THEN "
            "   (SELECT COUNT(*) FROM booking_seats bs WHERE bs.booking_id = b.id) END), 0) AS tickets, "
            " COALESCE(SUM(CASE WHEN b.status = 'confirmed' THEN b.total END), 0) AS revenue, "
            " COUNT(CASE WHEN b.status = 'cancelled' THEN 1 END) AS cancelled "
            "FROM movies m LEFT JOIN shows s ON s.movie_id = m.id "
            "LEFT JOIN bookings b ON b.show_id = s.id "
            "GROUP BY m.id ORDER BY revenue DESC, m.title").fetchall()


def admin_all_bookings():
    with connect() as conn:
        return conn.execute(
            "SELECT b.id, b.total, b.status, b.created_at, s.show_date, s.slot, s.language, "
            "s.format, m.title, u.full_name, u.email, "
            "(SELECT group_concat(seat, ', ') FROM "
            "   (SELECT seat FROM booking_seats WHERE booking_id = b.id ORDER BY seat)) AS seats "
            "FROM bookings b JOIN shows s ON s.id = b.show_id JOIN movies m ON m.id = s.movie_id "
            "JOIN users u ON u.id = b.user_id ORDER BY b.id DESC").fetchall()


def admin_cancel_booking(booking_id):
    """Admin version of cancel: any customer's booking, frees the seats."""
    with connect() as conn:
        row = conn.execute("SELECT status FROM bookings WHERE id = ?", (booking_id,)).fetchone()
        if row is None:
            raise DBError("Booking not found.")
        if row["status"] == "cancelled":
            raise DBError("This booking is already cancelled.")
        conn.execute("UPDATE bookings SET status = 'cancelled' WHERE id = ?", (booking_id,))
        conn.execute("DELETE FROM booking_seats WHERE booking_id = ?", (booking_id,))


def admin_shows():
    """All shows from today onwards, including removed ones (shown greyed out)."""
    with connect() as conn:
        return conn.execute(
            "SELECT s.*, m.title, "
            " (SELECT COUNT(*) FROM booking_seats bs WHERE bs.show_id = s.id) AS booked "
            "FROM shows s JOIN movies m ON m.id = s.movie_id WHERE s.show_date >= ? "
            "ORDER BY s.show_date, s.slot, m.title", (date.today().isoformat(),)).fetchall()


def _check_price(price):
    try:
        price = int(price)
        if not 50 <= price <= 2000:
            raise ValueError
    except (TypeError, ValueError):
        raise DBError("Base price must be a number between 50 and 2000.")
    return price


def admin_add_show(movie_id, show_date, slot, language, fmt, price):
    price = _check_price(price)
    movie = get_movie(movie_id)
    if movie is None:
        raise DBError("Please choose a movie.")
    if language not in movie["languages"].split(","):
        raise DBError(f"'{movie['title']}' is not available in {language}.")
    if fmt not in movie["formats"].split(","):
        raise DBError(f"'{movie['title']}' is not available in {fmt}.")
    if slot not in SLOTS:
        raise DBError("Please choose a show time.")
    try:
        start = datetime.strptime(show_date, "%Y-%m-%d").replace(hour=SLOTS[slot][1])
    except ValueError:
        raise DBError("Please choose a date.")
    if start <= datetime.now():
        raise DBError("That show time has already passed.")
    with connect() as conn:
        old = conn.execute(
            "SELECT id, active FROM shows WHERE movie_id=? AND show_date=? AND slot=? "
            "AND language=? AND format=?", (movie_id, show_date, slot, language, fmt)).fetchone()
        if old and old["active"]:
            raise DBError("That show already exists.")
        if old:                                    # bring a removed show back
            conn.execute("UPDATE shows SET active = 1, base_price = ? WHERE id = ?", (price, old["id"]))
        else:
            conn.execute("INSERT INTO shows (movie_id, show_date, slot, language, format, base_price) "
                         "VALUES (?,?,?,?,?,?)", (movie_id, show_date, slot, language, fmt, price))


def admin_set_show_price(show_id, price):
    """Only affects NEW bookings; tickets already sold keep the price they paid."""
    price = _check_price(price)
    with connect() as conn:
        conn.execute("UPDATE shows SET base_price = ? WHERE id = ?", (price, show_id))


def admin_set_show_active(show_id, active):
    with connect() as conn:
        if not active:
            n = conn.execute("SELECT COUNT(*) FROM bookings WHERE show_id = ? AND status = 'confirmed'",
                             (show_id,)).fetchone()[0]
            if n:
                raise DBError(f"This show has {n} confirmed booking(s). Cancel them first "
                              "(All Bookings), then remove the show.")
        conn.execute("UPDATE shows SET active = ? WHERE id = ?", (1 if active else 0, show_id))


def change_password(user_id, old, new, new2):
    with connect() as conn:
        user = conn.execute("SELECT password_hash FROM users WHERE id = ?", (user_id,)).fetchone()
        if user is None or not verify_password(old, user["password_hash"]):
            raise DBError("Your current password is not correct.")
        if len(new) < 6:
            raise DBError("The new password must be at least 6 characters.")
        if new != new2:
            raise DBError("The two new passwords do not match.")
        if new == old:
            raise DBError("The new password must be different from the current one.")
        conn.execute("UPDATE users SET password_hash = ? WHERE id = ?", (hash_password(new), user_id))
