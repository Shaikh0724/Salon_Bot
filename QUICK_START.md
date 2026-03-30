# ⚡ Quick Start Guide - Salon Agent

## 5-Minute Setup

### Step 1: Install Dependencies *(2 minutes)*
```bash
cd Salon_Agent
pip install -r requirements.txt
```

### Step 2: Setup Environment *(1 minute)*
```bash
# Copy example config
cp .env.example .env

# Edit .env and add your API keys:
# OPENAI_API_KEY=sk-your-key-here
# ELEVENLABS_API_KEY=your-key-here (optional for voice output)
```

### Step 3: Launch *(30 seconds)*
```bash
streamlit run app.py
```

**Done!** Visit `http://localhost:8501` in your browser

---

## What You Get

### 🎯 For Clients
- **Voice Booking**: Say "I want a haircut tomorrow at 2 PM"
- **Text Booking**: Use the form to select services and slots
- **Instant Confirmation**: Get a ticket with confirmation code
- **Multiple Languages**: Speaks Urdu, English, Spanish, etc.

### 👨‍💼 For Salon Owners
- **Admin Dashboard**: View all appointments, clients, revenue
- **Service Management**: Add/edit services and pricing
- **Availability Control**: Configure working hours and time slots
- **Export Reports**: Download appointment data as CSV

---

## Key Features by Phase

| Phase | Feature | Status |
|-------|---------|--------|
| **1** | 📊 SQLite Database | ✅ Ready |
| **1** | 🕐 Availability Logic | ✅ Ready |
| **2** | 🤖 NLP Entity Extraction | ✅ Ready |
| **2** | 💬 LangChain Integration | ✅ Ready |
| **3** | 🎤 Whisper STT | ✅ Ready |
| **3** | 🔊 Text-to-Speech | ✅ Ready |
| **4** | 🎨 Web Interface | ✅ Ready |
| **4** | 📋 Service Gallery | ✅ Ready |
| **4** | 👤 Admin Dashboard | ✅ Ready |
| **5** | 🧪 Test Suite | ✅ Ready |
| **5** | 🚀 Deployment Guide | ✅ Ready |

---

## Try These Voice Commands

Once the app loads, go to **"🗣️ Voice Booking"** and try:

```
"I want a haircut tomorrow afternoon"
"Can I book a facial on Friday at 3 PM?"
"I need a shave and trim next Tuesday morning"
"Is haircut available Saturday?"
```

The system will extract:
- ✅ Services (Haircut, Facial, Shave, etc.)
- ✅ Date (Tomorrow, Friday, etc.)
- ✅ Time (Afternoon, 3 PM, Morning, etc.)
- ✅ Special requests

---

## Test Without API Keys

If you don't have API keys yet:

1. **Database & Availability**: Work without keys ✅
```bash
python database.py
python -m pytest test_salon_agent.py::TestDatabase
```

2. **Voice Features**: Mock the APIs
```python
# Edit nlp_extractor.py temporarily to use dummy responses
```

---

## Configuration

### Edit Service Menu
In `config.py`:
```python
SERVICE_MENU = {
    "Haircut": {"duration_minutes": 30, "price": 50, "description": "Professional haircut"},
    "Facial": {"duration_minutes": 60, "price": 80, "description": "Relaxing facial"},
    # Add your services here
}
```

### Edit Working Hours
In `config.py`:
```python
WORKING_HOURS = {
    "Monday": {"start": 9, "end": 18},
    "Friday": {"start": 9, "end": 19},  # Stay open late
    "Sunday": {"closed": True},  # Closed
}
```

### Edit Salon Info
In `config.py`:
```python
SALON_NAME = "My Salon"
SALON_LOCATION = "City, Country"
SALON_PHONE = "+1-234-567-8900"
SALON_EMAIL = "contact@salon.com"
```

---

## Admin Dashboard Access

1. Click "👨‍💼 Admin" in sidebar
2. Enter admin code: `admin123` (⚠️ Change this!)
3. View/manage appointments, clients, services

**Change Admin Password:**
Edit `frontend_components.py` line ~280:
```python
if admin_code == "your-new-password-here":
```

---

## Database Location

SQLite database auto-creates at: `./data/salon.db`

To delete and reset:
```bash
rm data/salon.db
# App will recreate it next run with default services
```

---

## Troubleshooting

### "ModuleNotFoundError"
```bash
pip install -r requirements.txt
```

### "OPENAI_API_KEY not found"
Ensure `.env` file exists with your key:
```
OPENAI_API_KEY=sk-...
```

### "Port 8501 already in use"
```bash
streamlit run app.py --server.port 8502
```

### Voice not working
- Desktop app: Ensure microphone permission granted
- Sound library issue: `pip install --upgrade pyaudio`

---

## Next Steps

1. ✅ Get API keys (free tier works):
   - [OpenAI](https://platform.openai.com/api-keys)
   - [ElevenLabs](https://elevenlabs.io) (optional)

2. ✅ Customize salon info in `config.py`

3. ✅ Test all features locally

4. ✅ Deploy to Streamlit Cloud (1-click):
   - Push to GitHub
   - Go to https://share.streamlit.io
   - Click "New app" → Deploy

5. ✅ Share link with clients!

---

## File Structure

```
Salon_Agent/
├── app.py ........................ Start here!
├── config.py ..................... Customize
├── database.py ................... DB logic
├── availability.py .............. Slot logic
├── nlp_extractor.py ............. Voice understanding
├── voice_integration.py ......... Audio I/O
├── frontend_components.py ....... UI components
├── test_salon_agent.py .......... Tests
├── requirements.txt ............. Dependencies
├── .env.example ................. API keys template
├── DEPLOYMENT.md ................ Deploy guide
├── README.md .................... Full docs
└── data/
    └── salon.db ................. Auto-created DB
```

---

## Performance Tips

- **Faster Startup**: First run downloads Whisper model (~140MB)
- **Caching**: Add `@st.cache` decorators for API calls
- **Database**: SQLite auto-indexes appointments by date
- **Voice**: Use "base" Whisper model vs "large" for speed

---

## Support

- **Issues?** Check `README.md` Troubleshooting section
- **Want to deploy?** See `DEPLOYMENT.md`
- **Run tests**: `pytest test_salon_agent.py -v`

---

**Ready? Run:** `streamlit run app.py` 🚀
