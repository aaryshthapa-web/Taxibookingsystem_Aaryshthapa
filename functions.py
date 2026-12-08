# ==============================================================================
# TAXI BOOKING SYSTEM - FUNCTIONS MODULE (functions.py)
# Business logic, Kathmandu & Lalitpur locations, distance math, and fare matrix
# ==============================================================================

import math
import database as db
from classes import Customer, Driver, Booking

# ==============================================================================
# 1. KATHMANDU & LALITPUR COMPREHENSIVE LOCATIONS DIRECTORY
# ==============================================================================
KATHMANDU_LOCATIONS = {
    # Central Kathmandu
    "Thamel, Kathmandu":                     {"lat": 27.7154, "lng": 85.3123, "area": "Kathmandu"},
    "Tribhuvan International Airport (TIA)": {"lat": 27.6966, "lng": 85.3591, "area": "Kathmandu"},
    "New Baneshwor, Kathmandu":              {"lat": 27.6915, "lng": 85.3331, "area": "Kathmandu"},
    "Old Baneshwor, Kathmandu":              {"lat": 27.7001, "lng": 85.3421, "area": "Kathmandu"},
    "Putalisadak, Kathmandu":                {"lat": 27.7032, "lng": 85.3218, "area": "Kathmandu"},
    "Durbarmarg, Kathmandu":                 {"lat": 27.7106, "lng": 85.3168, "area": "Kathmandu"},
    "Maitighar Mandala, Kathmandu":          {"lat": 27.6942, "lng": 85.3208, "area": "Kathmandu"},
    "Tripureshwor, Kathmandu":               {"lat": 27.6948, "lng": 85.3138, "area": "Kathmandu"},
    "Basantapur (Kathmandu Durbar Square)":  {"lat": 27.7042, "lng": 85.3075, "area": "Kathmandu"},
    "Kalimati, Kathmandu":                   {"lat": 27.6985, "lng": 85.2995, "area": "Kathmandu"},
    "Kalanki Chowk, Kathmandu":              {"lat": 27.6934, "lng": 85.2818, "area": "Kathmandu"},
    "Kirtipur (TU Gate)":                    {"lat": 27.6795, "lng": 85.2885, "area": "Kathmandu"},
    
    # North & East Kathmandu
    "Boudhanath Stupa, Kathmandu":           {"lat": 27.7215, "lng": 85.3620, "area": "Kathmandu"},
    "Gaushala / Pashupatinath":              {"lat": 27.7100, "lng": 85.3486, "area": "Kathmandu"},
    "Chabahil Chowk, Kathmandu":             {"lat": 27.7175, "lng": 85.3508, "area": "Kathmandu"},
    "Sinamangal, Kathmandu":                 {"lat": 27.6978, "lng": 85.3524, "area": "Kathmandu"},
    "Koteshwor Chowk, Kathmandu":            {"lat": 27.6784, "lng": 85.3496, "area": "Kathmandu"},
    "Swayambhunath (Monkey Temple)":         {"lat": 27.7149, "lng": 85.2903, "area": "Kathmandu"},
    "Balaju Chowk, Kathmandu":               {"lat": 27.7324, "lng": 85.3012, "area": "Kathmandu"},
    "Maharajgunj / Teaching Hospital":       {"lat": 27.7360, "lng": 85.3308, "area": "Kathmandu"},
    "Lazimpat, Kathmandu":                   {"lat": 27.7210, "lng": 85.3195, "area": "Kathmandu"},
    "Samakhusi, Kathmandu":                  {"lat": 27.7280, "lng": 85.3135, "area": "Kathmandu"},
    "Gongabu (New Buspark)":                 {"lat": 27.7335, "lng": 85.3115, "area": "Kathmandu"},
    "Budhanilkantha, Kathmandu":             {"lat": 27.7788, "lng": 85.3615, "area": "Kathmandu"},

    # Lalitpur Areas
    "Patan Durbar Square, Lalitpur":         {"lat": 27.6727, "lng": 85.3253, "area": "Lalitpur"},
    "Pulchowk, Lalitpur":                    {"lat": 27.6788, "lng": 85.3165, "area": "Lalitpur"},
    "Jawalakhel Chowk, Lalitpur":            {"lat": 27.6730, "lng": 85.3142, "area": "Lalitpur"},
    "Kupondole, Lalitpur":                   {"lat": 27.6888, "lng": 85.3160, "area": "Lalitpur"},
    "Lagankhel Bus Park, Lalitpur":          {"lat": 27.6668, "lng": 85.3235, "area": "Lalitpur"},
    "Kumaripati, Lalitpur":                  {"lat": 27.6698, "lng": 85.3188, "area": "Lalitpur"},
    "Satdobato Chowk, Lalitpur":             {"lat": 27.6582, "lng": 85.3256, "area": "Lalitpur"},
    "Gwarko Chowk, Lalitpur":                {"lat": 27.6672, "lng": 85.3375, "area": "Lalitpur"},
    "Sanepa, Lalitpur":                      {"lat": 27.6845, "lng": 85.3075, "area": "Lalitpur"},
    "Ekantakuna, Lalitpur":                  {"lat": 27.6678, "lng": 85.3082, "area": "Lalitpur"},
    "Balkumari, Lalitpur":                   {"lat": 27.6732, "lng": 85.3435, "area": "Lalitpur"},
    "Bhaisepati, Lalitpur":                  {"lat": 27.6525, "lng": 85.3050, "area": "Lalitpur"},
    "Imadol, Lalitpur":                      {"lat": 27.6635, "lng": 85.3488, "area": "Lalitpur"},
    "Mangalbazar, Lalitpur":                 {"lat": 27.6738, "lng": 85.3262, "area": "Lalitpur"},
    "Dhapakhel, Lalitpur":                   {"lat": 27.6435, "lng": 85.3285, "area": "Lalitpur"},
    "Mahalaxmisthan, Lalitpur":              {"lat": 27.6625, "lng": 85.3195, "area": "Lalitpur"}
}

# ==============================================================================
# 2. VEHICLE CATEGORIES & PRICING MATRIX (in Nepalese Rupees - Rs.)
# Options: Bike, Car, Premium Car
# ==============================================================================
VEHICLE_RATES = {
    "Bike":        {"base": 40.00,  "per_km": 20.00, "capacity": "1 Passenger", "desc": "Fast city commute, easily maneuvers Kathmandu traffic"},
    "Car":         {"base": 80.00,  "per_km": 45.00, "capacity": "4 Passengers", "desc": "Standard 4-seater comfortable hatchback/sedan taxi"},
    "Premium Car": {"base": 150.00, "per_km": 75.00, "capacity": "4 Passengers", "desc": "Executive luxury saloon with air conditioning"}
}

def get_all_locations():
    """Returns sorted list of all Kathmandu and Lalitpur location names."""
    return sorted(list(KATHMANDU_LOCATIONS.keys()))

def get_locations_by_area(area_filter="All"):
    """Filters locations by area ('Kathmandu', 'Lalitpur', or 'All')."""
    if area_filter == "All":
        return sorted(list(KATHMANDU_LOCATIONS.keys()))
    return sorted([name for name, data in KATHMANDU_LOCATIONS.items() if data["area"] == area_filter])

def get_location_coords(location_name):
    """Returns (lat, lng) coordinates for a location name."""
    data = KATHMANDU_LOCATIONS.get(location_name, {"lat": 27.7050, "lng": 85.3200})
    return data["lat"], data["lng"]

def find_nearest_location(lat, lng, area_filter="All"):
    """Finds the nearest Kathmandu/Lalitpur landmark to a clicked map coordinate."""
    candidates = get_locations_by_area(area_filter)
    nearest_name = candidates[0]
    min_dist = float("inf")

    for name in candidates:
        loc = KATHMANDU_LOCATIONS[name]
        # Use raw coordinate distance so locations within 0.8 km do not tie
        dist = (lat - loc["lat"]) ** 2 + (lng - loc["lng"]) ** 2
        if dist < min_dist:
            min_dist = dist
            nearest_name = name

    return nearest_name

def get_popular_hubs():
    """Returns short display labels and full names for popular quick-tap valley hubs."""
    return [
        ("TIA Airport", "Tribhuvan International Airport (TIA)"),
        ("Thamel", "Thamel, Kathmandu"),
        ("Baneshwor", "New Baneshwor, Kathmandu"),
        ("Patan Durbar", "Patan Durbar Square, Lalitpur"),
        ("Pulchowk", "Pulchowk, Lalitpur"),
        ("Koteshwor", "Koteshwor Chowk, Kathmandu"),
    ]

def get_vehicle_types():
    """Returns allowed vehicle categories: Bike, Car, Premium Car."""
    return list(VEHICLE_RATES.keys())

def calculate_haversine_distance(lat1, lon1, lat2, lon2):
    """
    Computes great-circle distance between two GPS coordinates in kilometers.
    Uses Earth radius R = 6371.0 km.
    """
    R = 6371.0
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)
    a = (math.sin(d_lat / 2) ** 2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
         math.sin(d_lon / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    distance = R * c
    # Minimum city travel baseline 0.8 km
    return max(round(distance, 2), 0.8)

def calculate_fare(pickup_name, destination_name, vehicle_type="Car"):
    """
    Calculates estimated travel distance and fare in NPR (Rs.).
    Formula: Total Fare = Base Rate + (Distance in km * Rate per km)
    """
    p_data = KATHMANDU_LOCATIONS.get(pickup_name, {"lat": 27.6966, "lng": 85.3591})
    d_data = KATHMANDU_LOCATIONS.get(destination_name, {"lat": 27.7154, "lng": 85.3123})

    if pickup_name == destination_name:
        distance_km = 0.5
    else:
        distance_km = calculate_haversine_distance(
            p_data["lat"], p_data["lng"],
            d_data["lat"], d_data["lng"]
        )

    rate_info = VEHICLE_RATES.get(vehicle_type, VEHICLE_RATES["Car"])
    fare = rate_info["base"] + (distance_km * rate_info["per_km"])

    # Estimated travel time in Kathmandu traffic (~15-20 km/h average)
    est_minutes = max(int(distance_km * 3.5), 5)

    return distance_km, round(fare, 2), est_minutes

# ==============================================================================
# 3. USER AUTHENTICATION & REGISTRATION LOGIC
# ==============================================================================

def register_customer(name, username, password, phone):
    """Registers a new customer account."""
    user_id = db.add_user(name, username, password, phone, role="Customer")
    if user_id:
        return Customer(user_id, name, username, password, phone)
    return None

def register_driver(name, username, password, phone, license_number, vehicle_model, vehicle_number, vehicle_type="Car"):
    """Registers a new driver and driver profile atomically (rolls back user on duplicate plate)."""
    user_id = db.add_user(name, username, password, phone, role="Driver")
    if user_id:
        driver_id = db.add_driver(user_id, license_number, vehicle_model, vehicle_number, vehicle_type)
        if driver_id:
            return Driver(user_id, name, username, password, phone,
                          license_number, vehicle_model, vehicle_number, vehicle_type)
        # Clean up partial user row if plate number collided
        db.delete_user(user_id)
    return None

def login_user(username, password):
    """Authenticates username and password against database."""
    return db.authenticate_user(username, password)

# ==============================================================================
# 4. BOOKING TRANSACTIONS
# ==============================================================================

def book_taxi(customer_name, pickup, destination, vehicle_type="Car"):
    """Validates distance, computes fare, and creates booking record."""
    dist_km, fare, est_time = calculate_fare(pickup, destination, vehicle_type)
    booking_id = db.add_booking(customer_name, pickup, destination, vehicle_type, dist_km, fare)
    return booking_id, dist_km, fare, est_time

def get_customer_bookings(customer_name):
    """Fetches all bookings for a customer."""
    return db.get_customer_bookings(customer_name)

def cancel_booking(booking_id):
    """Cancels a pending ride booking."""
    return db.update_booking_status(booking_id, "Cancelled")

# ==============================================================================
# 5. DRIVER & ADMIN OPERATIONS
# ==============================================================================

def get_driver_bookings(driver_name, vehicle_type=None):
    """Fetches dispatch trips for driver queue."""
    return db.get_driver_bookings(driver_name, vehicle_type)

def accept_trip(booking_id, driver_name):
    """Assigns driver and advances booking status to 'Assigned'."""
    return db.assign_driver_to_booking(booking_id, driver_name)

def complete_trip(booking_id):
    """Marks trip as completed and collected."""
    return db.update_booking_status(booking_id, "Completed")

def finish_trip(booking_id):
    return complete_trip(booking_id)

def get_all_drivers():
    """Returns list of all registered drivers for Admin fleet panel."""
    return db.get_all_drivers()

def approve_driver(driver_id):
    """Approves a pending driver."""
    db.approve_driver(driver_id)

def get_all_bookings():
    """Returns all platform bookings."""
    return db.get_all_bookings()

def get_all_users():
    """Returns all platform users."""
    return db.get_all_users()

def get_admin_stats():
    """Returns KPI dashboard statistics."""
    return db.get_admin_stats()
