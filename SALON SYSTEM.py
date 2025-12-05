import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime, timedelta
import random
import sqlite3
import os
import calendar

# =====================================================
#                DATABASE HANDLER
# =====================================================
class DatabaseHandler:
    def __init__(self, db_name="salon_database.db"):  
        self.db_name = db_name
        self.init_database()
    
    def get_connection(self):
        """Create and return a database connection"""
        return sqlite3.connect(self.db_name)
    
    def init_database(self):
        """Initialize the database with required tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Drop all tables to ensure clean recreation
        cursor.execute("DROP TABLE IF EXISTS appointments")
        cursor.execute("DROP TABLE IF EXISTS service_stylist_mapping")
        cursor.execute("DROP TABLE IF EXISTS service_products")
        cursor.execute("DROP TABLE IF EXISTS stylists")
        cursor.execute("DROP TABLE IF EXISTS services")
        
        # Create services table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS services (
                service_name TEXT PRIMARY KEY,
                price REAL NOT NULL,
                duration_hours REAL NOT NULL
            )
        ''')
        
        # Create stylists table - CORRECTED: 5 columns now
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS stylists (
                stylist_name TEXT PRIMARY KEY,
                role TEXT NOT NULL,
                availability_days TEXT NOT NULL,
                max_per_day INTEGER NOT NULL,
                max_concurrent INTEGER DEFAULT 2
            )
        ''')
        
        # Create service_stylist_mapping table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS service_stylist_mapping (
                service_name TEXT NOT NULL,
                stylist_name TEXT NOT NULL,
                PRIMARY KEY (service_name, stylist_name)
            )
        ''')
        
        # Create service_products table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS service_products (
                service_name TEXT NOT NULL,
                product_name TEXT NOT NULL,
                PRIMARY KEY (service_name, product_name)
            )
        ''')
        
        # Create appointments table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS appointments (
                appointment_number INTEGER PRIMARY KEY AUTOINCREMENT,
                customer TEXT NOT NULL,
                gender TEXT NOT NULL,
                age INTEGER NOT NULL,
                contact TEXT NOT NULL,
                service TEXT NOT NULL,
                price REAL NOT NULL,
                stylist TEXT NOT NULL,
                stylist_role TEXT NOT NULL,
                product TEXT NOT NULL,
                date TEXT NOT NULL,
                weekday TEXT NOT NULL,
                time TEXT NOT NULL,
                start_dt TEXT NOT NULL,
                end_dt TEXT NOT NULL,
                duration_hours REAL NOT NULL,
                schedule TEXT NOT NULL,
                notes TEXT,
                status TEXT DEFAULT 'Scheduled',
                created_at TEXT NOT NULL,
                type TEXT NOT NULL,
                queue_position INTEGER DEFAULT 0
            )
        ''')
        
        conn.commit()
        conn.close()
        
        # Insert initial data
        self.insert_initial_data()
    
    def insert_initial_data(self):
        """Insert initial data into the database"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Insert services
        services = [
            ("Haircut (Men)", 200, 1.0),
            ("Haircut (Women)", 250, 1.0),
            ("Hair Color", 500, 5.0),
            ("Hair Treatment", 700, 2.0),
            ("Manicure", 250, 1.0),
            ("Pedicure", 300, 1.0),
            ("Makeup", 800, 2.0),
            ("Facial Spa", 600, 1.5),
            ("Eyelash Extension", 900, 1.0),
            ("Rebond", 1500, 6.0),
            ("Keratin Treatment", 1200, 2.5),
            ("Hair Spa", 800, 2.0),
            ("Scalp Treatment", 600, 1.5),
            ("Hair Glossing", 400, 1.0),
            ("Brazilian Blowout", 2000, 3.5),
            ("Balayage", 1800, 3.0),
            ("Ombre", 1600, 2.5),
            ("Highlights", 900, 2.0),
            ("Full Set Lashes", 1200, 2.5),
            ("Lash Fill", 600, 1.5),
            ("Gel Manicure", 400, 1.5),
            ("Acrylic Nails", 500, 2.0),
            ("SNS Nails", 450, 1.5),
            ("Foot Spa", 350, 1.0),
            ("Body Massage", 1000, 1.5)
        ]
        cursor.executemany("INSERT INTO services VALUES (?, ?, ?)", services)
        
        # Insert stylists - NOW WITH 5 VALUES FOR 5 COLUMNS
        stylists = [
            ("Dyosay Dyibinay", "Senior Stylist", "Monday,Tuesday,Friday", 3, 2),
            ("Amiellita", "Color Specialist", "Wednesday,Thursday,Saturday", 2, 2),
            ("Markalou", "Nail & Makeup Artist", "Monday,Thursday,Sunday", 3, 2),
            ("Juan Dela Cruz", "Junior Stylist", "Tuesday,Wednesday,Saturday,Sunday", 4, 2),
            ("Maria Santos", "Spa Specialist", "Monday,Wednesday,Friday,Sunday", 3, 2),
            ("Carlos Reyes", "Hair Treatment Expert", "Tuesday,Thursday,Saturday", 3, 2),
            ("Sophia Rodriguez", "Rebond Specialist", "Monday,Wednesday,Friday", 2, 2),
            ("James Wilson", "Color Technician", "Tuesday,Thursday,Saturday", 3, 2),
            ("Lisa Thompson", "Lash Expert", "Monday,Wednesday,Friday,Saturday", 4, 2),
            ("Robert Garcia", "Senior Colorist", "Tuesday,Thursday,Friday,Sunday", 3, 2)
        ]
        cursor.executemany("INSERT INTO stylists VALUES (?, ?, ?, ?, ?)", stylists)
        
        # Insert service-stylist mappings
        mappings = [
            ("Haircut (Men)", "Dyosay Dyibinay"),
            ("Haircut (Men)", "Juan Dela Cruz"),
            ("Haircut (Women)", "Dyosay Dyibinay"),
            ("Haircut (Women)", "Juan Dela Cruz"),
            ("Hair Color", "Amiellita"),
            ("Hair Color", "Carlos Reyes"),
            ("Hair Color", "James Wilson"),
            ("Hair Color", "Robert Garcia"),
            ("Hair Treatment", "Carlos Reyes"),
            ("Hair Treatment", "Amiellita"),
            ("Manicure", "Markalou"),
            ("Manicure", "Maria Santos"),
            ("Pedicure", "Markalou"),
            ("Pedicure", "Maria Santos"),
            ("Makeup", "Markalou"),
            ("Facial Spa", "Maria Santos"),
            ("Eyelash Extension", "Markalou"),
            ("Eyelash Extension", "Lisa Thompson"),
            ("Rebond", "Sophia Rodriguez"),
            ("Rebond", "Carlos Reyes"),
            ("Keratin Treatment", "Carlos Reyes"),
            ("Keratin Treatment", "Sophia Rodriguez"),
            ("Hair Spa", "Maria Santos"),
            ("Hair Spa", "Carlos Reyes"),
            ("Scalp Treatment", "Maria Santos"),
            ("Scalp Treatment", "Carlos Reyes"),
            ("Hair Glossing", "Amiellita"),
            ("Hair Glossing", "Robert Garcia"),
            ("Brazilian Blowout", "Sophia Rodriguez"),
            ("Brazilian Blowout", "Carlos Reyes"),
            ("Balayage", "James Wilson"),
            ("Balayage", "Robert Garcia"),
            ("Ombre", "James Wilson"),
            ("Ombre", "Robert Garcia"),
            ("Highlights", "Amiellita"),
            ("Highlights", "James Wilson"),
            ("Full Set Lashes", "Lisa Thompson"),
            ("Full Set Lashes", "Markalou"),
            ("Lash Fill", "Lisa Thompson"),
            ("Lash Fill", "Markalou"),
            ("Gel Manicure", "Markalou"),
            ("Gel Manicure", "Maria Santos"),
            ("Acrylic Nails", "Markalou"),
            ("Acrylic Nails", "Maria Santos"),
            ("SNS Nails", "Markalou"),
            ("SNS Nails", "Maria Santos"),
            ("Foot Spa", "Maria Santos"),
            ("Body Massage", "Maria Santos")
        ]
        cursor.executemany("INSERT INTO service_stylist_mapping VALUES (?, ?)", mappings)
        
        # Insert service products
        products = [
            ("Haircut (Men)", "Shampoo"),
            ("Haircut (Men)", "Conditioner"),
            ("Haircut (Men)", "Hair Serum"),
            ("Haircut (Men)", "Styling Gel"),
            ("Haircut (Men)", "Hair Spray"),
            ("Haircut (Women)", "Shampoo"),
            ("Haircut (Women)", "Conditioner"),
            ("Haircut (Women)", "Hair Mask"),
            ("Haircut (Women)", "Heat Protectant"),
            ("Haircut (Women)", "Hair Serum"),
            ("Hair Color", "Color Developer"),
            ("Hair Color", "Ammonia-Free Color"),
            ("Hair Color", "Color Brush"),
            ("Hair Color", "Mixing Bowl"),
            ("Hair Color", "Color Gloves"),
            ("Hair Color", "Color Protect Shampoo"),
            ("Hair Color", "Color Sealant"),
            ("Hair Treatment", "Keratin Complex"),
            ("Hair Treatment", "Treatment Mask"),
            ("Hair Treatment", "Heat Activator"),
            ("Hair Treatment", "Scalp Serum"),
            ("Hair Treatment", "Hair Repair Cream"),
            ("Rebond", "Rebond Complete Treatment Set (Includes: Clarifying Shampoo, Rebonding Cream, Neutralizing Lotion, Heat Protectant, Ceramic Flat Iron, Rebond Serum, Aftercare Kit)"),
            ("Keratin Treatment", "Keratin Shampoo"),
            ("Keratin Treatment", "Keratin Complex"),
            ("Keratin Treatment", "Smoothing Cream"),
            ("Keratin Treatment", "Sealant"),
            ("Keratin Treatment", "After Treatment Mask"),
            ("Hair Spa", "Scalp Scrub"),
            ("Hair Spa", "Spa Shampoo"),
            ("Hair Spa", "Hot Oil Treatment"),
            ("Hair Spa", "Deep Conditioner"),
            ("Hair Spa", "Scalp Massager"),
            ("Scalp Treatment", "Scalp Detox"),
            ("Scalp Treatment", "Anti-Dandruff Shampoo"),
            ("Scalp Treatment", "Scalp Serum"),
            ("Scalp Treatment", "Scalp Massage Oil"),
            ("Hair Glossing", "Glossing Treatment"),
            ("Hair Glossing", "Shine Serum"),
            ("Hair Glossing", "Color Gloss"),
            ("Brazilian Blowout", "Brazilian Solution"),
            ("Brazilian Blowout", "Acai Cream"),
            ("Brazilian Blowout", "Blowout Spray"),
            ("Brazilian Blowout", "Finishing Serum"),
            ("Balayage", "Lightening Powder"),
            ("Balayage", "Developer 30vol"),
            ("Balayage", "Balayage Board"),
            ("Balayage", "Toner"),
            ("Balayage", "Freehand Brush"),
            ("Ombre", "Lightening Cream"),
            ("Ombre", "Developer 20vol"),
            ("Ombre", "Color Brush"),
            ("Ombre", "Toning Shampoo"),
            ("Highlights", "Highlighting Cap"),
            ("Highlights", "Lightener"),
            ("Highlights", "Developer 40vol"),
            ("Highlights", "Foils"),
            ("Highlights", "Toning Conditioner"),
            ("Manicure", "Nail Polish Remover"),
            ("Manicure", "Cuticle Oil"),
            ("Manicure", "Nail File"),
            ("Manicure", "Base Coat"),
            ("Manicure", "Color Polish"),
            ("Manicure", "Top Coat"),
            ("Manicure", "Hand Cream"),
            ("Pedicure", "Foot Soak"),
            ("Pedicure", "Foot Scrub"),
            ("Pedicure", "Callus Remover"),
            ("Pedicure", "Nail Polish"),
            ("Pedicure", "Foot Lotion"),
            ("Gel Manicure", "Gel Base Coat"),
            ("Gel Manicure", "Gel Color"),
            ("Gel Manicure", "Gel Top Coat"),
            ("Gel Manicure", "LED/Lamp"),
            ("Gel Manicure", "Gel Cleanser"),
            ("Acrylic Nails", "Acrylic Powder"),
            ("Acrylic Nails", "Acrylic Liquid"),
            ("Acrylic Nails", "Nail Tips"),
            ("Acrylic Nails", "Nail Glue"),
            ("Acrylic Nails", "Nail Forms"),
            ("SNS Nails", "SNS Powder"),
            ("SNS Nails", "SNS Base Coat"),
            ("SNS Nails", "Activator"),
            ("SNS Nails", "SNS Top Coat"),
            ("Eyelash Extension", "Lash Cleanser"),
            ("Eyelash Extension", "Lash Primer"),
            ("Eyelash Extension", "Individual Lashes"),
            ("Eyelash Extension", "Lash Adhesive"),
            ("Eyelash Extension", "Lash Sealer"),
            ("Eyelash Extension", "Micro Brushes"),
            ("Full Set Lashes", "Lash Map"),
            ("Full Set Lashes", "Various Lash Curls"),
            ("Full Set Lashes", "Medical Tape"),
            ("Full Set Lashes", "Lash Glue"),
            ("Full Set Lashes", "Isolation Tweezers"),
            ("Lash Fill", "Lash Remover"),
            ("Lash Fill", "Cleansing Solution"),
            ("Lash Fill", "Replacement Lashes"),
            ("Lash Fill", "Bonding Agent"),
            ("Facial Spa", "Facial Cleanser"),
            ("Facial Spa", "Exfoliating Scrub"),
            ("Facial Spa", "Steamer"),
            ("Facial Spa", "Extraction Tools"),
            ("Facial Spa", "Facial Mask"),
            ("Facial Spa", "Toner"),
            ("Facial Spa", "Moisturizer"),
            ("Facial Spa", "Sunscreen"),
            ("Foot Spa", "Antiseptic Solution"),
            ("Foot Spa", "Epsom Salt"),
            ("Foot Spa", "Foot Mask"),
            ("Foot Spa", "Massage Oil"),
            ("Body Massage", "Massage Oil"),
            ("Body Massage", "Essential Oils"),
            ("Body Massage", "Hot Stones"),
            ("Body Massage", "Massage Cream"),
            ("Makeup", "Primer"),
            ("Makeup", "Foundation"),
            ("Makeup", "Concealer"),
            ("Makeup", "Powder"),
            ("Makeup", "Blush"),
            ("Makeup", "Eyeshadow Palette"),
            ("Makeup", "Mascara"),
            ("Makeup", "Eyeliner"),
            ("Makeup", "Lipstick"),
            ("Makeup", "Setting Spray"),
            ("Makeup", "Makeup Brushes"),
            ("Makeup", "Beauty Blender")
        ]
        cursor.executemany("INSERT INTO service_products VALUES (?, ?)", products)
        
        conn.commit()
        conn.close()

# =====================================================
#                SALON LOGIC
# =====================================================
class Salon:
    def __init__(self):
        self.db = DatabaseHandler()
        
    def _parse_datetime(self, date_str, time_str):
        """Parse date and time into a datetime object"""
        date_str = date_str.strip()
        time_str = time_str.strip()
        date_formats = ["%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y"]
        time_formats = ["%H:%M", "%I:%M %p", "%I:%M%p"]
        dt = None

        for dfmt in date_formats:
            for tfmt in time_formats:
                try:
                    dt = datetime.strptime(f"{date_str} {time_str}", f"{dfmt} {tfmt}")
                    return dt
                except Exception:
                    continue
        raise ValueError("Date/time format not recognized. Use e.g. YYYY-MM-DD and 14:30 (24h) or 02:30 PM.")

    def get_weekday_from_date(self, date_str):
        """Get weekday from date string"""
        date_formats = ["%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y"]
        for dfmt in date_formats:
            try:
                date_obj = datetime.strptime(date_str, dfmt)
                return date_obj.strftime("%A")
            except ValueError:
                continue
        return None

    def get_services(self):
        """Get all services from database"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT service_name, price FROM services")
        services = {row[0]: row[1] for row in cursor.fetchall()}
        conn.close()
        return services

    def get_service_duration(self, service):
        """Get duration for a specific service"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT duration_hours FROM services WHERE service_name = ?", (service,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else 1.0

    def get_stylists_for_service(self, service):
        """Get available stylists for a specific service"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT s.stylist_name 
            FROM service_stylist_mapping ssm
            JOIN stylists s ON ssm.stylist_name = s.stylist_name
            WHERE ssm.service_name = ?
        ''', (service,))
        stylists = [row[0] for row in cursor.fetchall()]
        conn.close()
        return stylists

    def get_stylist_max_concurrent(self, stylist):
        """Get maximum concurrent clients a stylist can handle"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT max_concurrent FROM stylists WHERE stylist_name = ?", (stylist,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else 1

    def get_current_concurrent_count(self, stylist, date, time, duration_hours):
        """Get current number of concurrent appointments for a stylist at given time"""
        try:
            start_dt = self._parse_datetime(date, time)
            end_dt = start_dt + timedelta(hours=duration_hours)
        except ValueError:
            return 0

        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT start_dt, end_dt FROM appointments 
            WHERE stylist = ? AND date = ? AND status != 'Cancelled'
        ''', (stylist, date))
        
        appointments = cursor.fetchall()
        conn.close()

        concurrent_count = 0
        for appt_start_str, appt_end_str in appointments:
            existing_start = datetime.fromisoformat(appt_start_str)
            existing_end = datetime.fromisoformat(appt_end_str)
            
            # Check for time overlap
            if (start_dt < existing_end and end_dt > existing_start):
                concurrent_count += 1
        
        return concurrent_count

    def get_available_stylist_for_service(self, service, date, time):
        """Get the first available stylist for the given service, date, and time"""
        stylists = self.get_stylists_for_service(service)
        duration_hours = self.get_service_duration(service)
        weekday = self.get_weekday_from_date(date)
        
        available_stylists = []
        
        for stylist in stylists:
            stylist_info = self.get_stylist_availability(stylist)
            if not stylist_info:
                continue
                
            # Check if stylist is available on the weekday
            if weekday not in stylist_info["days"]:
                continue
                
            # Count appointments for the day
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT COUNT(*) FROM appointments 
                WHERE stylist = ? AND date = ? AND type = 'Appointment'
            ''', (stylist, date))
            count_for_day = cursor.fetchone()[0]
            conn.close()

            if count_for_day >= stylist_info["max_per_day"]:
                continue

            # Check if time slot is available (allow up to max_concurrent clients)
            max_concurrent = self.get_stylist_max_concurrent(stylist)
            current_concurrent = self.get_current_concurrent_count(stylist, date, time, duration_hours)
            
            if current_concurrent < max_concurrent:
                available_stylists.append(stylist)
        
        # Return the first available stylist, or None if none are available
        return available_stylists[0] if available_stylists else None

    def get_all_available_stylists_for_service(self, service, date, time):
        """Get ALL available stylists for the given service, date, and time"""
        stylists = self.get_stylists_for_service(service)
        duration_hours = self.get_service_duration(service)
        weekday = self.get_weekday_from_date(date)
        
        available_stylists = []
        
        for stylist in stylists:
            stylist_info = self.get_stylist_availability(stylist)
            if not stylist_info:
                continue
                
            # Check if stylist is available on the weekday
            if weekday not in stylist_info["days"]:
                continue
                
            # Count appointments for the day
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT COUNT(*) FROM appointments 
                WHERE stylist = ? AND date = ? AND type = 'Appointment'
            ''', (stylist, date))
            count_for_day = cursor.fetchone()[0]
            conn.close()

            if count_for_day >= stylist_info["max_per_day"]:
                continue

            # Check if time slot is available (allow up to max_concurrent clients)
            max_concurrent = self.get_stylist_max_concurrent(stylist)
            current_concurrent = self.get_current_concurrent_count(stylist, date, time, duration_hours)
            
            if current_concurrent < max_concurrent:
                available_stylists.append(stylist)
        
        return available_stylists

    def get_stylist_availability(self, stylist):
        """Get availability information for a stylist"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT availability_days, max_per_day FROM stylists WHERE stylist_name = ?", (stylist,))
        result = cursor.fetchone()
        conn.close()
        if result:
            return {
                "days": result[0].split(","),
                "max_per_day": result[1]
            }
        return None

    def is_time_slot_available(self, stylist, date, time, duration_hours):
        """Check if a time slot is available for a stylist (allows 2 clients max)"""
        try:
            start_dt = self._parse_datetime(date, time)
            end_dt = start_dt + timedelta(hours=duration_hours)
        except ValueError:
            return False

        max_concurrent = self.get_stylist_max_concurrent(stylist)
        current_concurrent = self.get_current_concurrent_count(stylist, date, time, duration_hours)
        
        return current_concurrent < max_concurrent

    def get_available_time_slots(self, stylist, date, service):
        """Get available time slots for a stylist on a specific date"""
        duration_hours = self.get_service_duration(service)
        # Time slots from 9:00 AM to 5:00 PM in 12-hour format
        all_slots = ["09:00 AM", "10:00 AM", "11:00 AM", "12:00 PM", "01:00 PM", "02:00 PM", "03:00 PM", "04:00 PM", "05:00 PM"]
        available_slots = []
        
        for time_slot in all_slots:
            if self.is_time_slot_available(stylist, date, time_slot, duration_hours):
                available_slots.append(time_slot)
        
        return available_slots

    def is_time_slot_booked(self, date, time):
        """Check if a time slot is already booked by any customer"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Get all appointments for the given date and time
        cursor.execute('''
            SELECT time, start_dt, end_dt, duration_hours, customer, stylist, type
            FROM appointments 
            WHERE date = ? AND time = ? AND status != 'Cancelled'
        ''', (date, time))
        
        appointments = cursor.fetchall()
        conn.close()

        # Count appointments at this time
        appointment_count = len(appointments)
        walk_in_count = sum(1 for appt in appointments if appt[6] == "Walk-in")
        
        # Allow maximum 2 appointments per time slot
        if appointment_count >= 2:
            return True, f"Time slot {time} has {appointment_count} appointments (max 2 allowed)", None, None
        
        # Allow only 1 walk-in per time slot
        if walk_in_count >= 1 and any(appt[6] == "Walk-in" for appt in appointments):
            return True, f"Time slot {time} already has a walk-in client", None, None
        
        return False, None, None, None

    def is_appointment_full_for_date(self, date):
        """Check if all stylists are fully booked for a specific date"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Get all stylists
        cursor.execute("SELECT stylist_name, max_per_day FROM stylists")
        stylists = cursor.fetchall()
        
        # Check each stylist's booking count for the date
        for stylist_name, max_per_day in stylists:
            cursor.execute('''
                SELECT COUNT(*) FROM appointments 
                WHERE stylist = ? AND date = ? AND type = 'Appointment'
            ''', (stylist_name, date))
            count_for_day = cursor.fetchone()[0]
            
            # If any stylist has available slots, the appointment is not full
            if count_for_day < max_per_day:
                conn.close()
                return False
        
        conn.close()
        return True

    def get_available_dates(self, days_ahead=14):
        """Get available dates in the next specified days"""
        today = datetime.now().date()
        available_dates = []
        
        for i in range(days_ahead):
            check_date = today + timedelta(days=i)
            date_str = check_date.strftime("%Y-%m-%d")
            
            if not self.is_appointment_full_for_date(date_str):
                weekday = check_date.strftime("%A")
                available_dates.append((date_str, weekday))
        
        return available_dates

    def get_day_appointments(self, date):
        """Get all appointments for a specific day"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT 
                appointment_number, customer, gender, age, contact, service, price,
                stylist, stylist_role, product, date, weekday, time, start_dt, end_dt,
                duration_hours, schedule, notes, status, created_at, type, queue_position
            FROM appointments
            WHERE date = ?
            ORDER BY time ASC, queue_position ASC
        ''', (date,))
        
        appointments = []
        for row in cursor.fetchall():
            appointments.append({
                "AppointmentNumber": row[0],
                "Customer": row[1],
                "Gender": row[2],
                "Age": row[3],
                "Contact": row[4],
                "Service": row[5],
                "Price": row[6],
                "Stylist": row[7],
                "StylistRole": row[8],
                "Product": row[9],
                "Date": row[10],
                "Weekday": row[11],
                "Time": row[12],
                "StartDT": datetime.fromisoformat(row[13]),
                "EndDT": datetime.fromisoformat(row[14]),
                "DurationHours": row[15],
                "Schedule": row[16],
                "Notes": row[17],
                "Status": row[18],
                "CreatedAt": datetime.fromisoformat(row[19]),
                "Type": row[20],
                "QueuePosition": row[21]
            })
        
        conn.close()
        return appointments

    def add_appointment(self, customer, gender, age, contact, service,
                        stylist, product, date, weekday, time, notes, appointment_type):
        """Add a new appointment to the database"""
        try:
            if int(age) < 12:
                return "Error: Customer must be at least 12 years old."
        except ValueError:
            return "Error: Age must be a number."

        # Check if time slot is already booked (max 2 appointments per time slot)
        is_booked, booked_reason, booked_customer, booked_stylist = self.is_time_slot_booked(date, time)
        if is_booked:
            return f"Error: {booked_reason}"

        # For walk-ins, assign to next available queue position
        queue_position = 0
        if appointment_type == "Walk-in":
            # Get current walk-ins for this time slot to determine queue position
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT COUNT(*) FROM appointments 
                WHERE date = ? AND time = ? AND type = 'Walk-in'
            ''', (date, time))
            walk_in_count = cursor.fetchone()[0]
            conn.close()
            queue_position = walk_in_count + 1

        # Get service price and duration
        services = self.get_services()
        price = services.get(service, 0)
        duration_hours = self.get_service_duration(service)

        # Get stylist role
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT role FROM stylists WHERE stylist_name = ?", (stylist,))
        result = cursor.fetchone()
        if not result:
            conn.close()
            return "Error: Stylist not found."
        stylist_role = result[0]
        conn.close()

        # For appointments, check stylist availability and time slots
        if appointment_type == "Appointment":
            stylist_info = self.get_stylist_availability(stylist)
            if not stylist_info:
                return "Error: Stylist not found."

            # Check if the selected stylist is available
            selected_stylist_available = True
            
            # Check weekday availability
            if weekday not in stylist_info["days"]:
                selected_stylist_available = False
            
            # Check daily appointment limit
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT COUNT(*) FROM appointments 
                WHERE stylist = ? AND date = ? AND type = 'Appointment'
            ''', (stylist, date))
            count_for_day = cursor.fetchone()[0]
            conn.close()

            if count_for_day >= stylist_info["max_per_day"]:
                selected_stylist_available = False

            # Check time slot availability (allows 2 clients)
            max_concurrent = self.get_stylist_max_concurrent(stylist)
            current_concurrent = self.get_current_concurrent_count(stylist, date, time, duration_hours)
            
            if current_concurrent >= max_concurrent:
                selected_stylist_available = False

            # If selected stylist is not available, find an alternative
            if not selected_stylist_available:
                available_stylists = self.get_all_available_stylists_for_service(service, date, time)
                if available_stylists:
                    # Use the first available stylist
                    stylist = available_stylists[0]
                    # Get the new stylist's role
                    conn = self.db.get_connection()
                    cursor = conn.cursor()
                    cursor.execute("SELECT role FROM stylists WHERE stylist_name = ?", (stylist,))
                    result = cursor.fetchone()
                    if result:
                        stylist_role = result[0]
                    conn.close()
                else:
                    return f"Error: No stylists available for {service} on {date} at {time}."

        # Parse start datetime and calculate end datetime
        try:
            start_dt = self._parse_datetime(date, time)
        except ValueError as e:
            return f"Error: {str(e)}"

        end_dt = start_dt + timedelta(hours=duration_hours)
        schedule = f"{date} ({weekday}) at {time}"
        created_at = datetime.now()

        # Insert into database
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO appointments (
                customer, gender, age, contact, service, price, stylist, stylist_role,
                product, date, weekday, time, start_dt, end_dt, duration_hours,
                schedule, notes, created_at, type, queue_position
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            customer, gender, age, contact, service, price, stylist, stylist_role,
            product, date, weekday, time, start_dt.isoformat(), end_dt.isoformat(), duration_hours,
            schedule, notes, created_at.isoformat(), appointment_type, queue_position
        ))
        conn.commit()
        conn.close()

        return {
            "AppointmentNumber": cursor.lastrowid,
            "Customer": customer,
            "Gender": gender,
            "Age": age,
            "Contact": contact,
            "Service": service,
            "Price": price,
            "Stylist": stylist,
            "StylistRole": stylist_role,
            "Product": product,
            "Date": date,
            "Weekday": weekday,
            "Time": time,
            "StartDT": start_dt,
            "EndDT": end_dt,
            "DurationHours": duration_hours,
            "Schedule": schedule,
            "Notes": notes,
            "Status": "Scheduled",
            "CreatedAt": created_at,
            "Type": appointment_type,
            "QueuePosition": queue_position
        }

    def remove_appointment(self, appointment_number):
        """Remove an appointment from the database"""
        try:
            appointment_number = int(appointment_number)
        except ValueError:
            return "Error: Invalid appointment number."

        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM appointments WHERE appointment_number = ?", (appointment_number,))
        deleted_rows = cursor.rowcount
        conn.commit()
        conn.close()

        if deleted_rows > 0:
            return "Success"
        else:
            return "Error: Appointment not found."

    def get_all_appointments(self):
        """Get all appointments from the database"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT 
                appointment_number, customer, gender, age, contact, service, price,
                stylist, stylist_role, product, date, weekday, time, start_dt, end_dt,
                duration_hours, schedule, notes, status, created_at, type, queue_position
            FROM appointments
            ORDER BY created_at DESC
        ''')
        
        appointments = []
        for row in cursor.fetchall():
            appointments.append({
                "AppointmentNumber": row[0],
                "Customer": row[1],
                "Gender": row[2],
                "Age": row[3],
                "Contact": row[4],
                "Service": row[5],
                "Price": row[6],
                "Stylist": row[7],
                "StylistRole": row[8],
                "Product": row[9],
                "Date": row[10],
                "Weekday": row[11],
                "Time": row[12],
                "StartDT": datetime.fromisoformat(row[13]),
                "EndDT": datetime.fromisoformat(row[14]),
                "DurationHours": row[15],
                "Schedule": row[16],
                "Notes": row[17],
                "Status": row[18],
                "CreatedAt": datetime.fromisoformat(row[19]),
                "Type": row[20],
                "QueuePosition": row[21]
            })
        
        conn.close()
        return appointments

    def search_appointments(self, search_term):
        """Search appointments by customer name, contact, or service"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        search_pattern = f"%{search_term}%"
        cursor.execute('''
            SELECT 
                appointment_number, customer, gender, age, contact, service, price,
                stylist, stylist_role, product, date, weekday, time, start_dt, end_dt,
                duration_hours, schedule, notes, status, created_at, type, queue_position
            FROM appointments
            WHERE customer LIKE ? OR contact LIKE ? OR service LIKE ? OR stylist LIKE ?
            ORDER BY created_at DESC
        ''', (search_pattern, search_pattern, search_pattern, search_pattern))
        
        appointments = []
        for row in cursor.fetchall():
            appointments.append({
                "AppointmentNumber": row[0],
                "Customer": row[1],
                "Gender": row[2],
                "Age": row[3],
                "Contact": row[4],
                "Service": row[5],
                "Price": row[6],
                "Stylist": row[7],
                "StylistRole": row[8],
                "Product": row[9],
                "Date": row[10],
                "Weekday": row[11],
                "Time": row[12],
                "StartDT": datetime.fromisoformat(row[13]),
                "EndDT": datetime.fromisoformat(row[14]),
                "DurationHours": row[15],
                "Schedule": row[16],
                "Notes": row[17],
                "Status": row[18],
                "CreatedAt": datetime.fromisoformat(row[19]),
                "Type": row[20],
                "QueuePosition": row[21]
            })
        
        conn.close()
        return appointments

    def get_service_products(self):
        """Get products for each service"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT service_name, product_name FROM service_products ORDER BY service_name")
        
        service_products = {}
        for service, product in cursor.fetchall():
            if service not in service_products:
                service_products[service] = []
            service_products[service].append(product)
        
        conn.close()
        return service_products

    def get_currently_serving(self):
        """Get the customer currently being served (Present status)"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT customer, service, stylist 
            FROM appointments 
            WHERE status = 'Present' 
            ORDER BY start_dt DESC 
            LIMIT 2
        ''')
        
        results = cursor.fetchall()
        conn.close()
        
        currently_serving = []
        for result in results:
            currently_serving.append({
                "customer": result[0],
                "service": result[1],
                "stylist": result[2]
            })
        
        return currently_serving

# =====================================================
#                SALON GUI (RESIZED FOR THINKPAD X260)
# =====================================================
class SalonGUI:
    def __init__(self, root, salon):
        # Enhanced color scheme
        DARK_BLUE = "#000050"  # Darker blue for accents
        BLUE = "#000080"       # Navy blue
        LIGHT_BLUE = "#E6F0FF" # Light blue for backgrounds
        GOLD = "#FFD700"       # Gold
        LIGHT_GOLD = "#FFF8DC" # Light gold for highlights
        
        self.salon = salon
        self.root = root

        self.root.title("HAIR TODAY, DYE TOMORROW Salon Appointment System")
        # Set window size for ThinkPad X260 (1366x768)
        self.root.geometry("1360x700+0+0")
        self.root.configure(bg=LIGHT_BLUE)

        # Compact Header for smaller screen
        self.header = tk.Frame(root, bg=BLUE, height=80)
        self.header.pack(fill="x")
        
        # Add decorative gold line
        gold_line = tk.Frame(self.header, bg=GOLD, height=3)
        gold_line.pack(fill="x", side="bottom")

        # Salon title with smaller font
        title_frame = tk.Frame(self.header, bg=BLUE)
        title_frame.pack(expand=True, fill="both")
        
        tk.Label(title_frame, text="HAIR TODAY, DYE TOMORROW", fg=GOLD, bg=BLUE,
                 font=("Helvetica", 20, "bold")).pack(pady=(12, 3))
        
        tk.Label(title_frame, text="Beauty • Glow • Style",
                 fg="white", bg=BLUE, font=("Segoe UI", 10, "italic")).pack(pady=(0, 12))

        # Compact clock display
        self.clock_var = tk.StringVar()
        self.update_clock()
        clock_frame = tk.Frame(self.header, bg=BLUE)
        clock_frame.place(relx=0.98, rely=0.15, anchor="ne")
        
        tk.Label(clock_frame, text="🕒", bg=BLUE, fg=GOLD, 
                font=("Segoe UI", 12)).pack(side="left", padx=(0, 3))
        
        tk.Label(clock_frame, textvariable=self.clock_var, bg=BLUE, 
                fg="white", font=("Segoe UI", 10, "bold")).pack(side="left")

        # Main content wrapper with smaller padding
        wrapper = tk.Frame(root, bg=LIGHT_BLUE)
        wrapper.pack(fill="both", expand=True, padx=15, pady=8)

        # Left card - smaller and more compact
        card = tk.Frame(wrapper, bg="white", bd=1, relief="groove", 
                       highlightbackground=GOLD, highlightthickness=1)
        card.place(relx=0.01, rely=0.01, relwidth=0.48, relheight=0.95)

        # Card header - smaller
        card_header = tk.Frame(card, bg=DARK_BLUE, height=30)
        card_header.pack(fill="x")
        
        tk.Label(card_header, text="📋 Appointment Details", bg=DARK_BLUE, fg="white",
                 font=("Segoe UI", 12, "bold")).pack(pady=6)

        # Form frame with tighter spacing
        form_frame = tk.Frame(card, bg="white")
        form_frame.pack(padx=12, pady=8, fill="both", expand=True)

        labels = [
            "👤 Customer Name:", "📞 Contact:", "⚧ Gender:", "🎂 Age:",
            "💇 Service:", "✂️ Stylist:", "🧴 Product:", "📅 Date:",
            "📆 Weekday:", "⏰ Time:", "📝 Type:", "📋 Notes:"
        ]

        # Use smaller fonts and tighter layout
        for i, text in enumerate(labels):
            label = tk.Label(form_frame, text=text, bg="white", fg=DARK_BLUE,
                     font=("Segoe UI", 9, "bold"))
            label.grid(row=i, column=0, sticky="w", pady=3, padx=(0, 5))

        # Smaller input fields
        entry_style = {"font": ("Segoe UI", 9), "width": 22}
        
        self.entry_customer = tk.Entry(form_frame, **entry_style, bg=LIGHT_GOLD)
        self.entry_contact = tk.Entry(form_frame, **entry_style, bg=LIGHT_GOLD)
        self.entry_gender = ttk.Combobox(form_frame, values=["Male", "Female"], **entry_style)
        self.entry_age = tk.Entry(form_frame, **entry_style, bg=LIGHT_GOLD)

        self.entry_service = ttk.Combobox(form_frame, values=list(self.salon.get_services().keys()), **entry_style)
        self.entry_stylist = ttk.Combobox(form_frame, **entry_style)

        self.service_products = self.salon.get_service_products()
        self.entry_product = ttk.Combobox(form_frame, values=[], **entry_style, state="readonly")
        
        # Bind events
        self.entry_service.bind("<<ComboboxSelected>>", self.on_service_selected)
        self.entry_stylist.bind("<<ComboboxSelected>>", self.on_stylist_selected)
        
        # Compact date selection
        date_frame = tk.Frame(form_frame, bg="white")
        date_frame.grid(row=7, column=1, padx=(5,0), pady=3, sticky="w")
        
        self.entry_date = tk.Entry(date_frame, width=18, font=("Segoe UI", 9), bg=LIGHT_GOLD)
        self.entry_date.pack(side="left")
        self.entry_date.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        self.calendar_btn = tk.Button(date_frame, text="📅", bg=GOLD, fg=DARK_BLUE, 
                                     font=("Segoe UI", 8, "bold"), width=2,
                                     command=self.show_calendar)
        self.calendar_btn.pack(side="left", padx=(3,0))
        
        self.entry_date.bind("<KeyRelease>", self.on_date_changed)
        
        self.entry_weekday = ttk.Combobox(form_frame,
                                          values=["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"],
                                          width=22, state="readonly", font=("Segoe UI", 9))
        self.entry_weekday.set(datetime.now().strftime("%A"))
        
        # Time slots
        self.entry_time = ttk.Combobox(form_frame, 
                                      values=["09:00 AM", "10:00 AM", "11:00 AM", "12:00 PM", 
                                              "01:00 PM", "02:00 PM", "03:00 PM", "04:00 PM", "05:00 PM"],
                                      width=22, font=("Segoe UI", 9))
        
        # Appointment type
        self.entry_type = ttk.Combobox(form_frame, values=["Appointment", "Walk-in"], width=22, state="readonly", font=("Segoe UI", 9))
        self.entry_type.set("Appointment")
        self.entry_type.bind("<<ComboboxSelected>>", self.on_type_changed)
        
        self.entry_notes = tk.Entry(form_frame, **entry_style, bg=LIGHT_GOLD)

        fields = [
            self.entry_customer, self.entry_contact, self.entry_gender, self.entry_age,
            self.entry_service, self.entry_stylist, self.entry_product, None,
            self.entry_weekday, self.entry_time, self.entry_type, self.entry_notes
        ]

        for i, field in enumerate(fields):
            if field and i != 7:
                field.grid(row=i, column=1, padx=(5,0), pady=3, sticky="w")

        # Compact buttons with smaller size
        btn_frame = tk.Frame(card, bg="white")
        btn_frame.pack(pady=8)

        def create_styled_button(parent, text, command, icon="", width=14):
            btn = tk.Button(parent, text=f"{icon} {text}", fg="white", bg=BLUE,
                          font=("Segoe UI", 8, "bold"), width=width,
                          height=1, bd=0, relief="raised", command=command)
            btn.bind("<Enter>", lambda e: btn.config(bg=DARK_BLUE, fg=GOLD))
            btn.bind("<Leave>", lambda e: btn.config(bg=BLUE, fg="white"))
            return btn

        # Create compact button layout
        row1_frame = tk.Frame(btn_frame, bg="white")
        row1_frame.pack(pady=2)
        
        row2_frame = tk.Frame(btn_frame, bg="white")
        row2_frame.pack(pady=2)

        # Row 1: Add Appointment and Refresh View
        self.add_btn = create_styled_button(row1_frame, "Add", self.add_appointment, "➕", 14)
        self.add_btn.grid(row=0, column=0, padx=3)

        self.view_btn = create_styled_button(row1_frame, "Refresh", self.refresh_table_and_statuses, "🔄", 14)
        self.view_btn.grid(row=0, column=1, padx=3)

        self.remove_btn = create_styled_button(row1_frame, "Remove", self.remove_appointment_window, "❌", 14)
        self.remove_btn.grid(row=0, column=2, padx=3)

        # Row 2: Clear Form and Currently Serving
        self.clear_btn = create_styled_button(row2_frame, "Clear", self.clear_form, "🗑️", 14)
        self.clear_btn.grid(row=0, column=0, padx=3)

        self.currently_serving_btn = create_styled_button(row2_frame, "Currently Serving", self.show_currently_serving, "👥", 14)
        self.currently_serving_btn.grid(row=0, column=1, padx=3)

        # Right Log Area - more compact
        log_card = tk.Frame(wrapper, bg="white", bd=1, relief="groove",
                           highlightbackground=GOLD, highlightthickness=1)
        log_card.place(relx=0.50, rely=0.01, relwidth=0.49, relheight=0.95)

        # Log header - smaller
        log_header = tk.Frame(log_card, bg=DARK_BLUE, height=30)
        log_header.pack(fill="x")
        
        tk.Label(log_header, text="📊 Appointment Log", bg=DARK_BLUE, fg="white",
                 font=("Segoe UI", 12, "bold")).pack(pady=6)

        # Search bar
        search_frame = tk.Frame(log_card, bg="white")
        search_frame.pack(fill="x", padx=10, pady=6)
        
        tk.Label(search_frame, text="🔍 Search:", bg="white", fg=DARK_BLUE,
                 font=("Segoe UI", 9, "bold")).pack(side="left")
        
        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(search_frame, textvariable=self.search_var, 
                                   font=("Segoe UI", 9), width=25, bg=LIGHT_GOLD)
        self.search_entry.pack(side="left", padx=5)
        
        search_btn = tk.Button(search_frame, text="Search", bg=BLUE, fg="white",
                             font=("Segoe UI", 8, "bold"), width=8,
                             command=self.search_appointments)
        search_btn.pack(side="left", padx=2)
        
        clear_search_btn = tk.Button(search_frame, text="Clear", bg=GOLD, fg=DARK_BLUE,
                                   font=("Segoe UI", 8, "bold"), width=6,
                                   command=self.clear_search)
        clear_search_btn.pack(side="left", padx=2)
        
        # Bind Enter key to search
        self.search_entry.bind("<Return>", lambda event: self.search_appointments())

        # Compact status area
        status_frame = tk.Frame(log_card, bg="white")
        status_frame.pack(fill="x", padx=10, pady=6)

        # Status labels with smaller fonts
        self.present_var = tk.StringVar(value="Currently Serving: —")
        self.next_var = tk.StringVar(value="Next: —")
        self.waiting_var = tk.StringVar(value="⏳ Waiting: 0")
        self.done_var = tk.StringVar(value="✅ Done: 0")
        self.day_status_var = tk.StringVar(value="📅 Day Status: Select Date")

        self.present_label = tk.Label(status_frame, textvariable=self.present_var, bg="white", fg=DARK_BLUE,
                 font=("Segoe UI", 9, "bold"))
        self.present_label.grid(row=0, column=0, sticky="w", columnspan=3, pady=(0,4))
        
        tk.Label(status_frame, textvariable=self.next_var, bg="white", fg=BLUE,
                 font=("Segoe UI", 8, "bold")).grid(row=1, column=0, sticky="w")
        tk.Label(status_frame, textvariable=self.waiting_var, bg="white", fg=BLUE,
                 font=("Segoe UI", 8, "bold")).grid(row=1, column=1, sticky="w", padx=(15,0))
        tk.Label(status_frame, textvariable=self.done_var, bg="white", fg=BLUE,
                 font=("Segoe UI", 8, "bold")).grid(row=1, column=2, sticky="w", padx=(15,0))
        
        # Day status label
        day_status_label = tk.Label(status_frame, textvariable=self.day_status_var, bg="white", fg=BLUE,
                                   font=("Segoe UI", 8, "bold"))
        day_status_label.grid(row=2, column=0, sticky="w", columnspan=3, pady=(4,0))

        # Compact Treeview
        tree_frame = tk.Frame(log_card, bg="white")
        tree_frame.pack(fill="both", expand=True, padx=10, pady=(5,10))

        cols = ("#","Customer","Service","Date","Time","Type","Status")
        style = ttk.Style()
        style.configure("Custom.Treeview", font=("Segoe UI", 8), rowheight=20)
        style.configure("Custom.Treeview.Heading", font=("Segoe UI", 8, "bold"), background=LIGHT_BLUE)
        
        self.tree = ttk.Treeview(tree_frame, columns=cols, show="headings", selectmode="browse", style="Custom.Treeview")
        
        # Smaller column widths for ThinkPad screen
        column_widths = {
            "#": 35, "Customer": 80, "Service": 90, 
            "Date": 65, "Time": 50, "Type": 60, "Status": 60
        }
        
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=column_widths.get(c, 60), anchor="center")
        
        # Enhanced tags for highlighting
        self.tree.tag_configure('present', background='#90EE90', font=("Segoe UI", 8, "bold"))
        self.tree.tag_configure('next', background='#87CEEB', font=("Segoe UI", 8))
        self.tree.tag_configure('waiting', background='white', font=("Segoe UI", 8))
        self.tree.tag_configure('done', background=LIGHT_GOLD, font=("Segoe UI", 8))
        
        self.tree.pack(side="left", fill="both", expand=True)

        tree_scroll = ttk.Scrollbar(tree_frame, command=self.tree.yview)
        tree_scroll.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=tree_scroll.set)

        # Compact action buttons
        tree_btn_frame = tk.Frame(log_card, bg="white")
        tree_btn_frame.pack(pady=6)

        def create_action_btn(parent, text, command, icon):
            btn = tk.Button(parent, text=f"{icon} {text}", bg=BLUE, fg="white",
                          font=("Segoe UI", 8, "bold"), width=10, command=command)
            btn.bind("<Enter>", lambda e: btn.config(bg=DARK_BLUE))
            btn.bind("<Leave>", lambda e: btn.config(bg=BLUE))
            return btn

        create_action_btn(tree_btn_frame, "Details", self.show_selected_details, "👁️").grid(row=0, column=0, padx=2)
        create_action_btn(tree_btn_frame, "Present", self.mark_selected_present, "▶️").grid(row=0, column=1, padx=2)
        create_action_btn(tree_btn_frame, "Done", self.mark_selected_done, "✅").grid(row=0, column=2, padx=2)
        create_action_btn(tree_btn_frame, "Remove", self.remove_appointment, "🗑️").grid(row=0, column=3, padx=2)

        # Footer tip - smaller
        tip_frame = tk.Frame(log_card, bg="white")
        tip_frame.pack(side="bottom", fill="x", pady=(0, 5))
        
        tk.Label(tip_frame, text="💡 Tip: Click appointment and use action buttons.",
                 bg="white", font=("Segoe UI", 7), fg=DARK_BLUE).pack()

        # Initialize form defaults
        self.initialize_form_defaults()
        
        # Kick off initial refresh and periodic updates
        self.refresh_table_and_statuses()
        self.root.after(30000, self.periodic_refresh)

    def show_currently_serving(self):
        """Show currently serving customer details"""
        current_serving = self.salon.get_currently_serving()
        if current_serving:
            if len(current_serving) == 1:
                messagebox.showinfo("Currently Serving", 
                                  f"👤 Customer: {current_serving[0]['customer']}\n"
                                  f"💇 Service: {current_serving[0]['service']}\n"
                                  f"✂️ Stylist: {current_serving[0]['stylist']}")
            else:
                serving_info = "Currently Serving:\n\n"
                for i, client in enumerate(current_serving, 1):
                    serving_info += f"{i}. 👤 {client['customer']}\n"
                    serving_info += f"   💇 {client['service']}\n" 
                    serving_info += f"   ✂️ {client['stylist']}\n\n"
                messagebox.showinfo("Currently Serving", serving_info)
        else:
            messagebox.showinfo("Currently Serving", "No one is currently being served.")

    def search_appointments(self):
        """Search appointments by customer name, contact, or service"""
        search_term = self.search_var.get().strip()
        
        if not search_term:
            self.refresh_table_and_statuses()
            return
        
        # Clear tree
        for row in self.tree.get_children():
            self.tree.delete(row)
        
        # Search appointments
        appointments = self.salon.search_appointments(search_term)
        
        if not appointments:
            self.tree.insert("", "end", values=("No results", "found for:", f"'{search_term}'", "", "", "", ""))
            return
        
        # Display search results
        for appt in appointments:
            status = appt.get("Status", "Scheduled")
            time_display = appt["StartDT"].strftime("%H:%M")
            date_display = appt["StartDT"].strftime("%m/%d")
            
            # Add queue position for walk-ins
            customer_display = appt["Customer"]
            if appt["Type"] == "Walk-in" and appt.get("QueuePosition", 0) > 0:
                customer_display = f"{appt['Customer']} (Q:{appt['QueuePosition']})"
            
            # Determine tag based on status
            tag = ""
            if status == "Present":
                tag = "present"
            elif status == "Done":
                tag = "done"
            else:
                tag = "waiting"
            
            self.tree.insert("", "end", values=(
                appt["AppointmentNumber"],
                customer_display,
                appt["Service"],
                date_display,
                time_display,
                appt["Type"],
                status
            ), tags=(tag,))
        
        # Update status to show search results
        self.day_status_var.set(f"🔍 Search Results: {len(appointments)} found for '{search_term}'")

    def clear_search(self):
        """Clear search and show all appointments"""
        self.search_var.set("")
        self.refresh_table_and_statuses()

    def refresh_table_and_statuses(self):
        """Enhanced Refresh View method to show only selected day's appointments"""
        try:
            # Clear tree
            for row in self.tree.get_children():
                self.tree.delete(row)

            # If there's a search term, show search results instead
            if self.search_var.get().strip():
                self.search_appointments()
                return

            # Get selected date from the form
            selected_date = self.entry_date.get().strip()
            if not selected_date:
                messagebox.showwarning("Warning", "Please select a date to view appointments.")
                return

            # Get all appointments and filter by selected date
            all_appointments = self.salon.get_all_appointments()
            day_appointments = [appt for appt in all_appointments if appt["Date"] == selected_date]
            
            # Count statuses based on database status for the selected day
            present_count = 0
            waiting_count = 0
            done_count = 0
            next_appt = None

            # First, count all statuses for the selected day
            for a in day_appointments:
                status = a.get("Status", "Scheduled")
                if status == "Present":
                    present_count += 1
                elif status == "Done":
                    done_count += 1
                elif status in ["Scheduled", "Waiting"]:
                    waiting_count += 1

            # Find the next appointment (first scheduled appointment by time and queue position) for the selected day
            scheduled_appts = [a for a in day_appointments if a.get("Status") in ["Scheduled", "Waiting"]]
            if scheduled_appts:
                next_appt = min(scheduled_appts, key=lambda x: (x["StartDT"], x.get("QueuePosition", 0)))

            # Check if the day is fully booked for appointments
            is_full = self.salon.is_appointment_full_for_date(selected_date)
            
            if is_full:
                self.day_status_var.set(f"📅 {selected_date}: FULLY BOOKED (Walk-ins available for quick services)")
            else:
                self.day_status_var.set(f"📅 {selected_date}: Available slots")

            # Update treeview with proper status display - ONLY show selected day's appointments
            if not day_appointments:
                self.tree.insert("", "end", values=("No appointments", "for selected date", "", "", "", "", ""), tags=('waiting',))
            else:
                for a in day_appointments:
                    status = a.get("Status", "Scheduled")
                    time_display = a["StartDT"].strftime("%H:%M")
                    date_display = a["StartDT"].strftime("%m/%d")
                    
                    # Add queue position for walk-ins
                    customer_display = a["Customer"]
                    if a["Type"] == "Walk-in" and a.get("QueuePosition", 0) > 0:
                        customer_display = f"{a['Customer']} (Q:{a['QueuePosition']})"
                    
                    # Determine tag based on status
                    tag = ""
                    if status == "Present":
                        tag = "present"
                    elif a == next_appt:
                        tag = "next"
                    elif status == "Done":
                        tag = "done"
                    else:
                        tag = "waiting"
                    
                    self.tree.insert("", "end", values=(
                        a["AppointmentNumber"],
                        customer_display,
                        a["Service"],
                        date_display,
                        time_display,
                        a["Type"],
                        status
                    ), tags=(tag,))

            # Update status labels - show multiple currently serving clients
            current_serving = self.salon.get_currently_serving()
            if current_serving:
                if len(current_serving) == 1:
                    present_text = f"👤 Currently Serving: {current_serving[0]['customer']} - {current_serving[0]['service']} with {current_serving[0]['stylist']}"
                else:
                    serving_list = ", ".join([f"{client['customer']} ({client['stylist']})" for client in current_serving])
                    present_text = f"👥 Currently Serving: {serving_list}"
                self.present_var.set(present_text)
                self.present_label.config(fg="#FF0000", font=("Segoe UI", 9, "bold"))
            else:
                self.present_var.set("Currently Serving: —")
                self.present_label.config(fg="#000080", font=("Segoe UI", 9, "bold"))

            if next_appt:
                queue_info = f" (Q:{next_appt.get('QueuePosition', 1)})" if next_appt["Type"] == "Walk-in" else ""
                self.next_var.set(f"⏭️ Next: {next_appt['Customer']}{queue_info} at {next_appt['StartDT'].strftime('%H:%M')}")
            else:
                self.next_var.set("Next: —")

            # Update counts (adjust waiting count to exclude the "Next" appointment)
            adjusted_waiting = max(0, waiting_count - 1) if next_appt else waiting_count
            self.waiting_var.set(f"⏳ Waiting: {adjusted_waiting}")
            self.done_var.set(f"✅ Done: {done_count}")
            
            # Show refresh confirmation
            self.root.after(100, lambda: self.show_refresh_message(len(day_appointments)))
            
        except Exception as e:
            messagebox.showerror("Refresh Error", f"Error refreshing view: {str(e)}")

    def show_refresh_message(self, appointment_count):
        """Show a subtle refresh confirmation"""
        if hasattr(self, 'refresh_label'):
            self.refresh_label.destroy()
        
        self.refresh_label = tk.Label(self.root, text=f"✓ View refreshed - {appointment_count} appointments for selected date", 
                                     bg="#90EE90", fg="darkgreen", font=("Segoe UI", 8))
        self.refresh_label.place(relx=0.5, rely=0.97, anchor="center")
        self.root.after(2000, self.refresh_label.destroy)

    def initialize_form_defaults(self):
        """Initialize form with default values"""
        try:
            # Set default date and time
            today = datetime.now().strftime("%Y-%m-%d")
            weekday = datetime.now().strftime("%A")
            
            if not self.entry_date.get():
                self.entry_date.insert(0, today)
            
            if not self.entry_weekday.get():
                self.entry_weekday.set(weekday)
                
            if not self.entry_time.get():
                self.entry_time.set("09:00 AM")
                
            if not self.entry_type.get():
                self.entry_type.set("Appointment")
                
        except Exception as e:
            print(f"Error initializing form defaults: {e}")

    def add_appointment(self):
        """Enhanced Add Appointment method with better validation and available date suggestions"""
        try:
            data = {
                "customer": self.entry_customer.get().strip(),
                "contact": self.entry_contact.get().strip(),
                "gender": self.entry_gender.get().strip(),
                "age": self.entry_age.get().strip(),
                "service": self.entry_service.get().strip(),
                "stylist": self.entry_stylist.get().strip(),
                "product": self.entry_product.get().strip(),
                "date": self.entry_date.get().strip(),
                "weekday": self.entry_weekday.get().strip(),
                "time": self.entry_time.get().strip(),
                "notes": self.entry_notes.get().strip(),
                "appointment_type": self.entry_type.get().strip(),
            }

            # Check for empty required fields
            required_fields = ["customer", "contact", "gender", "age", "service", "stylist", "date", "time"]
            missing_fields = []
            
            for field in required_fields:
                if not data[field]:
                    missing_fields.append(field)
            
            if missing_fields:
                messagebox.showerror("Error", f"Please complete all required fields:\n{', '.join(missing_fields)}")
                return

            # Validate age
            try:
                age = int(data["age"])
                if age < 12:
                    messagebox.showerror("Error", "Customer must be at least 12 years old.")
                    return
                if age > 100:
                    messagebox.showerror("Error", "Please enter a valid age.")
                    return
            except ValueError:
                messagebox.showerror("Error", "Age must be a valid number.")
                return

            # ADDED: Validate contact number - must contain only digits
            contact = data["contact"]
            if not contact.isdigit():
                messagebox.showerror("Error", "Contact number must contain only digits (0-9). No letters or symbols allowed.")
                return
            
            # ADDED: Validate contact number length (typical phone numbers are 10-11 digits)
            if len(contact) < 10 or len(contact) > 15:
                messagebox.showerror("Error", "Contact number must be between 10 and 15 digits.")
                return

            result = self.salon.add_appointment(**data)

            if isinstance(result, dict):
                queue_info = f" (Queue Position: {result['QueuePosition']})" if result['Type'] == "Walk-in" and result['QueuePosition'] > 0 else ""
                messagebox.showinfo("Success", 
                                  f"✅ {data['appointment_type']} added successfully!\n"
                                  f"Appointment #: {result['AppointmentNumber']}\n"
                                  f"Stylist: {result['Stylist']}\n"
                                  f"Time: {result['Time']}{queue_info}")
                self.clear_form()
                self.refresh_table_and_statuses()
            else:
                # Show available dates if the selected date is full
                if "Available dates" in result:
                    # Create a popup with available dates
                    self.show_available_dates_popup(result)
                else:
                    messagebox.showerror("Error", result)
                
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")

    def show_available_dates_popup(self, error_message):
        """Show a popup with available dates when the selected date is full"""
        BLUE = "#000080"
        GOLD = "#FFD700"
        LIGHT_BLUE = "#E6F0FF"
        
        win = tk.Toplevel(self.root)
        win.title("Available Dates")
        win.geometry("500x300")
        win.configure(bg="white")
        win.transient(self.root)
        win.grab_set()
        
        # Header
        header_frame = tk.Frame(win, bg=BLUE, height=50)
        header_frame.pack(fill="x")
        
        tk.Label(header_frame, text="Available Dates", font=("Segoe UI", 14, "bold"),
                 bg=BLUE, fg=GOLD).pack(pady=12)
        
        # Content
        content_frame = tk.Frame(win, bg="white")
        content_frame.pack(fill="both", expand=True, padx=20, pady=15)
        
        # Error message
        error_label = tk.Label(content_frame, text=error_message.split('\n')[0],
                              font=("Segoe UI", 10, "bold"), bg="white", fg="red")
        error_label.pack(pady=(0, 10))
        
        # Available dates list
        dates_frame = tk.Frame(content_frame, bg="white")
        dates_frame.pack(fill="both", expand=True)
        
        # Create a listbox for available dates
        listbox = tk.Listbox(dates_frame, font=("Segoe UI", 10), bg=LIGHT_BLUE, 
                           selectmode="single", height=8)
        listbox.pack(fill="both", expand=True, side="left")
        
        scrollbar = tk.Scrollbar(dates_frame, orient="vertical")
        scrollbar.pack(fill="y", side="right")
        listbox.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=listbox.yview)
        
        # Parse and add available dates to listbox
        lines = error_message.split('\n')[1:]  # Skip the first line (error message)
        available_dates = []
        for line in lines:
            if line.strip():
                available_dates.append(line.strip())
                listbox.insert(tk.END, line.strip())
        
        def select_date():
            selection = listbox.curselection()
            if selection:
                selected_date = available_dates[selection[0]].split(' ')[0]  # Extract date part
                self.entry_date.delete(0, tk.END)
                self.entry_date.insert(0, selected_date)
                
                weekday = self.salon.get_weekday_from_date(selected_date)
                if weekday:
                    self.entry_weekday.set(weekday)
                
                self.update_available_time_slots()
                win.destroy()
            else:
                messagebox.showwarning("Warning", "Please select a date from the list.")
        
        # Buttons
        btn_frame = tk.Frame(content_frame, bg="white")
        btn_frame.pack(pady=15)
        
        select_btn = tk.Button(btn_frame, text="Select Date", bg=BLUE, fg="white",
                             font=("Segoe UI", 10, "bold"), width=12, command=select_date)
        select_btn.pack(side="left", padx=8)
        
        cancel_btn = tk.Button(btn_frame, text="Cancel", bg=GOLD, fg= "DARK_BLUE",
                             font=("Segoe UI", 10, "bold"), width=10, command=win.destroy)
        cancel_btn.pack(side="left", padx=8)

    def clear_form(self):
        """Enhanced clear form method"""
        try:
            # Clear entry fields
            for f in [
                self.entry_customer, self.entry_contact, self.entry_age,
                self.entry_date, self.entry_time, self.entry_notes
            ]:
                f.delete(0, tk.END)

            # Clear comboboxes
            self.entry_gender.set("")
            self.entry_service.set("")
            self.entry_stylist.set("")
            self.entry_product.set("")
            self.entry_weekday.set("")
            self.entry_type.set("Appointment")
            
            # Reset to today's date
            today = datetime.now().strftime("%Y-%m-%d")
            weekday = datetime.now().strftime("%A")
            self.entry_date.insert(0, today)
            self.entry_weekday.set(weekday)
            
            # Reset time to first available slot
            self.entry_time.set("09:00 AM")
            
        except Exception as e:
            print(f"Error clearing form: {e}")

    def remove_appointment(self):
        """Remove selected appointment from the system"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showinfo("Info", "Please select an appointment to remove.")
            return
        
        # Get appointment number from the selected row
        item = self.tree.item(selection[0])
        appointment_number = item['values'][0]  # First column is appointment number
        
        # Confirm deletion
        confirm = messagebox.askyesno(
            "Confirm Removal", 
            f"Are you sure you want to remove appointment #{appointment_number}?\nThis action cannot be undone."
        )
        
        if confirm:
            result = self.salon.remove_appointment(appointment_number)
            if result == "Success":
                messagebox.showinfo("Success", f"Appointment #{appointment_number} has been removed successfully!")
                self.refresh_table_and_statuses()
            else:
                messagebox.showerror("Error", result)

    def update_clock(self):
        """Update the clock display"""
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.clock_var.set(current_time)
        self.root.after(1000, self.update_clock)

    def show_calendar(self):
        """Show a simple calendar for date selection - compact version"""
        def set_date(day):
            selected_date = f"{current_year}-{current_month:02d}-{day:02d}"
            self.entry_date.delete(0, tk.END)
            self.entry_date.insert(0, selected_date)
            
            weekday = self.salon.get_weekday_from_date(selected_date)
            if weekday:
                self.entry_weekday.set(weekday)
            
            self.update_available_time_slots()
            top.destroy()

        def change_month(delta):
            nonlocal current_year, current_month
            current_month += delta
            if current_month > 12:
                current_month = 1
                current_year += 1
            elif current_month < 1:
                current_month = 12
                current_year -= 1
            update_calendar()

        def update_calendar():
            # Clear previous calendar
            for widget in cal_frame.winfo_children():
                widget.destroy()
            
            # Month and year header
            month_year_label.config(text=f"{calendar.month_name[current_month]} {current_year}")
            
            # Day headers
            days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
            for i, day in enumerate(days):
                tk.Label(cal_frame, text=day, bg="white", fg="#000080", 
                        font=("Segoe UI", 8, "bold")).grid(row=0, column=i, padx=1, pady=1)
            
            # Get the calendar for the current month
            cal = calendar.monthcalendar(current_year, current_month)
            
            # Create day buttons
            for week_num, week in enumerate(cal):
                for day_num, day in enumerate(week):
                    if day != 0:
                        date_str = f"{current_year}-{current_month:02d}-{day:02d}"
                        is_available = not self.salon.is_appointment_full_for_date(date_str)
                        
                        btn = tk.Button(cal_frame, text=str(day), bg="white", fg="#000080",
                                      font=("Segoe UI", 8), width=2,
                                      command=lambda d=day: set_date(d))
                        btn.grid(row=week_num+1, column=day_num, padx=1, pady=1)
                        
                        # Highlight today
                        today = datetime.now()
                        if (current_year == today.year and 
                            current_month == today.month and 
                            day == today.day):
                            btn.config(bg="#FFD700", fg="#000080")
                        
                        # Color code available/full days
                        if not is_available:
                            btn.config(bg="#FFCCCC", fg="#666666")  # Light red for full days
                        else:
                            btn.config(bg="#CCFFCC", fg="#000080")  # Light green for available days

        BLUE = "#000080"
        GOLD = "#FFD700"
        
        top = tk.Toplevel(self.root)
        top.title("Select Date")
        top.geometry("250x250")  # Slightly larger to show colors
        top.configure(bg="white")
        top.transient(self.root)
        top.grab_set()
        
        # Navigation frame
        nav_frame = tk.Frame(top, bg="white")
        nav_frame.pack(pady=8)
        
        prev_btn = tk.Button(nav_frame, text="◀", bg=BLUE, fg="white",
                           font=("Segoe UI", 8), command=lambda: change_month(-1))
        prev_btn.pack(side="left", padx=8)
        
        month_year_label = tk.Label(nav_frame, text="", bg="white", fg=BLUE,
                                  font=("Segoe UI", 10, "bold"))
        month_year_label.pack(side="left", padx=15)
        
        next_btn = tk.Button(nav_frame, text="▶", bg=BLUE, fg="white",
                           font=("Segoe UI", 8), command=lambda: change_month(1))
        next_btn.pack(side="left", padx=8)
        
        # Calendar frame
        cal_frame = tk.Frame(top, bg="white")
        cal_frame.pack(pady=8)
        
        # Legend frame
        legend_frame = tk.Frame(top, bg="white")
        legend_frame.pack(pady=5)
        
        tk.Label(legend_frame, text="🟢 Available  🔴 Full  🟡 Today", 
                 font=("Segoe UI", 7), bg="white", fg=BLUE).pack()
        
        # Initialize with current month and year
        today = datetime.now()
        current_year = today.year
        current_month = today.month
        
        update_calendar()

    def on_date_changed(self, event=None):
        """Update weekday when date changes and refresh appointment display"""
        date_str = self.entry_date.get()
        if date_str:
            weekday = self.salon.get_weekday_from_date(date_str)
            if weekday:
                self.entry_weekday.set(weekday)
                self.update_available_time_slots()
                # Auto-refresh the appointment display when date changes
                self.refresh_table_and_statuses()

    def on_service_selected(self, event=None):
        """When service is selected, update products and stylists"""
        service = self.entry_service.get()
        
        self.entry_product["values"] = self.service_products.get(service, [])
        if self.service_products.get(service):
            self.entry_product.set(self.service_products[service][0])
        
        stylists = self.salon.get_stylists_for_service(service)
        self.entry_stylist["values"] = stylists
        if stylists:
            # Set the first available stylist based on current date and time
            date = self.entry_date.get()
            time = self.entry_time.get()
            if date and time:
                available_stylist = self.salon.get_available_stylist_for_service(service, date, time)
                if available_stylist:
                    self.entry_stylist.set(available_stylist)
                else:
                    self.entry_stylist.set(stylists[0])
            else:
                self.entry_stylist.set(stylists[0])
            
        self.update_available_time_slots()

    def on_stylist_selected(self, event=None):
        """When stylist is selected, update available time slots"""
        self.update_available_time_slots()

    def on_type_changed(self, event=None):
        """When appointment type changes, update available time slots"""
        self.update_available_time_slots()

    def update_available_time_slots(self):
        """Update available time slots based on selected service, stylist, date and type"""
        service = self.entry_service.get()
        stylist = self.entry_stylist.get()
        date = self.entry_date.get()
        appointment_type = self.entry_type.get()
        
        if service and stylist and date and appointment_type == "Appointment":
            available_slots = self.salon.get_available_time_slots(stylist, date, service)
            self.entry_time["values"] = available_slots
            if available_slots:
                self.entry_time.set(available_slots[0])
            else:
                self.entry_time.set("")
                # Try to find an available stylist
                time = self.entry_time.get() or "09:00 AM"
                available_stylists = self.salon.get_all_available_stylists_for_service(service, date, time)
                if available_stylists:
                    self.entry_stylist.set(available_stylists[0])
                    messagebox.showinfo("Stylist Changed", 
                                      f"Original stylist not available. Changed to {available_stylists[0]}.")
                    # Update time slots for the new stylist
                    available_slots = self.salon.get_available_time_slots(available_stylists[0], date, service)
                    self.entry_time["values"] = available_slots
                    if available_slots:
                        self.entry_time.set(available_slots[0])
                else:
                    messagebox.showwarning("No Slots", f"No available time slots for any stylist on {date}")
        else:
            # Time slots from 9:00 AM to 5:00 PM in 12-hour format
            self.entry_time["values"] = ["09:00 AM", "10:00 AM", "11:00 AM", "12:00 PM", 
                                        "01:00 PM", "02:00 PM", "03:00 PM", "04:00 PM", "05:00 PM"]

    def show_selected_details(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Info", "Please select an appointment in the list.")
            return
        vals = self.tree.item(sel[0], "values")
        if not vals:
            messagebox.showerror("Error", "Unable to read selection.")
            return

        appt_num = vals[0]
        appts = self.salon.get_all_appointments()
        appt = next((a for a in appts if str(a["AppointmentNumber"]) == str(appt_num)), None)
        if not appt:
            messagebox.showerror("Error", "Appointment not found.")
            return

        self.show_appointment_details(appt)

    def show_appointment_details(self, appt):
        """Show appointment details in a popup - compact version"""
        BLUE = "#000080"
        GOLD = "#FFD700"
        LIGHT_BLUE = "#E6F0FF"
        
        win = tk.Toplevel(self.root)
        win.title(f"Appointment #{appt['AppointmentNumber']} Details")
        win.geometry("450x450")  # Smaller window
        win.configure(bg="white")

        # Header
        header_frame = tk.Frame(win, bg=BLUE, height=50)
        header_frame.pack(fill="x")
        
        tk.Label(header_frame, text=f"Appointment #{appt['AppointmentNumber']}", 
                font=("Segoe UI", 14, "bold"), bg=BLUE, fg=GOLD).pack(pady=12)
        
        # Content
        content_frame = tk.Frame(win, bg="white")
        content_frame.pack(fill="both", expand=True, padx=15, pady=15)

        def make_row(parent, label, value, row):
            label_frame = tk.Frame(parent, bg="white")
            label_frame.grid(row=row, column=0, sticky="w", pady=4)
            
            tk.Label(label_frame, text=label, bg="white", font=("Segoe UI", 9, "bold"), 
                    fg=BLUE, width=12, anchor="w").pack(side="left")
            tk.Label(label_frame, text=value, bg="white", font=("Segoe UI", 9)).pack(side="left")

        start_str = appt["StartDT"].strftime("%Y-%m-%d %H:%M")
        end_str = appt["EndDT"].strftime("%Y-%m-%d %H:%M")

        make_row(content_frame, "Customer:", appt["Customer"], 0)
        make_row(content_frame, "Contact:", appt["Contact"], 1)
        make_row(content_frame, "Gender:", appt["Gender"], 2)
        make_row(content_frame, "Age:", appt["Age"], 3)
        make_row(content_frame, "Service:", appt["Service"], 4)
        make_row(content_frame, "Duration:", f"{appt['DurationHours']} hours", 5)
        make_row(content_frame, "Price:", f"₱{appt['Price']}", 6)
        make_row(content_frame, "Stylist:", f"{appt['Stylist']} ({appt.get('StylistRole', 'Stylist')})", 7)
        make_row(content_frame, "Product:", appt["Product"], 8)
        make_row(content_frame, "Type:", appt["Type"], 9)
        make_row(content_frame, "Queue Position:", f"{appt.get('QueuePosition', 0)}", 10)
        make_row(content_frame, "Start:", start_str, 11)
        make_row(content_frame, "End:", end_str, 12)
        make_row(content_frame, "Status:", appt.get("Status", "Scheduled"), 13)
        
        # Notes section
        notes_frame = tk.Frame(content_frame, bg="white")
        notes_frame.grid(row=14, column=0, sticky="w", pady=8)
        
        tk.Label(notes_frame, text="Notes:", bg="white", font=("Segoe UI", 9, "bold"), 
                fg=BLUE).pack(anchor="w")
        
        notes_text = tk.Text(notes_frame, height=3, width=40, bg=LIGHT_BLUE, 
                           font=("Segoe UI", 8), wrap="word", relief="solid", bd=1)
        notes_text.pack(pady=(3, 0))
        notes_text.insert("1.0", appt["Notes"])
        notes_text.configure(state="disabled")

        # Close button
        btn_frame = tk.Frame(win, bg="white")
        btn_frame.pack(pady=10)
        
        close_btn = tk.Button(btn_frame, text="Close", bg=BLUE, fg="white", 
                            font=("Segoe UI", 10, "bold"), width=12,
                            command=win.destroy)
        close_btn.pack()

    def mark_selected_present(self):
        """Mark the selected appointment as Present"""
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Info", "Please select an appointment in the list.")
            return
        vals = self.tree.item(sel[0], "values")
        appt_num = vals[0]
        
        # Update the appointment status to "Present" in the database
        conn = self.salon.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE appointments SET status = 'Present' WHERE appointment_number = ?
        ''', (appt_num,))
        conn.commit()
        conn.close()

        messagebox.showinfo("Marked", f"Appointment #{appt_num} marked as Present.")
        self.refresh_table_and_statuses()

    def mark_selected_done(self):
        """Mark the selected appointment as Done"""
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Info", "Please select an appointment in the list.")
            return
        vals = self.tree.item(sel[0], "values")
        appt_num = vals[0]
        
        # Update the appointment status to "Done" in the database
        conn = self.salon.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE appointments SET status = 'Done' WHERE appointment_number = ?
        ''', (appt_num,))
        conn.commit()
        conn.close()

        messagebox.showinfo("Marked", f"Appointment #{appt_num} marked as Done.")
        self.refresh_table_and_statuses()

    def remove_appointment_window(self):
        BLUE = "#000080"
        GOLD = "#FFD700"
        LIGHT_BLUE = "#E6F0FF"
        
        win = tk.Toplevel(self.root)
        win.title("Remove Appointment")
        win.geometry("350x200")  # Smaller window
        win.configure(bg="white")

        # Header
        header_frame = tk.Frame(win, bg=BLUE, height=40)
        header_frame.pack(fill="x")
        
        tk.Label(header_frame, text="Remove Appointment",
                 font=("Segoe UI", 12, "bold"), bg=BLUE, fg=GOLD).pack(pady=10)

        # Content
        content_frame = tk.Frame(win, bg="white")
        content_frame.pack(fill="both", expand=True, padx=20, pady=15)

        tk.Label(content_frame, text="Enter Appointment Number:",
                 font=("Segoe UI", 10, "bold"), bg="white", fg=BLUE).pack(pady=8)

        entry_frame = tk.Frame(content_frame, bg="white")
        entry_frame.pack(pady=10)
        
        entry = tk.Entry(entry_frame, width=15, font=("Segoe UI", 12), justify="center",
                        bg=LIGHT_BLUE, relief="solid", bd=1)
        entry.pack()
        entry.focus_set()

        def remove_now():
            number = entry.get().strip()
            if not number.isdigit():
                messagebox.showerror("Error", "Please enter a valid appointment number.")
                return

            result = self.salon.remove_appointment(number)

            if result == "Success":
                messagebox.showinfo("Removed", "✅ Appointment deleted successfully!")
                win.destroy()
                self.refresh_table_and_statuses()
            else:
                messagebox.showerror("Error", result)

        # Buttons
        btn_frame = tk.Frame(content_frame, bg="white")
        btn_frame.pack(pady=15)

        remove_btn = tk.Button(btn_frame, text="🗑️ Remove", bg="#FF4444", fg="white",
                             font=("Segoe UI", 10, "bold"), width=12, command=remove_now)
        remove_btn.pack(side="left", padx=8)

        cancel_btn = tk.Button(btn_frame, text="❌ Cancel", bg=BLUE, fg="white",
                             font=("Segoe UI", 10, "bold"), width=10, command=win.destroy)
        cancel_btn.pack(side="left", padx=8)

    def periodic_refresh(self):
        self.refresh_table_and_statuses()
        self.root.after(30000, self.periodic_refresh)

# =====================================================
# COMPACT LOGIN WINDOW (Blue & Gold Theme)
# =====================================================
class LoginWindow:
    def __init__(self, root, salon):
        BLUE = "#000080"
        GOLD = "#FFD700"
        LIGHT_BLUE = "#E6F0FF"
        DARK_BLUE = "#000050"
        
        self.root = root
        self.salon = salon
        root.title("Login - HAIR TODAY, DYE TOMORROW")

        # Set window size for ThinkPad X260
        self.root.geometry("500x400")
        self.root.configure(bg=LIGHT_BLUE)

        # Center the window
        self.root.eval('tk::PlaceWindow . center')

        # Main container
        main_frame = tk.Frame(root, bg=LIGHT_BLUE)
        main_frame.pack(expand=True, fill="both", padx=20, pady=20)

        # Header
        header_frame = tk.Frame(main_frame, bg=BLUE, height=80)
        header_frame.pack(fill="x", pady=(0, 30))
        
        tk.Label(header_frame, text="HAIR TODAY, DYE TOMORROW", font=("Helvetica", 20, "bold"),
                 bg=BLUE, fg=GOLD).pack(pady=15)
        
        tk.Label(header_frame, text="Salon Management System", font=("Segoe UI", 12, "italic"),
                 bg=BLUE, fg="white").pack()

        # Login container
        login_container = tk.Frame(main_frame, bg="white", bd=2, relief="groove",
                                 highlightbackground=GOLD, highlightthickness=2)
        login_container.pack(pady=10, ipadx=15, ipady=15)

        tk.Label(login_container, text="🔐 Staff Login", font=("Segoe UI", 18, "bold"),
                 bg="white", fg=BLUE).pack(pady=15)

        # Form frame
        form_frame = tk.Frame(login_container, bg="white")
        form_frame.pack(padx=30, pady=15)

        # Email
        tk.Label(form_frame, text="📧 Email:", font=("Segoe UI", 11, "bold"),
                 bg="white", fg=DARK_BLUE).grid(row=0, column=0, sticky="w", pady=10)
        
        self.email_entry = tk.Entry(form_frame, width=25, font=("Segoe UI", 10),
                                  bg=LIGHT_BLUE, relief="solid", bd=1)
        self.email_entry.grid(row=0, column=1, padx=12, pady=10)
        self.email_entry.insert(0, "amielsalon@gmail.com")

        # Password
        tk.Label(form_frame, text="🔒 Password:", font=("Segoe UI", 11, "bold"),
                 bg="white", fg=DARK_BLUE).grid(row=1, column=0, sticky="w", pady=10)
        
        self.password_entry = tk.Entry(form_frame, width=25, font=("Segoe UI", 10), 
                                     show="•", bg=LIGHT_BLUE, relief="solid", bd=1)
        self.password_entry.grid(row=1, column=1, padx=12, pady=10)
        self.password_entry.insert(0, "salon2025")

        # Login button
        login_btn = tk.Button(login_container, text="🚪 Login", width=15, bg=BLUE, fg="white",
                              font=("Segoe UI", 12, "bold"), height=1,
                              command=self.login)
        login_btn.pack(pady=20)
        
        # Add hover effect
        login_btn.bind("<Enter>", lambda e: login_btn.config(bg=DARK_BLUE, fg=GOLD))
        login_btn.bind("<Leave>", lambda e: login_btn.config(bg=BLUE, fg="white"))

        # Footer
        footer_frame = tk.Frame(main_frame, bg=LIGHT_BLUE)
        footer_frame.pack(side="bottom", pady=10)
        
        tk.Label(footer_frame, text="© 2025 HAIR TODAY, DYE TOMORROW Salon", 
                 font=("Segoe UI", 9), bg=LIGHT_BLUE, fg=BLUE).pack()

        # Bind Enter key for login
        root.bind("<Return>", lambda event: self.login())
        self.email_entry.bind("<Return>", lambda event: self.login())
        self.password_entry.bind("<Return>", lambda event: self.login())
        
        # Set focus to password field
        self.password_entry.focus_set()

    def login(self):
        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()

        if email == "amielsalon@gmail.com" and password == "salon2025":
            messagebox.showinfo("Success", "✅ Login Successful!")
            self.root.destroy()
            main = tk.Tk()
            SalonGUI(main, self.salon)
            main.mainloop()
        else:
            messagebox.showerror("Error", "❌ Invalid email or password.")

# =====================================================
# MAIN
# =====================================================
if __name__ == "__main__":
    salon_instance = Salon()
    root = tk.Tk()
    LoginWindow(root, salon_instance)
    root.mainloop()