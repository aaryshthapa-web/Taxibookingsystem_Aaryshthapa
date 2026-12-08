# ==============================================================================
# TAXI BOOKING SYSTEM - DATABASE MODULE (database.py)
# Uses standard SQLite3 (Built into Python - Zero setup needed)
# ==============================================================================

import sqlite3
import os

DB_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "taxi_system.db")

def get_connection():
    """Returns a SQLite database connection with dictionary-like row access."""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Creates database tables and default accounts if not already initialized."""
    conn = get_connection()
    cursor = conn.cursor()

    # 1. Users Table (Customer, Driver, Admin)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        phone TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'Customer'
    );
    """)

    # 2. Drivers Table (Bike, Car, Premium Car)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS drivers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER UNIQUE NOT NULL,
        license_number TEXT NOT NULL,
        vehicle_model TEXT NOT NULL,
        vehicle_number TEXT UNIQUE NOT NULL,
        vehicle_type TEXT DEFAULT 'Car',
        approval_status TEXT DEFAULT 'Pending',
        status TEXT DEFAULT 'Available',
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    );
    """)

    # 3. Bookings Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS bookings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_name TEXT NOT NULL,
        pickup TEXT NOT NULL,
        destination TEXT NOT NULL,
        vehicle_type TEXT DEFAULT 'Car',
        distance_km REAL NOT NULL,
        fare REAL NOT NULL,
        driver_name TEXT DEFAULT 'Unassigned',
        status TEXT DEFAULT 'Pending',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    conn.commit()

    # Seed Default Accounts if database is empty
    cursor.execute("SELECT COUNT(*) AS cnt FROM users")
    if cursor.fetchone()["cnt"] == 0:
        # Default Admin: admin / admin123
        cursor.execute("""
        INSERT INTO users (name, username, password, phone, role) 
        VALUES ('System Administrator', 'admin', 'admin123', '9801000000', 'Admin')
        """)

        # Default Customer: aarysh / pass123
        cursor.execute("""
        INSERT INTO users (name, username, password, phone, role) 
        VALUES ('Aarysh Thapa', 'aarysh', 'pass123', '9841234567', 'Customer')
        """)

        # Default Car Driver: bikram / pass123
        cursor.execute("""
        INSERT INTO users (name, username, password, phone, role) 
        VALUES ('Bikram Shrestha', 'bikram', 'pass123', '9812345678', 'Driver')
        """)
        d1_user_id = cursor.lastrowid
        cursor.execute("""
        INSERT INTO drivers (user_id, license_number, vehicle_model, vehicle_number, vehicle_type, approval_status, status)
        VALUES (?, '01-02-987654', 'Suzuki Dzire', 'BA 2 JA 4521', 'Car', 'Approved', 'Available')
        """, (d1_user_id,))

        # Default Bike Driver: pooja / pass123
        cursor.execute("""
        INSERT INTO users (name, username, password, phone, role) 
        VALUES ('Pooja Gurung', 'pooja', 'pass123', '9851098765', 'Driver')
        """)
        d2_user_id = cursor.lastrowid
        cursor.execute("""
        INSERT INTO drivers (user_id, license_number, vehicle_model, vehicle_number, vehicle_type, approval_status, status)
        VALUES (?, '01-03-554433', 'Honda Shine 125', 'BA 98 PA 1204', 'Bike', 'Approved', 'Available')
        """, (d2_user_id,))

        # Initial Sample Completed Booking
        cursor.execute("""
        INSERT INTO bookings (customer_name, pickup, destination, vehicle_type, distance_km, fare, driver_name, status)
        VALUES ('Aarysh Thapa', 'Tribhuvan International Airport (TIA)', 'Thamel, Kathmandu', 'Car', 5.8, 341.0, 'Bikram Shrestha', 'Completed')
        """)

        conn.commit()

    conn.close()

# ----------------- User Authentication Queries -----------------

def add_user(name, username, password, phone, role="Customer"):
    """Inserts a new user record. Returns new ID or None if duplicate username."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
        INSERT INTO users (name, username, password, phone, role)
        VALUES (?, ?, ?, ?, ?)
        """, (name.strip(), username.strip().lower(), password, phone.strip(), role))
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError:
        return None
    finally:
        conn.close()

def authenticate_user(username, password):
    """Case-insensitive username lookup and password matching."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT * FROM users WHERE LOWER(username) = LOWER(?) AND password = ?
    """, (username.strip(), password))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def delete_user(user_id):
    """Removes a user record by ID (used to clean up partial registrations)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()

def get_all_users():
    """Returns list of all registered users."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, username, phone, role FROM users ORDER BY id ASC")
    users = [dict(u) for u in cursor.fetchall()]
    conn.close()
    return users

# ----------------- Driver Queries -----------------

def add_driver(user_id, license_number, vehicle_model, vehicle_number, vehicle_type="Car"):
    """Creates a driver record linked to user_id."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
        INSERT INTO drivers (user_id, license_number, vehicle_model, vehicle_number, vehicle_type, approval_status, status)
        VALUES (?, ?, ?, ?, ?, 'Pending', 'Available')
        """, (user_id, license_number.strip().upper(), vehicle_model.strip(), vehicle_number.strip().upper(), vehicle_type))
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError:
        return None
    finally:
        conn.close()

def get_driver_by_username(username):
    """Fetches driver details by user account username."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT d.*, u.name, u.username, u.phone 
    FROM drivers d
    JOIN users u ON d.user_id = u.id
    WHERE LOWER(u.username) = LOWER(?)
    """, (username.strip(),))
    driver = cursor.fetchone()
    conn.close()
    return dict(driver) if driver else None

def get_all_drivers():
    """Returns all registered drivers with their user details."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT d.id AS driver_id, u.name, u.username, u.phone, d.license_number, 
           d.vehicle_model, d.vehicle_number, d.vehicle_type, d.approval_status, d.status
    FROM drivers d
    JOIN users u ON d.user_id = u.id
    ORDER BY d.id ASC
    """)
    drivers = [dict(d) for d in cursor.fetchall()]
    conn.close()
    return drivers

def approve_driver(driver_id):
    """Sets a pending driver's status to Approved."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE drivers SET approval_status = 'Approved' WHERE id = ?", (driver_id,))
    conn.commit()
    conn.close()

# ----------------- Booking Queries -----------------

def add_booking(customer_name, pickup, destination, vehicle_type, distance_km, fare):
    """Creates a new booking request."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO bookings (customer_name, pickup, destination, vehicle_type, distance_km, fare, driver_name, status)
    VALUES (?, ?, ?, ?, ?, ?, 'Unassigned', 'Pending')
    """, (customer_name, pickup, destination, vehicle_type, distance_km, fare))
    conn.commit()
    booking_id = cursor.lastrowid
    conn.close()
    return booking_id

def get_customer_bookings(customer_name):
    """Returns all bookings created by a specific customer."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT * FROM bookings WHERE customer_name = ? ORDER BY id DESC
    """, (customer_name,))
    bookings = [dict(b) for b in cursor.fetchall()]
    conn.close()
    return bookings

def get_driver_bookings(driver_name, vehicle_type=None):
    """
    Returns bookings relevant to a driver:
    - Trips assigned to this driver
    - Pending unassigned trips that match driver's vehicle type (if provided)
    """
    conn = get_connection()
    cursor = conn.cursor()
    if vehicle_type:
        cursor.execute("""
        SELECT * FROM bookings 
        WHERE driver_name = ? OR (status = 'Pending' AND vehicle_type = ?)
        ORDER BY id DESC
        """, (driver_name, vehicle_type))
    else:
        cursor.execute("""
        SELECT * FROM bookings 
        WHERE driver_name = ? OR status = 'Pending'
        ORDER BY id DESC
        """, (driver_name,))
    bookings = [dict(b) for b in cursor.fetchall()]
    conn.close()
    return bookings

def get_all_bookings():
    """Returns all bookings across the platform."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM bookings ORDER BY id DESC")
    bookings = [dict(b) for b in cursor.fetchall()]
    conn.close()
    return bookings

def assign_driver_to_booking(booking_id, driver_name):
    """Assigns driver and advances status to Assigned only if currently Pending."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    UPDATE bookings SET driver_name = ?, status = 'Assigned'
    WHERE id = ? AND status = 'Pending'
    """, (driver_name, booking_id))
    conn.commit()
    updated = cursor.rowcount > 0
    conn.close()
    return updated

def update_booking_status(booking_id, new_status):
    """Updates booking status with valid state transition guards."""
    conn = get_connection()
    cursor = conn.cursor()
    if new_status == "Completed":
        cursor.execute(
            "UPDATE bookings SET status = 'Completed' WHERE id = ? AND status = 'Assigned'",
            (booking_id,),
        )
    elif new_status == "Cancelled":
        cursor.execute(
            "UPDATE bookings SET status = 'Cancelled' WHERE id = ? AND status = 'Pending'",
            (booking_id,),
        )
    else:
        cursor.execute("UPDATE bookings SET status = ? WHERE id = ?", (new_status, booking_id))
    conn.commit()
    updated = cursor.rowcount > 0
    conn.close()
    return updated

def get_admin_stats():
    """Returns platform totals for admin KPI dashboard."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) AS cnt FROM users WHERE role = 'Customer'")
    cust_cnt = cursor.fetchone()["cnt"]

    cursor.execute("SELECT COUNT(*) AS cnt FROM drivers")
    driver_cnt = cursor.fetchone()["cnt"]

    cursor.execute("SELECT COUNT(*) AS cnt FROM bookings WHERE status IN ('Pending', 'Assigned')")
    active_cnt = cursor.fetchone()["cnt"]

    cursor.execute("SELECT COUNT(*) AS cnt FROM bookings WHERE status = 'Completed'")
    completed_cnt = cursor.fetchone()["cnt"]

    cursor.execute("SELECT COALESCE(SUM(fare), 0.0) AS total_rev FROM bookings WHERE status = 'Completed'")
    total_rev = cursor.fetchone()["total_rev"]

    conn.close()
    return {
        "customers": cust_cnt,
        "drivers": driver_cnt,
        "active_trips": active_cnt,
        "completed_trips": completed_cnt,
        "revenue": float(total_rev)
    }
