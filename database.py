"""
Database module for Salon Agent - Phase 1
Handles SQLite database setup and operations for Services, Appointments, and Client_Info
"""
import sqlite3
import os
from datetime import datetime
from config import DATABASE_PATH, SERVICE_MENU

class SalonDatabase:
    """Manages all database operations for the salon"""
    
    def __init__(self, db_path=DATABASE_PATH):
        self.db_path = db_path
        self.conn = None
        self.ensure_data_directory()
        self.connect()
        self.initialize_schema()
    
    def ensure_data_directory(self):
        """Create data directory if it doesn't exist"""
        data_dir = os.path.dirname(self.db_path)
        if data_dir and not os.path.exists(data_dir):
            os.makedirs(data_dir)
    
    def connect(self):
        """Connect to the database"""
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
    
    def close(self):
        """Close the database connection"""
        if self.conn:
            self.conn.close()
    
    def initialize_schema(self):
        """Create or verify all required tables"""
        cursor = self.conn.cursor()
        
        # Services Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS services (
                service_id INTEGER PRIMARY KEY AUTOINCREMENT,
                service_name TEXT UNIQUE NOT NULL,
                duration_minutes INTEGER NOT NULL,
                price REAL NOT NULL,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Client_Info Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS client_info (
                client_id INTEGER PRIMARY KEY AUTOINCREMENT,
                phone_number TEXT UNIQUE NOT NULL,
                name TEXT,
                email TEXT,
                preferred_service TEXT,
                last_visit TIMESTAMP,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Appointments Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS appointments (
                appointment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_id INTEGER,
                service_id INTEGER,
                appointment_date TEXT NOT NULL,
                appointment_time TEXT NOT NULL,
                status TEXT DEFAULT 'scheduled',
                confirmation_code TEXT UNIQUE,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                reminder_sent BOOLEAN DEFAULT 0,
                FOREIGN KEY (client_id) REFERENCES client_info(client_id),
                FOREIGN KEY (service_id) REFERENCES services(service_id)
            )
        """)
        
        # Create indexes for faster queries
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_appointments_date 
            ON appointments(appointment_date)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_appointments_client 
            ON appointments(client_id)
        """)
        
        self.conn.commit()
        
        # Load default services if table is empty
        cursor.execute("SELECT COUNT(*) FROM services")
        if cursor.fetchone()[0] == 0:
            self._load_default_services()
    
    def _load_default_services(self):
        """Load default services from config"""
        cursor = self.conn.cursor()
        for service_name, details in SERVICE_MENU.items():
            cursor.execute("""
                INSERT INTO services (service_name, duration_minutes, price, description)
                VALUES (?, ?, ?, ?)
            """, (
                service_name,
                details["duration_minutes"],
                details["price"],
                details["description"]
            ))
        self.conn.commit()
    
    # ===== SERVICES OPERATIONS =====
    
    def get_all_services(self):
        """Retrieve all available services"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM services ORDER BY service_name")
        return [dict(row) for row in cursor.fetchall()]
    
    def get_service_by_name(self, service_name):
        """Get service details by name"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM services WHERE service_name = ?", (service_name,))
        row = cursor.fetchone()
        return dict(row) if row else None
    
    def get_service_duration(self, service_name):
        """Get duration of a service in minutes"""
        service = self.get_service_by_name(service_name)
        return service["duration_minutes"] if service else 30
    
    # ===== CLIENT OPERATIONS =====
    
    def add_client(self, phone_number, name=None, email=None, preferred_service=None):
        """Add a new client or return existing"""
        cursor = self.conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO client_info (phone_number, name, email, preferred_service)
                VALUES (?, ?, ?, ?)
            """, (phone_number, name, email, preferred_service))
            self.conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            # Client already exists
            cursor.execute("SELECT client_id FROM client_info WHERE phone_number = ?", (phone_number,))
            return cursor.fetchone()[0]
    
    def get_client_by_phone(self, phone_number):
        """Get client by phone number"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM client_info WHERE phone_number = ?", (phone_number,))
        row = cursor.fetchone()
        return dict(row) if row else None
    
    def update_client(self, client_id, **kwargs):
        """Update client information"""
        cursor = self.conn.cursor()
        allowed_fields = ["name", "email", "preferred_service", "notes"]
        updates = {k: v for k, v in kwargs.items() if k in allowed_fields}
        
        if not updates:
            return
        
        set_clause = ", ".join([f"{k} = ?" for k in updates.keys()])
        values = list(updates.values()) + [client_id]
        cursor.execute(f"UPDATE client_info SET {set_clause} WHERE client_id = ?", values)
        self.conn.commit()
    
    # ===== APPOINTMENT OPERATIONS =====
    
    def add_appointment(self, client_id, service_id, appointment_date, appointment_time, confirmation_code=None, notes=None):
        """Add a new appointment"""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO appointments (client_id, service_id, appointment_date, appointment_time, confirmation_code, notes)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (client_id, service_id, appointment_date, appointment_time, confirmation_code, notes))
        self.conn.commit()
        return cursor.lastrowid
    
    def get_appointments_by_date(self, date_str):
        """Get all appointments for a specific date (YYYY-MM-DD)"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT a.*, s.service_name, s.duration_minutes, c.name, c.phone_number
            FROM appointments a
            JOIN services s ON a.service_id = s.service_id
            JOIN client_info c ON a.client_id = c.client_id
            WHERE a.appointment_date = ? AND a.status = 'scheduled'
            ORDER BY a.appointment_time
        """, (date_str,))
        return [dict(row) for row in cursor.fetchall()]
    
    def get_appointment_by_id(self, appointment_id):
        """Get appointment details"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT a.*, s.service_name, s.duration_minutes, s.price, c.name, c.phone_number
            FROM appointments a
            JOIN services s ON a.service_id = s.service_id
            JOIN client_info c ON a.client_id = c.client_id
            WHERE a.appointment_id = ?
        """, (appointment_id,))
        row = cursor.fetchone()
        return dict(row) if row else None
    
    def is_time_slot_available(self, date_str, time_str, service_duration):
        """
        Check if a time slot is available
        Args:
            date_str: Date in YYYY-MM-DD format
            time_str: Time in HH:MM format
            service_duration: Duration in minutes
        Returns: Boolean
        """
        cursor = self.conn.cursor()
        
        # Convert time string to minutes for calculation
        start_hour, start_minute = map(int, time_str.split(":"))
        start_minutes = start_hour * 60 + start_minute
        end_minutes = start_minutes + service_duration
        
        # Get all appointments for that day
        appointments = self.get_appointments_by_date(date_str)
        
        for appt in appointments:
            appt_hour, appt_minute = map(int, appt["appointment_time"].split(":"))
            appt_start = appt_hour * 60 + appt_minute
            appt_end = appt_start + appt["duration_minutes"]
            
            # Check for overlap
            if not (end_minutes <= appt_start or start_minutes >= appt_end):
                return False
        
        return True
    
    def get_next_available_slots(self, service_duration, num_slots=5):
        """
        Get next available time slots
        Args:
            service_duration: Duration in minutes
            num_slots: Number of slots to return
        Returns: List of (date, time) tuples
        """
        from datetime import datetime, timedelta
        from config import WORKING_HOURS, TIME_SLOT_INTERVAL
        
        available_slots = []
        check_date = datetime.now().date()
        
        while len(available_slots) < num_slots:
            day_name = check_date.strftime("%A")
            
            if day_name not in WORKING_HOURS or WORKING_HOURS[day_name].get("closed"):
                check_date += timedelta(days=1)
                continue
            
            working_hours = WORKING_HOURS[day_name]
            start_hour = working_hours["start"]
            end_hour = working_hours["end"]
            
            # Generate time slots for this day
            for hour in range(start_hour, end_hour):
                for minute in range(0, 60, TIME_SLOT_INTERVAL):
                    time_str = f"{hour:02d}:{minute:02d}"
                    date_str = check_date.strftime("%Y-%m-%d")
                    
                    if self.is_time_slot_available(date_str, time_str, service_duration):
                        available_slots.append((date_str, time_str))
                        if len(available_slots) >= num_slots:
                            break
            
            check_date += timedelta(days=1)
        
        return available_slots[:num_slots]
    
    def cancel_appointment(self, appointment_id):
        """Cancel an appointment"""
        cursor = self.conn.cursor()
        cursor.execute("""
            UPDATE appointments SET status = 'cancelled' WHERE appointment_id = ?
        """, (appointment_id,))
        self.conn.commit()
    
    def get_upcoming_appointments(self, limit=10):
        """Get upcoming appointments"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT a.*, s.service_name, s.duration_minutes, s.price, c.name, c.phone_number, c.email
            FROM appointments a
            JOIN services s ON a.service_id = s.service_id
            JOIN client_info c ON a.client_id = c.client_id
            WHERE a.status = 'scheduled' 
            AND a.appointment_date >= DATE('now')
            ORDER BY a.appointment_date, a.appointment_time
            LIMIT ?
        """, (limit,))
        return [dict(row) for row in cursor.fetchall()]


if __name__ == "__main__":
    # Test the database
    db = SalonDatabase()
    print("✓ Database initialized successfully")
    print(f"✓ Services loaded: {len(db.get_all_services())}")
    print("\nServices:")
    for service in db.get_all_services():
        print(f"  - {service['service_name']}: {service['duration_minutes']} mins, ${service['price']}")
    db.close()
