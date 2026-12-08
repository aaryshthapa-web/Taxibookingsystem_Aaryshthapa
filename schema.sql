-- ========================================================
-- TAXI BOOKING SYSTEM - DATABASE SCHEMA (schema.sql)
-- Coursework Database Design (Kathmandu Valley Context)
-- ========================================================

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    phone TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'Customer'
);

-- Drivers table supporting: Bike, Car, Premium Car
CREATE TABLE IF NOT EXISTS drivers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER UNIQUE NOT NULL,
    license_number TEXT NOT NULL,
    vehicle_model TEXT NOT NULL,
    vehicle_number TEXT UNIQUE NOT NULL,
    vehicle_type TEXT DEFAULT 'Car', -- 'Bike', 'Car', 'Premium Car'
    approval_status TEXT DEFAULT 'Pending',
    status TEXT DEFAULT 'Available',
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Bookings table with GPS coordinates for map plotting
CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_name TEXT NOT NULL,
    pickup TEXT NOT NULL,
    destination TEXT NOT NULL,
    vehicle_type TEXT DEFAULT 'Car', -- 'Bike', 'Car', 'Premium Car'
    distance_km REAL NOT NULL,
    fare REAL NOT NULL,
    pickup_lat REAL DEFAULT 27.6966,
    pickup_lng REAL DEFAULT 85.3591,
    dropoff_lat REAL DEFAULT 27.7154,
    dropoff_lng REAL DEFAULT 85.3123,
    driver_name TEXT DEFAULT 'Unassigned',
    status TEXT DEFAULT 'Pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Seed Demo Accounts
INSERT OR IGNORE INTO users (id, name, username, password, phone, role) 
VALUES (1, 'System Admin', 'admin', 'admin123', '9801000000', 'Admin');

INSERT OR IGNORE INTO users (id, name, username, password, phone, role) 
VALUES (2, 'Aarysh Thapa', 'aarysh', 'pass123', '9841234567', 'Customer');

INSERT OR IGNORE INTO users (id, name, username, password, phone, role) 
VALUES (3, 'Bikram Shrestha', 'bikram', 'pass123', '9812345678', 'Driver');

INSERT OR IGNORE INTO drivers (id, user_id, license_number, vehicle_model, vehicle_number, vehicle_type, approval_status, status)
VALUES (1, 3, '01-02-987654', 'Suzuki Dzire', 'BA 2 JA 4521', 'Car', 'Approved', 'Available');
