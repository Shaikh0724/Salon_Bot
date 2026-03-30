# 🏛️ Salon Agent - Voice-Enabled Booking System

A modern, AI-powered salon booking platform with voice capabilities, NLP entity extraction, and a professional web interface.

## 📋 Project Overview

The Salon Agent is built across 5 phases that create a complete booking ecosystem:

```
Phase 1: Foundation (Database & Logic)
    ├─ SQLite Database Schema
    ├─ Services Management
    └─ Availability Logic

Phase 2: Intelligence (NLP & Understanding)
    ├─ Entity Extraction (LangChain)
    ├─ Prompt Templates
    └─ Conversation Manager

Phase 3: Voice (Interface)
    ├─ Speech-to-Text (Whisper)
    ├─ Text-to-Speech (ElevenLabs/OpenAI)
    └─ Microphone UI

Phase 4: Frontend (User Experience)
    ├─ Service Gallery
    ├─ Booking Forms
    ├─ Confirmation Screens
    └─ Admin Dashboard

Phase 5: Testing & Deploy (Production Ready)
    ├─ Test Suite
    ├─ Edge Case Handling
    └─ Deployment Guides
```

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- OpenAI API Key
- (Optional) ElevenLabs API Key for voice output

### 1. Setup Environment

```bash
# Clone/Navigate to project
cd Salon_Agent

# Create virtual environment (if needed)
python -m venv .venv
.venv\Scripts\activate  # Windows
# or: source .venv/bin/activate  # Mac/Linux

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure API Keys

```bash
# Copy example .env
cp .env.example .env

# Edit .env with your API keys
# OPENAI_API_KEY=sk-...
# ELEVENLABS_API_KEY=...
```

### 3. Initialize Database (Optional - auto-creates)

```bash
python database.py
# Output: ✓ Database initialized successfully
```

### 4. Run the Application

```bash
streamlit run app.py
```

Visit: `http://localhost:8501`

## 📁 Project Structure

```
Salon_Agent/
├── config.py                 # Configuration & settings
├── database.py              # SQLite database operations
├── availability.py          # Slot availability logic
├── nlp_extractor.py         # NLP & entity extraction
├── voice_integration.py     # STT & TTS capabilities
├── frontend_components.py   # Reusable UI components
├── app.py                   # Main Streamlit application
├── test_salon_agent.py      # Test suite
├── requirements.txt         # Python dependencies
├── .env.example            # Environment template
├── DEPLOYMENT.md           # Deployment guide
└── data/
    └── salon.db            # SQLite database (auto-created)
```

## 🎯 Key Features

### Phase 1: Database & Availability
- ✅ SQLite database with Services, Clients, Appointments tables
- ✅ Automatic service menu loading
- ✅ Time slot availability checking
- ✅ Conflict detection

**Example Usage:**
```python
from database import SalonDatabase
from availability import AvailabilityManager

db = SalonDatabase()
availability = AvailabilityManager(db)

# Check if Friday 4 PM is available for Haircut
is_available, reason = availability.check_availability(
    "2026-03-31", 
    "16:00", 
    "Haircut"
)
```

### Phase 2: Natural Language Understanding
- ✅ LangChain-based entity extraction
- ✅ Service, date, time parsing
- ✅ Multi-turn conversation support
- ✅ Ambiguity detection & clarification

**Example Usage:**
```python
from nlp_extractor import EntityExtractor

extractor = EntityExtractor()
booking = extractor.extract_entities(
    "I want a trim and shave tomorrow afternoon",
    ["Haircut", "Shave", "Haircut & Shave"]
)
# Returns: BookingRequest with parsed entities
```

### Phase 3: Voice Integration
- ✅ OpenAI Whisper for speech-to-text (multilingual)
- ✅ ElevenLabs or OpenAI TTS for audio output
- ✅ Microphone recording UI
- ✅ Language auto-detection

**Example Usage:**
```python
from voice_integration import VoiceAssistant

voice = VoiceAssistant()

# Listen to user
text = voice.listen(duration_seconds=10)

# Speak confirmation
voice.speak("Your appointment is confirmed!")
```

### Phase 4: Web Interface (Streamlit)
- ✅ Professional service gallery with cards
- ✅ Voice booking interface
- ✅ Interactive booking form
- ✅ Confirmation ticket
- ✅ Admin dashboard with analytics

**Features:**
- Browse services with pricing & descriptions
- Book via voice or text
- Real-time availability checking
- Admin view: Upcoming appointments, clients, services
- Download appointment reports

### Phase 5: Testing & Production Ready
- ✅ Comprehensive pytest suite
- ✅ Database integration tests
- ✅ NLP extraction validation
- ✅ Edge case handling (past dates, closed times, etc.)
- ✅ Deployment guides (Streamlit Cloud, AWS ECS)

## 🎤 Voice Commands Examples

The system understands natural language requests:

```
User input → Parsed Output
─────────────────────────────────────────────────────────────
"I want a haircut tomorrow afternoon" 
→ Service: Haircut, Date: Tomorrow, Time: Afternoon

"Can I get a facial on Friday at 3 PM?"
→ Service: Facial, Date: Friday, Time: 15:00

"Shave + trim next week"
→ Service: Haircut & Shave, Date: Next week, Time: TBD

"I need service" (ambiguous)
→ Clarification: "Which service interests you?"
```

## 🧪 Testing

### Run All Tests
```bash
pytest test_salon_agent.py -v
```

### Test Specific Feature
```bash
# Database tests only
pytest test_salon_agent.py::TestDatabase -v

# Availability tests
pytest test_salon_agent.py::TestAvailability -v

# NLP tests
pytest test_salon_agent.py::TestNLP -v
```

### Edge Cases Covered
- ✅ Booking on closed days (Sunday)
- ✅ Past date validation
- ✅ Outside working hours
- ✅ Overlapping appointments
- ✅ Ambiguous service names
- ✅ Multilingual input (Urdu, Spanish, etc. via Whisper)
- ✅ Multiple service requests ("Haircut & Shave")

## 📊 Database Schema

### Services Table
```sql
CREATE TABLE services (
    service_id INTEGER PRIMARY KEY,
    service_name TEXT UNIQUE,
    duration_minutes INTEGER,
    price REAL,
    description TEXT,
    created_at TIMESTAMP
)
```

### Clients Table
```sql
CREATE TABLE client_info (
    client_id INTEGER PRIMARY KEY,
    phone_number TEXT UNIQUE,
    name TEXT,
    email TEXT,
    preferred_service TEXT,
    last_visit TIMESTAMP,
    notes TEXT,
    created_at TIMESTAMP
)
```

### Appointments Table
```sql
CREATE TABLE appointments (
    appointment_id INTEGER PRIMARY KEY,
    client_id INTEGER FOREIGN KEY,
    service_id INTEGER FOREIGN KEY,
    appointment_date TEXT,
    appointment_time TEXT,
    status TEXT,
    confirmation_code TEXT UNIQUE,
    notes TEXT,
    created_at TIMESTAMP,
    reminder_sent BOOLEAN
)
```

## 🌐 Deployment

### Streamlit Cloud (Easiest)
1. Push code to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub repo
4. Deploy in minutes!

### AWS ECS / EC2
See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed instructions

```bash
# Docker build & push
docker build -t salon-agent .
docker tag salon-agent:latest ACCOUNT.dkr.ecr.us-east-1.amazonaws.com/salon-agent
docker push ACCOUNT.dkr.ecr.us-east-1.amazonaws.com/salon-agent
```

## 🔐 Security & Best Practices

- ✅ API keys stored in `.env` (never in code)
- ✅ Database file handling with proper error handling
- ✅ Input validation for all user inputs
- ✅ Admin password protection
- ✅ No sensitive data in logs
- ✅ HTTPS recommended for production
- ✅ Rate limiting setup available

### Environment Variables
```bash
# Never commit these to git!
OPENAI_API_KEY=sk-...
ELEVENLABS_API_KEY=...
DATABASE_PATH=./data/salon.db
```

## 🛠️ Configuration

Edit `config.py` to customize:

```python
# Service Menu
SERVICE_MENU = {
    "Haircut": {"duration_minutes": 30, "price": 50, ...},
    ...
}

# Working Hours
WORKING_HOURS = {
    "Monday": {"start": 9, "end": 18},
    ...
    "Sunday": {"closed": True},
}

# Time Slot Interval
TIME_SLOT_INTERVAL = 15  # minutes
```

## 📝 Usage Examples

### Example 1: Book an Appointment (API)
```python
from database import SalonDatabase
from nlp_extractor import EntityExtractor
from availability import AvailabilityManager

# Initialize
db = SalonDatabase()
availability = AvailabilityManager(db)

# Extract from voice input
extractor = EntityExtractor()
booking = extractor.extract_entities(
    "I want a haircut Friday at 2 PM",
    ["Haircut", "Shave"]
)

# Check availability
is_available, reason = availability.check_availability(
    booking.date, 
    booking.time or "14:00", 
    booking.services[0]
)

# Book if available
if is_available:
    client_id = db.add_client("+1-555-0001", "John Doe")
    service = db.get_service_by_name("Haircut")
    appointment_id = db.add_appointment(
        client_id, 
        service["service_id"],
        booking.date, 
        booking.time,
        confirmation_code="SALON-ABC123"
    )
```

### Example 2: Admin Checking Upcoming Appointments
```python
from database import SalonDatabase

db = SalonDatabase()
appointments = db.get_upcoming_appointments(limit=10)

for appt in appointments:
    print(f"{appt['name']} - {appt['service_name']} on {appt['appointment_date']} at {appt['appointment_time']}")
```

## 🐛 Troubleshooting

### Issue: "OPENAI_API_KEY not set"
**Solution:** 
```bash
# Create .env file
cp .env.example .env
# Add your API key
OPENAI_API_KEY=sk-...
```

### Issue: "ModuleNotFoundError: No module named 'streamlit'"
**Solution:**
```bash
pip install -r requirements.txt
```

### Issue: Database locked error
**Solution:** Ensure only one instance of the app is running

### Issue: Voice not working
**Solution:**
- Check microphone permissions
- Test with a file first: `stt.transcribe_audio("audio.wav")`
- Ensure audio device is connected

## 📚 Documentation Files

- [DEPLOYMENT.md](DEPLOYMENT.md) - Cloud deployment guide
- [.env.example](.env.example) - Environment variables template
- [config.py](config.py) - Configuration reference

## 🤝 Contributing

Suggestions for enhancements:

1. **SMS Reminders** - Send appointment reminders via Twilio
2. **Payment Integration** - Stripe/PayPal for prepayment
3. **Video Consultation** - Pre-appointment video calls
4. **Mobile App** - React Native companion app
5. **Analytics** - Booking trends & reports
6. **Multi-salon Support** - Manage multiple salon locations

## 👨‍💼 Admin Access

Navigate to `/admin` or use sidebar navigation

**Default Credentials:** 
- Code: `admin123` (⚠️ Change in production!)

**Admin Features:**
- View upcoming appointments
- Manage clients
- Add/edit services
- Download reports

## 📄 License

This project is open source. Customize for your needs!

## 🎯 Next Steps

1. ✅ Set up `.env` with API keys
2. ✅ Run `streamlit run app.py`
3. ✅ Test voice booking with your voice
4. ✅ Configure salon info in `config.py`
5. ✅ Deploy to Streamlit Cloud or AWS
6. ✅ Share the link with clients!

---

**Built with ❤️ for salon automation**

For questions or issues, check the deployment guide or tests for guidance!
