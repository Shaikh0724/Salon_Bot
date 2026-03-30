"""
Availability Logic - Phase 1
Handles checking slot availability and suggesting available times
"""
from datetime import datetime, timedelta
from database import SalonDatabase
from config import WORKING_HOURS, TIME_SLOT_INTERVAL

class AvailabilityManager:
    """Manages salon availability and time slot logic"""
    
    def __init__(self, db=None):
        self.db = db or SalonDatabase()
    
    def is_salon_open_today(self):
        """Check if salon is open today"""
        today = datetime.now().strftime("%A")
        hours = WORKING_HOURS.get(today, {})
        return not hours.get("closed", False)
    
    def get_salon_hours(self, day=None):
        """Get salon hours for a specific day"""
        if day is None:
            day = datetime.now().strftime("%A")
        
        hours = WORKING_HOURS.get(day, {})
        if hours.get("closed"):
            return f"{day}: Closed"
        
        start = hours.get("start", 9)
        end = hours.get("end", 18)
        return f"{day}: {start:02d}:00 - {end:02d}:00"
    
    def is_valid_date_time(self, date_str, time_str):
        """
        Validate if a date and time combination is valid
        Args:
            date_str: YYYY-MM-DD format
            time_str: HH:MM format
        Returns: (is_valid, reason)
        """
        try:
            date_obj = datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            return False, "Invalid date format. Use YYYY-MM-DD"
        
        try:
            time_obj = datetime.strptime(time_str, "%H:%M")
        except ValueError:
            return False, "Invalid time format. Use HH:MM"
        
        # Check if date is in the past
        if date_obj.date() < datetime.now().date():
            return False, "Cannot book for past dates"
        
        # Check if salon is open on that day
        day_name = date_obj.strftime("%A")
        hours = WORKING_HOURS.get(day_name, {})
        
        if hours.get("closed"):
            return False, f"Salon is closed on {day_name}s"
        
        # Check if time is within working hours
        start_hour = hours.get("start", 9)
        end_hour = hours.get("end", 18)
        hour, minute = map(int, time_str.split(":"))
        
        if hour < start_hour or (hour == end_hour and minute > 0) or hour >= end_hour:
            return False, f"Outside working hours ({start_hour:02d}:00 - {end_hour:02d}:00)"
        
        return True, "Valid"
    
    def check_availability(self, date_str, time_str, service_name):
        """
        Check if a specific slot is available
        Args:
            date_str: YYYY-MM-DD format
            time_str: HH:MM format
            service_name: Name of the service
        Returns: (is_available, reason)
        """
        # Validate date and time
        is_valid, reason = self.is_valid_date_time(date_str, time_str)
        if not is_valid:
            return False, reason
        
        # Get service duration
        service = self.db.get_service_by_name(service_name)
        if not service:
            return False, f"Service '{service_name}' not found"
        
        duration = service["duration_minutes"]
        
        # Check if time slot is available
        if self.db.is_time_slot_available(date_str, time_str, duration):
            return True, "Slot available"
        else:
            return False, f"Time slot already booked. Duration needed: {duration} mins"
    
    def get_available_times(self, date_str, service_name):
        """
        Get all available times for a specific date and service
        Args:
            date_str: YYYY-MM-DD format
            service_name: Name of the service
        Returns: List of available times in HH:MM format
        """
        service = self.db.get_service_by_name(service_name)
        if not service:
            return []
        
        # Validate date
        is_valid, _ = self.is_valid_date_time(date_str, "09:00")
        if not is_valid:
            return []
        
        day_name = datetime.strptime(date_str, "%Y-%m-%d").strftime("%A")
        hours = WORKING_HOURS.get(day_name, {})
        start_hour = hours.get("start", 9)
        end_hour = hours.get("end", 18)
        duration = service["duration_minutes"]
        
        available_times = []
        for hour in range(start_hour, end_hour):
            for minute in range(0, 60, TIME_SLOT_INTERVAL):
                time_str = f"{hour:02d}:{minute:02d}"
                if self.db.is_time_slot_available(date_str, time_str, duration):
                    available_times.append(time_str)
        
        return available_times
    
    def get_next_available_date(self, service_name):
        """Get the next available date for a service"""
        service = self.db.get_service_by_name(service_name)
        if not service:
            return None
        
        check_date = datetime.now().date()
        duration = service["duration_minutes"]
        
        for _ in range(30):  # Check up to 30 days
            day_name = check_date.strftime("%A")
            hours = WORKING_HOURS.get(day_name, {})
            
            if not hours.get("closed"):
                date_str = check_date.strftime("%Y-%m-%d")
                available_times = self.get_available_times(date_str, service_name)
                if available_times:
                    return date_str
            
            check_date += timedelta(days=1)
        
        return None
    
    def suggest_alternatives(self, date_str, time_str, service_name, num_suggestions=3):
        """
        Suggest alternative times if requested slot is not available
        Args:
            date_str: Original date (YYYY-MM-DD)
            time_str: Original time (HH:MM)
            service_name: Service name
            num_suggestions: Number of alternatives to suggest
        Returns: List of (date, time) tuples
        """
        service = self.db.get_service_by_name(service_name)
        if not service:
            return []
        
        duration = service["duration_minutes"]
        suggestions = []
        check_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        
        # First, try same day later
        hour, minute = map(int, time_str.split(":"))
        for offset_hours in range(1, 8):
            new_hour = hour + offset_hours
            if new_hour < 18:  # Before closing
                new_time = f"{new_hour:02d}:{minute:02d}"
                date_str_check = check_date.strftime("%Y-%m-%d")
                if self.db.is_time_slot_available(date_str_check, new_time, duration):
                    suggestions.append((date_str_check, new_time))
                    if len(suggestions) >= num_suggestions:
                        return suggestions
        
        # Then, try next days
        check_date += timedelta(days=1)
        for _ in range(14):  # Check next 14 days
            day_name = check_date.strftime("%A")
            hours = WORKING_HOURS.get(day_name, {})
            
            if not hours.get("closed"):
                date_str_check = check_date.strftime("%Y-%m-%d")
                # Try to get this day's first two available slots
                available_times = self.get_available_times(date_str_check, service_name)
                for available_time in available_times[:2]:
                    suggestions.append((date_str_check, available_time))
                    if len(suggestions) >= num_suggestions:
                        return suggestions
            
            check_date += timedelta(days=1)
        
        return suggestions


if __name__ == "__main__":
    # Test availability logic
    db = SalonDatabase()
    availability = AvailabilityManager(db)
    
    # Test 1: Check if slot is available
    print("=== Test 1: Check Availability ===")
    tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    is_available, reason = availability.check_availability(tomorrow, "14:00", "Haircut")
    print(f"Tomorrow at 14:00 for Haircut: {is_available} - {reason}")
    
    # Test 2: Get available times
    print("\n=== Test 2: Available Times ===")
    available_times = availability.get_available_times(tomorrow, "Haircut")
    print(f"Available times on {tomorrow}: {available_times[:5]}")
    
    # Test 3: Get next available date
    print("\n=== Test 3: Next Available Date ===")
    next_date = availability.get_next_available_date("Haircut")
    print(f"Next available date for Haircut: {next_date}")
    
    # Test 4: Salon hours
    print("\n=== Test 4: Salon Hours ===")
    for day in ["Monday", "Friday", "Sunday"]:
        print(f"{availability.get_salon_hours(day)}")
    
    db.close()
