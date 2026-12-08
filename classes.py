
# TAXI BOOKING SYSTEM - CLASSES MODULE (classes.py)
# Object-Oriented Programming (OOP) Assignment
# Clean, Student-Friendly Models


# Base User Class
class User:
    def __init__(self, user_id, name, username, password, phone, role="Customer"):
        self.user_id = user_id
        self.name = name
        self.username = username
        self.password = password
        self.phone = phone
        self.role = role  # Customer, Driver, Admin

    def get_details(self):
        return f"{self.name} ({self.username}) - {self.phone} [{self.role}]"


# Customer Class (inherits from User)
class Customer(User):
    def __init__(self, user_id, name, username, password, phone):
        super().__init__(user_id, name, username, password, phone, role="Customer")


# Driver Class (inherits from User)
# Supports vehicle categories: Bike, Car, Premium Car
class Driver(User):
    def __init__(self, user_id, name, username, password, phone, 
                 license_number, vehicle_model, vehicle_number, vehicle_type="Car", 
                 approval_status="Pending", status="Available"):
        super().__init__(user_id, name, username, password, phone, role="Driver")
        self.license_number = license_number
        self.vehicle_model = vehicle_model
        self.vehicle_number = vehicle_number
        self.vehicle_type = vehicle_type  # Bike, Car, Premium Car
        self.approval_status = approval_status  # Pending or Approved
        self.status = status  # Available, Busy, Offline


# Administrator Class (inherits from User)
class Administrator(User):
    def __init__(self, user_id, name, username, password, phone):
        super().__init__(user_id, name, username, password, phone, role="Admin")


# Booking Class
class Booking:
    def __init__(self, booking_id, customer_name, pickup, destination, 
                 vehicle_type="Car", distance_km=5.0, fare=250.0, 
                 driver_name="Unassigned", status="Pending"):
        self.booking_id = booking_id
        self.customer_name = customer_name
        self.pickup = pickup
        self.destination = destination
        self.vehicle_type = vehicle_type  # Bike, Car, Premium Car
        self.distance_km = distance_km
        self.fare = fare
        self.driver_name = driver_name
        self.status = status  # Pending, Assigned, Completed, Cancelled
