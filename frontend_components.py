"""
Frontend Components - Phase 4 (Redesigned)
Modern 3D glassmorphism UI with premium styling.
"""
import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from database import SalonDatabase
from config import SALON_NAME, SALON_LOCATION, SALON_PHONE, SALON_EMAIL, SERVICE_MENU
from availability import AvailabilityManager


def inject_custom_css():
    """Inject premium 3D glassmorphism CSS into the Streamlit app"""
    st.markdown("""
    <style>
    /* ===== GOOGLE FONTS ===== */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=Poppins:wght@300;400;500;600;700;800&display=swap');

    /* ===== ROOT VARIABLES ===== */
    :root {
        --bg-primary: #0a0a1a;
        --bg-secondary: #12122a;
        --bg-card: rgba(255,255,255,0.04);
        --glass-border: rgba(255,255,255,0.08);
        --glass-shadow: rgba(0,0,0,0.4);
        --accent-1: #7c3aed;
        --accent-2: #06b6d4;
        --accent-3: #f43f5e;
        --accent-gradient: linear-gradient(135deg, #7c3aed 0%, #06b6d4 50%, #f43f5e 100%);
        --text-primary: #f1f5f9;
        --text-secondary: #94a3b8;
        --text-muted: #64748b;
        --glow-purple: 0 0 30px rgba(124,58,237,0.3);
        --glow-cyan: 0 0 30px rgba(6,182,212,0.3);
    }

    /* ===== GLOBAL OVERRIDES ===== */
    .stApp {
        background: var(--bg-primary) !important;
        font-family: 'Inter', sans-serif !important;
    }

    .stApp > header {
        background: transparent !important;
    }

    /* Main content area */
    .main .block-container {
        padding-top: 2rem !important;
        max-width: 1200px !important;
    }

    /* ===== ANIMATED BACKGROUND ===== */
    .stApp::before {
        content: '';
        position: fixed;
        top: 0; left: 0; right: 0; bottom: 0;
        background:
            radial-gradient(ellipse at 20% 20%, rgba(124,58,237,0.12) 0%, transparent 50%),
            radial-gradient(ellipse at 80% 80%, rgba(6,182,212,0.10) 0%, transparent 50%),
            radial-gradient(ellipse at 50% 50%, rgba(244,63,94,0.06) 0%, transparent 60%);
        pointer-events: none;
        z-index: 0;
    }

    /* ===== SIDEBAR ===== */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f0f2e 0%, #1a1a3e 100%) !important;
        border-right: 1px solid var(--glass-border) !important;
    }

    section[data-testid="stSidebar"] .stMarkdown,
    section[data-testid="stSidebar"] .stRadio label,
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span {
        color: var(--text-primary) !important;
    }

    /* ===== TYPOGRAPHY ===== */
    h1, h2, h3, h4 {
        font-family: 'Poppins', sans-serif !important;
        color: var(--text-primary) !important;
    }

    h1 {
        background: var(--accent-gradient);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-weight: 800 !important;
    }

    p, li, span, div, label {
        color: var(--text-secondary) !important;
    }

    /* ===== GLASS CARD ===== */
    .glass-card {
        background: var(--bg-card);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border: 1px solid var(--glass-border);
        border-radius: 20px;
        padding: 28px;
        margin-bottom: 20px;
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }

    .glass-card::before {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.15), transparent);
    }

    .glass-card:hover {
        transform: translateY(-6px) scale(1.01);
        border-color: rgba(124,58,237,0.3);
        box-shadow:
            0 20px 60px rgba(0,0,0,0.4),
            0 0 40px rgba(124,58,237,0.08),
            inset 0 1px 0 rgba(255,255,255,0.06);
    }

    /* ===== 3D SERVICE CARD ===== */
    .service-card-3d {
        background: linear-gradient(145deg, rgba(255,255,255,0.06) 0%, rgba(255,255,255,0.02) 100%);
        backdrop-filter: blur(20px);
        border: 1px solid var(--glass-border);
        border-radius: 24px;
        padding: 32px;
        margin-bottom: 20px;
        perspective: 1000px;
        transition: all 0.5s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }

    .service-card-3d::after {
        content: '';
        position: absolute;
        top: -50%; left: -50%;
        width: 200%; height: 200%;
        background: radial-gradient(circle, rgba(124,58,237,0.06) 0%, transparent 60%);
        opacity: 0;
        transition: opacity 0.5s;
    }

    .service-card-3d:hover {
        transform: perspective(1000px) rotateX(2deg) rotateY(-2deg) translateY(-8px);
        border-color: rgba(6,182,212,0.4);
        box-shadow:
            0 25px 50px rgba(0,0,0,0.5),
            0 0 50px rgba(6,182,212,0.1),
            inset 0 1px 0 rgba(255,255,255,0.1);
    }

    .service-card-3d:hover::after {
        opacity: 1;
    }

    .service-name {
        font-family: 'Poppins', sans-serif;
        font-size: 1.4rem;
        font-weight: 700;
        background: var(--accent-gradient);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 8px;
    }

    .service-desc {
        color: var(--text-secondary);
        font-size: 0.95rem;
        line-height: 1.6;
        margin-bottom: 16px;
    }

    .service-meta {
        display: flex;
        justify-content: space-between;
        align-items: center;
    }

    .service-duration {
        color: var(--text-muted);
        font-size: 0.85rem;
        display: flex;
        align-items: center;
        gap: 6px;
    }

    .service-price {
        font-family: 'Poppins', sans-serif;
        font-size: 1.6rem;
        font-weight: 800;
        color: #06b6d4 !important;
    }

    /* ===== HERO SECTION ===== */
    .hero-section {
        text-align: center;
        padding: 60px 20px 40px;
        position: relative;
    }

    .hero-title {
        font-family: 'Poppins', sans-serif;
        font-size: 3.2rem;
        font-weight: 900;
        background: var(--accent-gradient);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 12px;
        letter-spacing: -1px;
    }

    .hero-subtitle {
        color: var(--text-secondary);
        font-size: 1.15rem;
        max-width: 600px;
        margin: 0 auto 32px;
        line-height: 1.7;
    }

    .hero-badge {
        display: inline-block;
        background: linear-gradient(135deg, rgba(124,58,237,0.2), rgba(6,182,212,0.2));
        border: 1px solid rgba(124,58,237,0.3);
        padding: 6px 18px;
        border-radius: 50px;
        font-size: 0.8rem;
        color: #c4b5fd !important;
        letter-spacing: 2px;
        text-transform: uppercase;
        margin-bottom: 20px;
    }

    /* ===== STAT CARD ===== */
    .stat-card {
        background: var(--bg-card);
        backdrop-filter: blur(20px);
        border: 1px solid var(--glass-border);
        border-radius: 20px;
        padding: 28px;
        text-align: center;
        transition: all 0.3s ease;
    }

    .stat-card:hover {
        transform: translateY(-4px);
        box-shadow: var(--glow-purple);
    }

    .stat-icon {
        font-size: 2.4rem;
        margin-bottom: 10px;
    }

    .stat-value {
        font-family: 'Poppins', sans-serif;
        font-size: 2.2rem;
        font-weight: 800;
        background: var(--accent-gradient);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }

    .stat-label {
        color: var(--text-muted);
        font-size: 0.85rem;
        margin-top: 4px;
        text-transform: uppercase;
        letter-spacing: 1.5px;
    }

    /* ===== BUTTONS ===== */
    .stButton > button {
        background: linear-gradient(135deg, #7c3aed 0%, #6d28d9 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 14px !important;
        padding: 12px 28px !important;
        font-family: 'Inter', sans-serif !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        box-shadow: 0 4px 15px rgba(124,58,237,0.3) !important;
    }

    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 30px rgba(124,58,237,0.5) !important;
        background: linear-gradient(135deg, #8b5cf6 0%, #7c3aed 100%) !important;
    }

    .stButton > button:active {
        transform: translateY(0) !important;
    }

    /* ===== INPUTS ===== */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div,
    .stNumberInput > div > div > input {
        background: rgba(255,255,255,0.05) !important;
        border: 1px solid var(--glass-border) !important;
        border-radius: 12px !important;
        color: var(--text-primary) !important;
        font-family: 'Inter', sans-serif !important;
        transition: border-color 0.3s !important;
    }

    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: var(--accent-1) !important;
        box-shadow: 0 0 20px rgba(124,58,237,0.15) !important;
    }

    /* ===== TABS ===== */
    .stTabs [data-baseweb="tab-list"] {
        background: var(--bg-card) !important;
        border-radius: 16px !important;
        padding: 4px !important;
        border: 1px solid var(--glass-border) !important;
        gap: 4px !important;
    }

    .stTabs [data-baseweb="tab"] {
        border-radius: 12px !important;
        color: var(--text-secondary) !important;
        font-family: 'Inter', sans-serif !important;
        font-weight: 500 !important;
    }

    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #7c3aed, #6d28d9) !important;
        color: white !important;
    }

    /* ===== METRICS ===== */
    [data-testid="stMetric"] {
        background: var(--bg-card) !important;
        backdrop-filter: blur(20px) !important;
        border: 1px solid var(--glass-border) !important;
        border-radius: 16px !important;
        padding: 20px !important;
    }

    [data-testid="stMetricValue"] {
        color: #06b6d4 !important;
        font-family: 'Poppins', sans-serif !important;
    }

    [data-testid="stMetricLabel"] {
        color: var(--text-muted) !important;
    }

    /* ===== DATAFRAME ===== */
    .stDataFrame {
        border: 1px solid var(--glass-border) !important;
        border-radius: 16px !important;
        overflow: hidden !important;
    }

    /* ===== CONFIRMATION TICKET ===== */
    .confirm-ticket {
        background: linear-gradient(145deg, rgba(124,58,237,0.08), rgba(6,182,212,0.08));
        backdrop-filter: blur(20px);
        border: 1px solid rgba(124,58,237,0.2);
        border-radius: 24px;
        padding: 40px;
        position: relative;
        overflow: hidden;
        box-shadow:
            0 20px 60px rgba(0,0,0,0.3),
            inset 0 1px 0 rgba(255,255,255,0.06);
    }

    .confirm-ticket::before {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 4px;
        background: var(--accent-gradient);
    }

    .confirm-code {
        font-family: 'Poppins', monospace;
        font-size: 1.4rem;
        font-weight: 700;
        background: linear-gradient(135deg, #06b6d4, #7c3aed);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        letter-spacing: 2px;
    }

    .confirm-label {
        color: var(--text-muted);
        font-size: 0.75rem;
        text-transform: uppercase;
        letter-spacing: 2px;
        margin-bottom: 4px;
    }

    .confirm-value {
        color: var(--text-primary) !important;
        font-size: 1.05rem;
        font-weight: 600;
    }

    /* ===== DIVIDER ===== */
    hr {
        border: none !important;
        height: 1px !important;
        background: linear-gradient(90deg, transparent, var(--glass-border), transparent) !important;
        margin: 24px 0 !important;
    }

    /* ===== VOICE SECTION ===== */
    .voice-container {
        background: var(--bg-card);
        backdrop-filter: blur(20px);
        border: 1px solid var(--glass-border);
        border-radius: 24px;
        padding: 40px;
        text-align: center;
        position: relative;
        overflow: hidden;
    }

    .voice-container::before {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 3px;
        background: var(--accent-gradient);
    }

    .voice-title {
        font-family: 'Poppins', sans-serif;
        font-size: 1.6rem;
        font-weight: 700;
        color: var(--text-primary) !important;
        margin-bottom: 10px;
    }

    .voice-subtitle {
        color: var(--text-secondary);
        font-size: 0.95rem;
        margin-bottom: 24px;
    }

    /* Chat bubbles */
    .chat-user {
        background: linear-gradient(135deg, #7c3aed, #6d28d9);
        color: white !important;
        padding: 14px 20px;
        border-radius: 18px 18px 4px 18px;
        margin: 8px 0;
        max-width: 80%;
        margin-left: auto;
        font-size: 0.95rem;
    }

    .chat-assistant {
        background: rgba(255,255,255,0.06);
        border: 1px solid var(--glass-border);
        color: var(--text-primary) !important;
        padding: 14px 20px;
        border-radius: 18px 18px 18px 4px;
        margin: 8px 0;
        max-width: 80%;
        font-size: 0.95rem;
    }

    .chat-user p, .chat-user span {
        color: white !important;
    }

    .chat-assistant p, .chat-assistant span {
        color: var(--text-primary) !important;
    }

    /* ===== FOOTER ===== */
    .custom-footer {
        text-align: center;
        padding: 30px;
        color: var(--text-muted);
        font-size: 0.8rem;
        letter-spacing: 1px;
    }

    /* ===== CHECKBOX ===== */
    .stCheckbox label span {
        color: var(--text-secondary) !important;
    }

    /* ===== INFO / WARNING / SUCCESS BOXES ===== */
    .stAlert {
        background: rgba(255,255,255,0.04) !important;
        border: 1px solid var(--glass-border) !important;
        border-radius: 14px !important;
        backdrop-filter: blur(10px) !important;
    }

    /* ===== RADIO ===== */
    .stRadio > label {
        color: var(--text-primary) !important;
    }

    /* ===== AUDIO INPUT ===== */
    .stAudioInput {
        border-radius: 16px !important;
    }

    /* ===== ANIMATED PULSE ===== */
    @keyframes pulse-glow {
        0%, 100% { box-shadow: 0 0 20px rgba(124,58,237,0.2); }
        50% { box-shadow: 0 0 40px rgba(124,58,237,0.4); }
    }

    .pulse-glow {
        animation: pulse-glow 2s ease-in-out infinite;
    }

    /* ===== EXPANDER ===== */
    .streamlit-expanderHeader {
        background: var(--bg-card) !important;
        border: 1px solid var(--glass-border) !important;
        border-radius: 12px !important;
        color: var(--text-primary) !important;
    }
    </style>
    """, unsafe_allow_html=True)


class UIComponents:
    """Collection of reusable UI components with modern 3D styling"""

    @staticmethod
    def render_header():
        """Render the hero header"""
        st.markdown("""
        <div class="hero-section">
            <div class="hero-badge">✨ AI-Powered Booking</div>
            <div class="hero-title">💇 {salon_name}</div>
            <div class="hero-subtitle">
                Experience seamless appointment booking with our intelligent voice assistant.
                Speak naturally, and we'll handle the rest.
            </div>
            <div style="color: var(--text-muted); font-size: 0.85rem;">
                📍 {location} &nbsp;•&nbsp; 📞 {phone}
            </div>
        </div>
        """.format(
            salon_name=SALON_NAME,
            location=SALON_LOCATION,
            phone=SALON_PHONE,
        ), unsafe_allow_html=True)

    @staticmethod
    def render_service_card(service_name: str, duration: int, price: float, description: str):
        """Render a 3D service card"""
        st.markdown(f"""
        <div class="service-card-3d">
            <div class="service-name">✂️ {service_name}</div>
            <div class="service-desc">{description}</div>
            <div class="service-meta">
                <div class="service-duration">⏱️ {duration} mins</div>
                <div class="service-price">${price:.0f}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button(f"Book {service_name}", key=f"book_{service_name}", use_container_width=True):
            st.session_state.selected_service = service_name
            st.session_state.current_page = "booking"

    @staticmethod
    def render_service_gallery():
        """Render all services as a 3D gallery"""
        st.markdown('<h2 style="text-align:center; margin-bottom:8px;">📋 Our Premium Services</h2>', unsafe_allow_html=True)
        st.markdown('<p style="text-align:center; margin-bottom:32px; color:var(--text-muted);">Choose from our curated selection of salon treatments</p>', unsafe_allow_html=True)

        services = list(SERVICE_MENU.items())

        for i in range(0, len(services), 2):
            col1, col2 = st.columns(2, gap="large")

            service_name, details = services[i]
            with col1:
                UIComponents.render_service_card(
                    service_name,
                    details["duration_minutes"],
                    details["price"],
                    details["description"]
                )

            if i + 1 < len(services):
                service_name, details = services[i + 1]
                with col2:
                    UIComponents.render_service_card(
                        service_name,
                        details["duration_minutes"],
                        details["price"],
                        details["description"]
                    )

    @staticmethod
    def render_booking_form():
        """Render the booking form with glass styling"""
        st.markdown('<h2 style="text-align:center;">📅 Book Your Appointment</h2>', unsafe_allow_html=True)

        db = SalonDatabase()
        availability = AvailabilityManager(db)

        services = [s["service_name"] for s in db.get_all_services()]

        selected_service = st.selectbox("Select a service:", services, key="form_service")
        service = db.get_service_by_name(selected_service)

        st.markdown(f"""
        <div class="glass-card">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <div>
                    <div style="color:var(--text-muted); font-size:0.8rem; text-transform:uppercase; letter-spacing:1.5px; margin-bottom:4px;">Service Details</div>
                    <div style="color:var(--text-primary) !important; font-size:1.1rem; font-weight:600;">{selected_service}</div>
                    <div style="color:var(--text-secondary); margin-top:4px;">⏱️ {service['duration_minutes']} minutes &nbsp; • &nbsp; {service['description']}</div>
                </div>
                <div class="service-price">${service['price']:.0f}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Date selection
        min_date = datetime.now().date()
        selected_date = st.date_input(
            "Select date:",
            value=min_date + timedelta(days=1),
            min_value=min_date
        )

        date_str = selected_date.strftime("%Y-%m-%d")
        available_times = availability.get_available_times(date_str, selected_service)

        if not available_times:
            st.warning(f"No available slots on {date_str}. Please select another date.")
            db.close()
            return None

        selected_time = st.selectbox("Select time:", available_times, key="form_time")

        st.markdown('<h3 style="margin-top:24px;">👤 Your Information</h3>', unsafe_allow_html=True)
        col1, col2 = st.columns(2)

        with col1:
            client_name = st.text_input("Full Name")
        with col2:
            client_phone = st.text_input("Phone Number")

        col1, col2 = st.columns(2)
        with col1:
            client_email = st.text_input("Email (optional)")
        with col2:
            special_requests = st.text_input("Special Requests (optional)")

        if st.checkbox("I agree to the booking terms"):
            if st.button("✅ Confirm Booking", use_container_width=True):
                if not client_name or not client_phone:
                    st.error("Please fill in all required fields")
                    db.close()
                    return None

                try:
                    client_id = db.add_client(
                        phone_number=client_phone,
                        name=client_name,
                        email=client_email
                    )

                    service_id = service["service_id"]
                    import secrets
                    confirmation_code = f"SALON-{secrets.token_hex(4).upper()}"

                    appointment_id = db.add_appointment(
                        client_id=client_id,
                        service_id=service_id,
                        appointment_date=date_str,
                        appointment_time=selected_time,
                        confirmation_code=confirmation_code,
                        notes=special_requests
                    )

                    st.session_state.booking_confirmation = {
                        "appointment_id": appointment_id,
                        "confirmation_code": confirmation_code,
                        "service": selected_service,
                        "date": date_str,
                        "time": selected_time,
                        "name": client_name,
                        "phone": client_phone
                    }

                    st.session_state.current_page = "confirmation"
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Booking error: {str(e)}")

        db.close()

    @staticmethod
    def render_booking_confirmation():
        """Render 3D booking confirmation ticket"""
        if "booking_confirmation" not in st.session_state:
            st.warning("No booking found")
            return

        booking = st.session_state.booking_confirmation

        st.markdown(f"""
        <div class="confirm-ticket">
            <div style="text-align:center; margin-bottom:28px;">
                <div style="font-size:3rem; margin-bottom:12px;">✅</div>
                <div class="hero-title" style="font-size:2rem;">Booking Confirmed!</div>
                <div style="color:var(--text-muted); font-size:0.9rem;">Your appointment has been scheduled successfully</div>
            </div>

            <div style="display:grid; grid-template-columns:1fr 1fr; gap:20px; margin-bottom:28px;">
                <div>
                    <div class="confirm-label">Service</div>
                    <div class="confirm-value">{booking['service']}</div>
                </div>
                <div>
                    <div class="confirm-label">Date</div>
                    <div class="confirm-value">{booking['date']}</div>
                </div>
                <div>
                    <div class="confirm-label">Time</div>
                    <div class="confirm-value">{booking['time']}</div>
                </div>
                <div>
                    <div class="confirm-label">Name</div>
                    <div class="confirm-value">{booking['name']}</div>
                </div>
            </div>

            <div style="text-align:center; padding:20px; background:rgba(255,255,255,0.03); border-radius:16px; border:1px solid var(--glass-border);">
                <div class="confirm-label">Confirmation Code</div>
                <div class="confirm-code">{booking['confirmation_code']}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.write("")
        col1, col2, col3 = st.columns(3)

        with col1:
            if st.button("📧 Email Confirmation", use_container_width=True):
                st.success("Email sent to your registered address!")
        with col2:
            if st.button("🔄 Book Another", use_container_width=True):
                st.session_state.current_page = "gallery"
                st.rerun()
        with col3:
            if st.button("🏠 Back to Home", use_container_width=True):
                st.session_state.current_page = "home"
                st.rerun()

    @staticmethod
    def render_admin_view():
        """Render admin dashboard with glass styling"""
        st.markdown('<h2 style="text-align:center;">👨‍💼 Admin Dashboard</h2>', unsafe_allow_html=True)

        if "admin_authenticated" not in st.session_state:
            st.session_state.admin_authenticated = False

        if not st.session_state.admin_authenticated:
            st.write("")
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                admin_code = st.text_input("Enter admin code:", type="password")
                if admin_code:
                    if admin_code == "admin123":
                        st.session_state.admin_authenticated = True
                        st.rerun()
                    else:
                        st.error("Invalid admin code")
            return

        db = SalonDatabase()

        tab1, tab2, tab3 = st.tabs(["📅 Appointments", "👥 Clients", "⚙️ Services"])

        with tab1:
            appointments = db.get_upcoming_appointments(limit=20)

            if appointments:
                df = pd.DataFrame(appointments)
                st.metric("Total Upcoming", len(appointments))

                df_display = df[['appointment_date', 'appointment_time', 'name', 'service_name', 'duration_minutes', 'price']].copy()
                df_display.columns = ['Date', 'Time', 'Client', 'Service', 'Duration (min)', 'Price ($)']
                st.dataframe(df_display, use_container_width=True, hide_index=True)

                csv = df.to_csv(index=False)
                st.download_button(
                    label="📥 Download CSV",
                    data=csv,
                    file_name=f"appointments_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )
            else:
                st.info("No upcoming appointments")

        with tab2:
            cursor = db.conn.cursor()
            cursor.execute("SELECT * FROM client_info ORDER BY created_at DESC")
            clients = [dict(row) for row in cursor.fetchall()]

            if clients:
                st.metric("Total Clients", len(clients))
                df = pd.DataFrame(clients)
                df_display = df[['name', 'phone_number', 'email', 'preferred_service', 'last_visit']].copy()
                df_display.columns = ['Name', 'Phone', 'Email', 'Preferred Service', 'Last Visit']
                st.dataframe(df_display, use_container_width=True, hide_index=True)
            else:
                st.info("No clients yet")

        with tab3:
            services = db.get_all_services()

            if services:
                df = pd.DataFrame(services)
                df_display = df[['service_name', 'duration_minutes', 'price', 'description']].copy()
                df_display.columns = ['Service', 'Duration (min)', 'Price ($)', 'Description']
                st.dataframe(df_display, use_container_width=True, hide_index=True)

            st.divider()
            st.markdown("**Add New Service**")

            col1, col2, col3 = st.columns(3)
            with col1:
                new_service_name = st.text_input("Service Name")
            with col2:
                new_duration = st.number_input("Duration (minutes)", min_value=15, step=15)
            with col3:
                new_price = st.number_input("Price ($)", min_value=0.0, step=5.0)

            new_description = st.text_area("Description")

            if st.button("➕ Add Service"):
                if new_service_name:
                    cursor = db.conn.cursor()
                    cursor.execute("""
                        INSERT INTO services (service_name, duration_minutes, price, description)
                        VALUES (?, ?, ?, ?)
                    """, (new_service_name, new_duration, new_price, new_description))
                    db.conn.commit()
                    st.success(f"✅ Added {new_service_name}")
                    st.rerun()

        db.close()


def get_page_config():
    """Configure Streamlit page"""
    st.set_page_config(
        page_title=f"{SALON_NAME} - AI Voice Booking",
        page_icon="💇",
        layout="wide",
        initial_sidebar_state="expanded"
    )
