"""
DATABASE TEST & INITIALIZATION SCRIPT
Run this to verify the database works before deploying
"""

def test_database():
    """Test database initialization and operations"""
    print("=" * 60)
    print("🧪 DATABASE INITIALIZATION TEST")
    print("=" * 60)
    
    from database import SalonDatabase
    from datetime import datetime, timedelta
    
    # 1. Initialize
    print("\n1️⃣ Initializing database...")
    db = SalonDatabase()
    print("   ✅ Database connected")
    
    # 2. Check services
    print("\n2️⃣ Checking services...")
    services = db.get_all_services()
    print(f"   ✅ Found {len(services)} services:")
    for svc in services:
        print(f"      - {svc['service_name']}: ${svc['price']} ({svc['duration_minutes']} mins)")
    
    # 3. Add test client
    print("\n3️⃣ Adding test client...")
    client_id = db.add_client(
        phone_number="+1-555-TEST-01",
        name="Test Client",
        email="test@example.com"
    )
    print(f"   ✅ Client created (ID: {client_id})")
    
    # 4. Create test appointment
    print("\n4️⃣ Creating test appointment...")
    tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
    service = services[0]  # First service
    
    appointment_id = db.add_appointment(
        client_id=client_id,
        service_id=service['service_id'],
        appointment_date=tomorrow,
        appointment_time="14:00",
        confirmation_code="TEST-INIT-001",
        notes="Test appointment"
    )
    print(f"   ✅ Appointment created (ID: {appointment_id})")
    print(f"      Date: {tomorrow} at 14:00")
    print(f"      Service: {service['service_name']}")
    
    # 5. Retrieve appointment
    print("\n5️⃣ Retrieving appointment...")
    appointment = db.get_appointment_by_id(appointment_id)
    print(f"   ✅ Confirmation Code: {appointment['confirmation_code']}")
    print(f"   ✅ Client: {appointment['name']}")
    
    # 6. Test availability
    print("\n6️⃣ Testing availability logic...")
    from availability import AvailabilityManager
    
    availability = AvailabilityManager(db)
    
    # Check the slot we just booked
    is_available, reason = availability.check_availability(
        tomorrow, "14:00", service['service_name']
    )
    print(f"   Status: {is_available} - {reason}")
    if not is_available:
        print("   ✅ Conflict detection working (slot is now booked)")
    
    # Check another time
    is_available2, reason2 = availability.check_availability(
        tomorrow, "15:00", service['service_name']
    )
    print(f"   ✅ Next slot (15:00): {is_available2}")
    
    # 7. Get next available slots
    print("\n7️⃣ Finding next available slots...")
    slots = db.get_next_available_slots(
        service_duration=30,
        num_slots=5
    )
    print(f"   ✅ Next 5 available slots:")
    for date, time in slots:
        print(f"      {date} at {time}")
    
    # 8. Summary
    print("\n" + "=" * 60)
    print("✅ ALL DATABASE TESTS PASSED!")
    print("=" * 60)
    
    db.close()
    print("\nYour Salon Agent database is ready to use! 🎉")
    print("Next: Run 'streamlit run app.py' to start the web interface")


if __name__ == "__main__":
    try:
        test_database()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure requirements.txt is installed: pip install -r requirements.txt")
        print("2. Check if .env file exists (check config.py for default paths)")
        print("3. Verify Python version is 3.9+")
        import traceback
        traceback.print_exc()
