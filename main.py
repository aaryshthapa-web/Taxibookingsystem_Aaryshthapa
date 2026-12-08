# ==============================================================================
# TAXI BOOKING SYSTEM - MAIN LAUNCHER (main.py)
# Coursework / Assignment Entry Point
# ==============================================================================

import database as db
from gui import TaxiBookingApp

def main():
    # Initialize SQLite database and tables
    db.init_db()
    print("Database initialized successfully.")
    print("Starting Taxi Booking System Application...")

    # Start Tkinter GUI Application
    app = TaxiBookingApp()
    app.mainloop()

if __name__ == "__main__":
    main()
