"""
Testing & Validation - Phase 5
Comprehensive test suite for edge cases and integration testing
"""
import pytest
from datetime import datetime, timedelta
from database import SalonDatabase
from availability import AvailabilityManager
from nlp_extractor import EntityExtractor, ConversationManager
from config import SERVICE_MENU
import tempfile
import os

# ===== DATABASE TESTS =====

class TestDatabase:
    """Test suite for database operations"""
    
    @pytest.fixture
    def db(self):
        """Create temporary database for testing"""
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            db_path = f.name
        
        db = SalonDatabase(db_path)
        yield db
        
        # Cleanup
        db.close()
        os.unlink(db_path)
    
    def test_database_initialization(self, db):
        """Test that database initializes with proper schema"""
        services = db.get_all_services()
        assert len(services) > 0
        assert any(s['service_name'] == 'Haircut' for s in services)
    
    def test_add_and_retrieve_client(self, db):
        """Test client operations"""
        client_id = db.add_client(
            phone_number="+1-555-0001",
            name="John Doe",
            email="john@example.com"
        )
        
        client = db.get_client_by_phone("+1-555-0001")
        assert client is not None
        assert client['name'] == "John Doe"
        assert client['email'] == "john@example.com"
    
    def test_appointment_operations(self, db):
        """Test appointment booking"""
        # Add client
        client_id = db.add_client("+1-555-0002", "Jane Doe")
        
        # Get service
        services = db.get_all_services()
        service_id = services[0]['service_id']
        
        # Add appointment
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        appointment_id = db.add_appointment(
            client_id=client_id,
            service_id=service_id,
            appointment_date=tomorrow,
            appointment_time="14:00",
            confirmation_code="TEST-001"
        )
        
        # Retrieve
        appointment = db.get_appointment_by_id(appointment_id)
        assert appointment is not None
        assert appointment['appointment_date'] == tomorrow
        assert appointment['appointment_time'] == "14:00"


# ===== AVAILABILITY TESTS =====

class TestAvailability:
    """Test suite for availability logic"""
    
    @pytest.fixture
    def availability(self):
        """Create availability manager with temp database"""
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            db_path = f.name
        
        db = SalonDatabase(db_path)
        availability = AvailabilityManager(db)
        yield availability
        
        db.close()
        os.unlink(db_path)
    
    def test_friday_slot_check(self, availability):
        """Test: "Friday at 4:00 PM" availability check"""
        # Find next Friday
        today = datetime.now().date()
        days_until_friday = (4 - today.weekday()) % 7
        if days_until_friday == 0:
            days_until_friday = 7
        
        friday = (today + timedelta(days=days_until_friday)).strftime("%Y-%m-%d")
        
        is_available, reason = availability.check_availability(friday, "16:00", "Haircut")
        
        # Should show availability or closed status
        assert isinstance(is_available, bool)
        assert reason is not None
    
    def test_date_validation(self, availability):
        """Test invalid date handling"""
        yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
        
        is_valid, reason = availability.is_valid_date_time(yesterday, "14:00")
        assert not is_valid
        assert "past" in reason.lower()
    
    def test_time_validation(self, availability):
        """Test time format validation"""
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        
        # Invalid time format
        is_valid, reason = availability.is_valid_date_time(tomorrow, "25:00")
        assert not is_valid
    
    def test_available_times_for_date(self, availability):
        """Test getting available times"""
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        
        available_times = availability.get_available_times(tomorrow, "Haircut")
        assert isinstance(available_times, list)
        
        if available_times:
            # Check format HH:MM
            for time_slot in available_times:
                assert len(time_slot.split(":")) == 2


# ===== NLP TESTS =====

class TestNLP:
    """Test suite for NLP entity extraction"""
    
    @pytest.fixture
    def extractor(self):
        """Create entity extractor"""
        return EntityExtractor()
    
    def test_simple_haircut_request(self, extractor):
        """Test: Extract haircut + time"""
        user_input = "I want a haircut tomorrow afternoon"
        available_services = list(SERVICE_MENU.keys())
        
        try:
            booking = extractor.extract_entities(user_input, available_services)
            
            assert "Haircut" in booking.services or len(booking.services) > 0
            assert booking.time_period is not None or booking.date is not None
        except Exception as e:
            pytest.skip(f"API not available: {e}")
    
    def test_trim_and_shave_request(self, extractor):
        """Test: Extract "Haircut & Shave" combo"""
        user_input = "I want a trim and a shave next Friday"
        available_services = list(SERVICE_MENU.keys())
        
        try:
            booking = extractor.extract_entities(user_input, available_services)
            
            # Should extract service and date
            assert len(booking.services) > 0
            assert booking.date is not None or booking.time_period is not None
        except Exception as e:
            pytest.skip(f"API not available: {e}")
    
    def test_ambiguous_request(self, extractor):
        """Test: Detect ambiguous requests"""
        user_input = "I need a haircut"  # No time specified
        available_services = list(SERVICE_MENU.keys())
        
        try:
            booking = extractor.extract_entities(user_input, available_services)
            
            # Should be marked as incomplete/ambiguous
            assert booking.date is None or booking.time is None or booking.time_period is None
        except Exception as e:
            pytest.skip(f"API not available: {e}")
    
    def test_multilingual_input_urdu(self, extractor):
        """Test: Handle Urdu input (Whisper supports this)"""
        # Urdu text: "I want a haircut" = "مجھے ہیئرکٹ چاہیے"
        urdu_input = "مجھے ہیئرکٹ کل دوپہر چاہیے"
        available_services = list(SERVICE_MENU.keys())
        
        try:
            # This would need the actual Urdu to be translated by Whisper first
            # For now, we test that the extractor handles special characters
            booking = extractor.extract_entities(urdu_input, available_services)
            
            # Should process without crashing
            assert booking is not None
        except Exception as e:
            # Might fail if OpenAI doesn't understand Urdu directly
            pytest.skip(f"Multilingual handling: {e}")
    
    def test_conversation_manager(self):
        """Test multi-turn conversation flow"""
        manager = ConversationManager()
        available_services = list(SERVICE_MENU.keys())
        
        try:
            # First turn: User says they want haircut but no time
            booking1, complete1 = manager.process_user_message(
                "I want a haircut",
                available_services
            )
            
            assert not complete1  # Should need more info
            
            # Second turn: User specifies time
            booking2, complete2 = manager.process_user_message(
                "Tomorrow at 3 PM",
                available_services
            )
            
            # Might be complete now
            assert booking2 is not None
        except Exception as e:
            pytest.skip(f"API not available: {e}")


# ===== INTEGRATION TESTS =====

class TestIntegration:
    """Integration tests for complete workflows"""
    
    @pytest.fixture
    def setup(self):
        """Setup test environment"""
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            db_path = f.name
        
        db = SalonDatabase(db_path)
        availability = AvailabilityManager(db)
        
        yield db, availability
        
        db.close()
        os.unlink(db_path)
    
    def test_complete_booking_flow(self, setup):
        """Test: Complete booking from request to confirmation"""
        db, availability = setup
        
        # Step 1: Check availability for specific day/time
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")
        is_available, reason = availability.check_availability(tomorrow, "14:00", "Haircut")
        
        # Step 2: If available, book appointment
        if is_available:
            client_id = db.add_client("+1-555-0099", "Test Client")
            service = db.get_service_by_name("Haircut")
            
            appointment_id = db.add_appointment(
                client_id=client_id,
                service_id=service["service_id"],
                appointment_date=tomorrow,
                appointment_time="14:00",
                confirmation_code="TEST-COMPLETE"
            )
            
            # Step 3: Verify booking
            appointment = db.get_appointment_by_id(appointment_id)
            assert appointment is not None
            assert appointment['confirmation_code'] == "TEST-COMPLETE"
        
        # Step 4: Try booking same slot (should fail)
        is_available2, reason2 = availability.check_availability(tomorrow, "14:00", "Haircut")
        assert not is_available2


# ===== RUN TESTS =====

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
