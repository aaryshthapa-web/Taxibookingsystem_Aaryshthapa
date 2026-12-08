# Taxi Booking System

A Python-based desktop application developed as a Software Engineering project. It allows customers to book taxis, drivers to manage rides, and administrators to manage the system.

## 1. Technologies Used

- **Python** – Main programming language
- **CustomTkinter** – Graphical user interface
- **SQLite** – Database
- **Tkinter** – GUI components
- **tkintermapview** – Map display
- **SQL** – Database operations

## 2. Main Features

### Customer
- Register and log in.
- Select pickup and destination.
- Choose a vehicle.
- View estimated distance and fare.
- Book a taxi.
- View booking history.
- Cancel pending bookings.

### Driver
- Register as a driver.
- Access the dashboard after admin approval.
- View available bookings.
- Accept rides.
- Complete trips.

### Administrator
- Log in to the admin dashboard.
- View customers and drivers.
- Approve driver accounts.
- View and manage bookings.

## 3. Project Structure

```text
taxi_assignment/
│
├── main.py
├── gui.py
├── classes.py
├── functions.py
├── database.py
├── schema.sql
├── taxi_system.db
└── README.md
```

### File Description

- **main.py:** Starts the application and initializes the database.
- **gui.py:** Contains the graphical interface.
- **classes.py:** Contains the classes used in the project.
- **functions.py:** Contains the main program functions and calculations.
- **database.py:** Handles database connections and operations.
- **schema.sql:** Contains the database structure.
- **taxi_system.db:** Stores application data.
- **README.md:** Contains project information.

## 4. Database

The project uses SQLite and has three main tables:

1. **users:** Stores user information and login details.
2. **drivers:** Stores driver and vehicle information.
3. **bookings:** Stores taxi booking details.

## 5. Fare Calculation

The system provides three vehicle categories:

| Vehicle | Base Fare | Per KM |
|---|---:|---:|
| Bike | Rs. 40 | Rs. 20 |
| Car | Rs. 80 | Rs. 45 |
| Premium Car | Rs. 150 | Rs. 75 |

**Fare Formula:**

```text
Total Fare = Base Fare + (Distance × Rate per KM)
```

The system uses the Haversine formula to calculate the approximate straight-line distance between two locations.

## 6. How to Run the Project

**Step 1:** Install the required libraries.

```bash
pip install customtkinter tkintermapview
```

**Step 2:** Open the project folder in VS Code.

**Step 3:** Run the following command in the terminal.

```bash
python3 main.py
```

## 7. Demo Login Details

| Role | Username | Password |
|---|---|---|
| Admin | admin | admin123 |
| Customer | aarysh | pass123 |
| Car Driver | bikram | pass123 |
| Bike Driver | pooja | pass123 |

These accounts are provided for testing and demonstration.

## 8. Booking Process

1. Customer logs in.
2. Selects pickup and destination.
3. Chooses a vehicle.
4. Views estimated fare.
5. Confirms the booking.
6. Driver accepts the booking.
7. Driver completes the trip.

## 9. Limitations

- No live GPS tracking.
- No online payment system.
- No real-time traffic information.
- Distance is calculated using straight-line geographical distance.
- Uses a local SQLite database.
- Password hashing is not implemented.

## 10. Future Improvements

- Add live GPS tracking.
- Integrate online payments.
- Add real road navigation.
- Improve password security.
- Add SMS notifications.
- Use a cloud database.

## 11. Conclusion

The Taxi Booking System is a desktop application developed using Python and SQLite. It provides basic taxi booking features for customers, drivers and administrators. This project helped apply programming, OOP, GUI development and database management concepts in a practical application.

---

**Project:** Taxi Booking System  
**Language:** Python  
**Database:** SQLite  
**Application:** Desktop Application