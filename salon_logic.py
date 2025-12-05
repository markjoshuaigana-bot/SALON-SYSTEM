from datetime import datetime, timedelta
from database_handler import DatabaseHandler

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