"""
Main Streamlit Application
Complete salon booking with conversational voice AI agent + modern 3D UI
"""
import streamlit as st
from frontend_components import UIComponents, get_page_config, inject_custom_css
from booking_agent import BookingAgent
from voice_integration import VoiceAssistant
from database import SalonDatabase
from availability import AvailabilityManager
from config import SERVICE_MENU, SALON_NAME
from datetime import datetime
import secrets

# ===== PAGE CONFIG =====
get_page_config()
inject_custom_css()

# ===== SESSION STATE =====
if "current_page" not in st.session_state:
    st.session_state.current_page = "home"
if "booking_data" not in st.session_state:
    st.session_state.booking_data = {}

# Voice agent state
if "agent" not in st.session_state:
    st.session_state.agent = None
if "voice_assistant" not in st.session_state:
    st.session_state.voice_assistant = VoiceAssistant()
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "agent_started" not in st.session_state:
    st.session_state.agent_started = False
if "pending_input" not in st.session_state:
    st.session_state.pending_input = None

# ===== SIDEBAR =====
with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding:20px 0;">
        <div style="font-size:2.4rem; margin-bottom:8px;">💇</div>
        <div style="font-family:'Poppins',sans-serif; font-size:1.2rem; font-weight:700;
                    background:linear-gradient(135deg,#7c3aed,#06b6d4);
                    -webkit-background-clip:text; -webkit-text-fill-color:transparent;">
            {salon_name}
        </div>
    </div>
    """.format(salon_name=SALON_NAME), unsafe_allow_html=True)

    page = st.radio(
        "Navigation",
        ["🏡 Home", "🎤 Voice Agent", "📋 Services", "👨‍💼 Admin"],
        label_visibility="collapsed"
    )

    if page == "🏡 Home":
        st.session_state.current_page = "home"
    elif page == "🎤 Voice Agent":
        st.session_state.current_page = "voice"
    elif page == "📋 Services":
        st.session_state.current_page = "gallery"
    elif page == "👨‍💼 Admin":
        st.session_state.current_page = "admin"

    st.divider()
    st.markdown("""
    <div style="padding:8px 0; font-size:0.82rem; line-height:1.8;">
        📞 +1-234-567-8900<br>
        📧 contact@salon.com<br>
        🕒 Mon-Fri 9-6, Sat 10-4
    </div>
    """, unsafe_allow_html=True)


# ===================================================================
# PAGE: HOME
# ===================================================================
if st.session_state.current_page == "home":
    UIComponents.render_header()

    col1, col2, col3 = st.columns(3, gap="large")

    with col1:
        st.markdown("""
        <div class="glass-card" style="text-align:center; min-height:160px; display:flex; flex-direction:column; justify-content:center;">
            <div style="font-size:2.4rem; margin-bottom:12px;">🎤</div>
            <div style="font-family:'Poppins',sans-serif; font-weight:600; color:var(--text-primary) !important; font-size:1.05rem;">Voice Agent</div>
            <div style="color:var(--text-muted); font-size:0.82rem; margin-top:4px;">Talk to our AI receptionist</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Start Voice Agent", key="home_voice", use_container_width=True):
            st.session_state.current_page = "voice"
            st.rerun()

    with col2:
        st.markdown("""
        <div class="glass-card" style="text-align:center; min-height:160px; display:flex; flex-direction:column; justify-content:center;">
            <div style="font-size:2.4rem; margin-bottom:12px;">📋</div>
            <div style="font-family:'Poppins',sans-serif; font-weight:600; color:var(--text-primary) !important; font-size:1.05rem;">Browse Services</div>
            <div style="color:var(--text-muted); font-size:0.82rem; margin-top:4px;">View our service menu</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("View Services", key="home_gallery", use_container_width=True):
            st.session_state.current_page = "gallery"
            st.rerun()

    with col3:
        st.markdown("""
        <div class="glass-card" style="text-align:center; min-height:160px; display:flex; flex-direction:column; justify-content:center;">
            <div style="font-size:2.4rem; margin-bottom:12px;">📞</div>
            <div style="font-family:'Poppins',sans-serif; font-weight:600; color:var(--text-primary) !important; font-size:1.05rem;">Contact Us</div>
            <div style="color:var(--text-muted); font-size:0.82rem; margin-top:4px;">Get in touch directly</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Contact Info", key="home_contact", use_container_width=True):
            st.info("📞 +1-234-567-8900  •  📧 contact@salon.com  •  🕒 Mon-Fri 9-6, Sat 10-4")

    st.write("")
    st.divider()

    db = SalonDatabase()
    appointments = db.get_upcoming_appointments(limit=100)
    services_list = db.get_all_services()

    col1, col2, col3 = st.columns(3, gap="large")
    with col1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-icon">✂️</div>
            <div class="stat-value">{len(services_list)}</div>
            <div class="stat-label">Services</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-icon">📅</div>
            <div class="stat-value">{len(appointments)}</div>
            <div class="stat-label">Upcoming</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-icon">🟢</div>
            <div class="stat-value">Open</div>
            <div class="stat-label">Salon Status</div>
        </div>
        """, unsafe_allow_html=True)
    db.close()


# ===================================================================
# PAGE: VOICE AGENT — Real conversational booking agent
# ===================================================================
elif st.session_state.current_page == "voice":
    UIComponents.render_header()

    st.markdown("""
    <div class="voice-container">
        <div class="voice-title">🎤 AI Booking Agent</div>
        <div class="voice-subtitle">
            I'm your salon receptionist! Talk to me or type — I'll guide you through<br>
            booking your appointment step by step.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.write("")

    # Initialize agent and get greeting on first visit
    if not st.session_state.agent_started:
        with st.spinner("🤖 Agent is starting up..."):
            agent = BookingAgent()
            greeting = agent.get_greeting()

            # Generate TTS for greeting
            va = st.session_state.voice_assistant
            greeting_audio = va.speak(greeting)

            st.session_state.agent = agent
            st.session_state.chat_history = [
                {"role": "assistant", "content": greeting, "audio": greeting_audio}
            ]
            st.session_state.agent_started = True
            st.rerun()

    # Display chat history
    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            st.markdown(f'<div class="chat-user">🗣️ {msg["content"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="chat-assistant">🤖 {msg["content"]}</div>', unsafe_allow_html=True)
            if msg.get("audio"):
                st.audio(msg["audio"], format="audio/mp3")

    # Show booking progress
    if st.session_state.agent:
        state = st.session_state.agent.get_state_summary()

        # Progress indicators
        steps_done = []
        if state["service"]:
            steps_done.append(f"✅ **Service:** {state['service']}")
        if state["date"]:
            steps_done.append(f"✅ **Date:** {state['date']}")
        if state["time"]:
            steps_done.append(f"✅ **Time:** {state['time']}")

        if steps_done:
            st.markdown("""
            <div class="glass-card" style="padding:16px 24px;">
                <div style="color:var(--text-muted); font-size:0.75rem; text-transform:uppercase; letter-spacing:1.5px; margin-bottom:8px;">📋 Booking Progress</div>
            </div>
            """, unsafe_allow_html=True)
            for s in steps_done:
                st.markdown(s)

        # If booking is complete, show confirmation
        if state["step"] == "booked" and state["booking_result"]:
            result = state["booking_result"]
            if result["success"]:
                st.markdown(f"""
                <div class="confirm-ticket" style="margin-top:20px;">
                    <div style="text-align:center;">
                        <div style="font-size:2.5rem; margin-bottom:10px;">✅</div>
                        <div style="font-family:'Poppins',sans-serif; font-size:1.4rem; font-weight:700; color:var(--text-primary) !important;">
                            Appointment Booked!
                        </div>
                        <div style="margin:16px 0;">
                            <div class="confirm-label">Confirmation Code</div>
                            <div class="confirm-code">{result['confirmation_code']}</div>
                        </div>
                        <div style="display:grid; grid-template-columns:1fr 1fr 1fr; gap:16px; text-align:center; margin-top:16px;">
                            <div>
                                <div class="confirm-label">Service</div>
                                <div class="confirm-value">{result['service']}</div>
                            </div>
                            <div>
                                <div class="confirm-label">Date</div>
                                <div class="confirm-value">{result['date']}</div>
                            </div>
                            <div>
                                <div class="confirm-label">Time</div>
                                <div class="confirm-value">{result['time']}</div>
                            </div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            st.write("")
            if st.button("🔄 Book Another Appointment", use_container_width=True):
                st.session_state.agent_started = False
                st.session_state.chat_history = []
                st.session_state.agent = None
                st.rerun()
        else:
            # Input area — voice or text
            st.write("")
            st.markdown("---")

            input_col1, input_col2 = st.columns([1, 1])

            with input_col1:
                st.markdown("""
                <div style="color:var(--text-secondary); font-size:0.85rem; margin-bottom:6px;">
                    🎙️ <strong>Record your voice</strong>
                </div>
                """, unsafe_allow_html=True)
                audio_data = st.audio_input("Record", label_visibility="collapsed")

            with input_col2:
                st.markdown("""
                <div style="color:var(--text-secondary); font-size:0.85rem; margin-bottom:6px;">
                    ⌨️ <strong>Or type your response</strong>
                </div>
                """, unsafe_allow_html=True)
                text_input = st.text_input("Type", placeholder="Type your response here...", label_visibility="collapsed")

            # Process voice input
            if audio_data:
                audio_bytes = audio_data.read()
                if audio_bytes:
                    with st.spinner("🔄 Listening..."):
                        va = st.session_state.voice_assistant
                        transcribed = va.transcribe(audio_bytes)

                        if transcribed and transcribed.strip():
                            st.session_state.pending_input = transcribed.strip()
                            st.rerun()
                        else:
                            st.error("Couldn't understand that. Please try again.")

            # Process text input
            if text_input and text_input.strip():
                st.session_state.pending_input = text_input.strip()
                st.rerun()

            # Process pending input (from previous rerun)
            if st.session_state.pending_input:
                user_text = st.session_state.pending_input
                st.session_state.pending_input = None

                # Add user message
                st.session_state.chat_history.append({"role": "user", "content": user_text})

                # Get agent response
                with st.spinner("🤖 Thinking..."):
                    agent = st.session_state.agent
                    response = agent.process_message(user_text)

                    # Generate TTS
                    va = st.session_state.voice_assistant
                    response_audio = va.speak(response)

                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": response,
                        "audio": response_audio
                    })

                st.rerun()


# ===================================================================
# PAGE: SERVICE GALLERY
# ===================================================================
elif st.session_state.current_page == "gallery":
    UIComponents.render_header()
    UIComponents.render_service_gallery()

    if "selected_service" in st.session_state:
        st.divider()
        st.session_state.current_page = "booking"
        st.rerun()


# ===================================================================
# PAGE: BOOKING FORM (manual)
# ===================================================================
elif st.session_state.current_page == "booking":
    UIComponents.render_header()
    UIComponents.render_booking_form()


# ===================================================================
# PAGE: CONFIRMATION
# ===================================================================
elif st.session_state.current_page == "confirmation":
    UIComponents.render_header()
    UIComponents.render_booking_confirmation()


# ===================================================================
# PAGE: ADMIN
# ===================================================================
elif st.session_state.current_page == "admin":
    UIComponents.render_admin_view()


# ===== FOOTER =====
st.markdown(f"""
<div class="custom-footer">
    💇 {SALON_NAME} &nbsp;•&nbsp; Powered by OpenAI & Streamlit &nbsp;•&nbsp; {datetime.now().strftime('%Y')}
</div>
""", unsafe_allow_html=True)
