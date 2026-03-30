"""
Integration Examples - How to Use Salon Agent in Your Code
"""

# ===== EXAMPLE 1: Simple Booking Request =====
def example_voice_booking():
    """Example: Voice-based booking"""
    from nlp_extractor import EntityExtractor
    from database import SalonDatabase
    from availability import AvailabilityManager
    from config import SERVICE_MENU
    
    # 1. Extract entities from voice/text
    extractor = EntityExtractor()
    booking = extractor.extract_entities(
        "I want a haircut tomorrow afternoon",
        list(SERVICE_MENU.keys())
    )
    
    print(f"Requested service: {booking.services}")
    print(f"Date: {booking.date}")
    print(f"Time period: {booking.time_period}")
    
    # 2. Check availability
    db = SalonDatabase()
    availability = AvailabilityManager(db)
    
    is_available, reason = availability.check_availability(
        booking.date,
        booking.time or "14:00",
        booking.services[0]
    )
    
    if is_available:
        print("✅ Slot available!")
        
        # 3. Create booking
        client_id = db.add_client("+1-555-0001", "John Doe")
        service = db.get_service_by_name(booking.services[0])
        
        appointment_id = db.add_appointment(
            client_id=client_id,
            service_id=service["service_id"],
            appointment_date=booking.date,
            appointment_time=booking.time,
            confirmation_code="SALON-ABC123"
        )
        
        print(f"Booking created! ID: {appointment_id}")
    else:
        print(f"❌ Not available: {reason}")
    
    db.close()


# ===== EXAMPLE 2: Availability Checking =====
def example_check_slots():
    """Example: Find next available slots"""
    from database import SalonDatabase
    from availability import AvailabilityManager
    from datetime import datetime, timedelta
    
    db = SalonDatabase()
    availability = AvailabilityManager(db)
    
    # Find next 5 available slots for Haircut
    slots = db.get_next_available_slots(
        service_duration=30,  # Haircut duration
        num_slots=5
    )
    
    print("Next 5 available slots:")
    for date, time in slots:
        print(f"  {date} at {time}")
    
    db.close()


# ===== EXAMPLE 3: Admin Operations =====
def example_admin_view():
    """Example: Admin checking appointments"""
    from database import SalonDatabase
    from datetime import datetime
    import pandas as pd
    
    db = SalonDatabase()
    
    # Get all upcoming appointments
    appointments = db.get_upcoming_appointments(limit=20)
    
    # Convert to DataFrame for easy viewing
    df = pd.DataFrame(appointments)
    
    print("=== Upcoming Appointments ===")
    print(df[['name', 'service_name', 'appointment_date', 'appointment_time', 'price']])
    
    # Calculate revenue
    total_revenue = df['price'].sum()
    print(f"\n💰 Total potential revenue: ${total_revenue}")
    
    db.close()


# ===== EXAMPLE 4: Multi-Turn Conversation =====
def example_conversation():
    """Example: Multi-turn NLP conversation"""
    from nlp_extractor import ConversationManager
    from config import SERVICE_MENU
    
    manager = ConversationManager()
    available_services = list(SERVICE_MENU.keys())
    
    # Turn 1: User wants something but no specific time
    booking1, complete1 = manager.process_user_message(
        "I want a haircut",
        available_services
    )
    print(f"Turn 1 - Complete: {complete1}")
    
    if not complete1:
        # Ask for clarification
        clarification = manager.extractor.clarify_missing_info(booking1)
        print(f"Bot: {clarification}")
        
        # Turn 2: User responds with more info
        booking2, complete2 = manager.process_user_message(
            "Tomorrow at 2 PM please",
            available_services
        )
        print(f"Turn 2 - Complete: {complete2}")
    
    # Show confirmation message
    confirmation = manager.get_confirmation_message(booking2)
    print(f"\n{confirmation}")


# ===== EXAMPLE 5: Voice Recording & Transcription =====
def example_voice_transcription():
    """Example: Record and transcribe voice"""
    from voice_integration import SpeechToText, TextToSpeech
    
    # Initialize STT
    stt = SpeechToText(model_name="base")
    
    # Option 1: Transcribe existing file
    result = stt.transcribe_audio("audio_recording.wav", language="en")
    print(f"Transcribed: {result['text']}")
    print(f"Language detected: {result['language']}")
    
    # Option 2: Record from microphone (requires audio device)
    # result = stt.transcribe_from_microphone(duration_seconds=10)
    
    # Respond with text-to-speech
    tts = TextToSpeech(provider="openai")
    # tts.speak(f"I understood: {result['text']}")


# ===== EXAMPLE 6: Custom Service Addition =====
def example_add_service():
    """Example: Dynamically add a new service"""
    from database import SalonDatabase
    
    db = SalonDatabase()
    cursor = db.conn.cursor()
    
    # Add a new service
    cursor.execute("""
        INSERT INTO services (service_name, duration_minutes, price, description)
        VALUES (?, ?, ?, ?)
    """, (
        "Beard Trim",
        15,
        25,
        "Quick beard maintenance and shaping"
    ))
    db.conn.commit()
    
    print("✅ Service 'Beard Trim' added successfully!")
    
    # Verify
    services = db.get_all_services()
    print(f"Total services: {len(services)}")
    for service in services:
        print(f"  - {service['service_name']}: ${service['price']}")
    
    db.close()


# ===== EXAMPLE 7: Generate Availability Report =====
def example_availability_report():
    """Example: Generate availability report"""
    from database import SalonDatabase
    from availability import AvailabilityManager
    from datetime import datetime, timedelta
    
    db = SalonDatabase()
    availability = AvailabilityManager(db)
    
    print("=== Weekly Availability Report ===\n")
    
    for day_offset in range(7):
        date = (datetime.now() + timedelta(days=day_offset)).date()
        date_str = date.strftime("%Y-%m-%d")
        day_name = date.strftime("%A")
        
        # Get available slots for Haircut
        available_slots = availability.get_available_times(date_str, "Haircut")
        
        print(f"{day_name} ({date_str})")
        if available_slots:
            print(f"  Available: {', '.join(available_slots[:5])}")
            if len(available_slots) > 5:
                print(f"  ... and {len(available_slots) - 5} more")
        else:
            print(f"  No availability")
        print()
    
    db.close()


# ===== EXAMPLE 8: Testing the NLP =====
def example_nlp_testing():
    """Example: Test NLP with various inputs"""
    from nlp_extractor import EntityExtractor
    from config import SERVICE_MENU
    
    extractor = EntityExtractor()
    available_services = list(SERVICE_MENU.keys())
    
    test_cases = [
        "I want a haircut tomorrow afternoon",
        "Can I get a facial on Friday at 3 PM?",
        "Shave and trim next Monday morning",
        "I need something this week",
    ]
    
    for user_input in test_cases:
        print(f"\n📝 Input: {user_input}")
        try:
            booking = extractor.extract_entities(user_input, available_services)
            print(f"✅ Services: {booking.services}")
            print(f"✅ Date: {booking.date}")
            print(f"✅ Time: {booking.time}")
            print(f"✅ Time Period: {booking.time_period}")
        except Exception as e:
            print(f"❌ Error: {e}")


# ===== RUN EXAMPLES =====
if __name__ == "__main__":
    import sys
    
    examples = {
        "1": ("Voice Booking", example_voice_booking),
        "2": ("Check Availability", example_check_slots),
        "3": ("Admin View", example_admin_view),
        "4": ("Conversation Flow", example_conversation),
        "5": ("Voice Transcription", example_voice_transcription),
        "6": ("Add Service", example_add_service),
        "7": ("Availability Report", example_availability_report),
        "8": ("NLP Testing", example_nlp_testing),
    }
    
    print("=== Salon Agent Examples ===\n")
    for key, (name, _) in examples.items():
        print(f"{key}. {name}")
    
    choice = input("\nChoose example (1-8): ").strip()
    
    if choice in examples:
        name, func = examples[choice]
        print(f"\n🚀 Running: {name}\n")
        try:
            func()
        except Exception as e:
            print(f"❌ Error: {e}")
            print("\nTip: Make sure .env is configured with API keys!")
    else:
        print("Invalid choice")
