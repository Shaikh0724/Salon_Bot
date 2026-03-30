"""
Salon Booking Agent - Conversational AI Agent
A real voice agent that talks step-by-step like a receptionist:
1. Greets the customer
2. Asks which service they want
3. Asks preferred date
4. Asks preferred time
5. Confirms details
6. Books the appointment
Uses OpenAI chat completions to drive natural conversation.
"""
from openai import OpenAI
from database import SalonDatabase
from availability import AvailabilityManager
from config import OPENAI_API_KEY, SERVICE_MENU, WORKING_HOURS
from datetime import datetime, timedelta
import json
import secrets


class BookingAgent:
    """
    A conversational booking agent that guides the user step-by-step.
    Maintains state across turns and uses OpenAI to generate natural responses.
    """

    STEPS = ["greeting", "ask_service", "ask_date", "ask_time", "confirm", "booked"]

    def __init__(self):
        self.client = OpenAI(api_key=OPENAI_API_KEY)
        self.db = SalonDatabase()
        self.availability = AvailabilityManager(self.db)

        # Booking state
        self.service = None
        self.date = None
        self.time = None
        self.client_name = None
        self.step = "greeting"
        self.messages = []  # OpenAI conversation messages
        self.booking_result = None

        # Get available services
        self.available_services = [s["service_name"] for s in self.db.get_all_services()]
        self.service_details = {s["service_name"]: s for s in self.db.get_all_services()}

        # Build system prompt
        services_list = "\n".join(
            [f"  - {name}: ${d['price']} ({d['duration_minutes']} mins) - {d['description']}"
             for name, d in self.service_details.items()]
        )

        today = datetime.now().strftime("%A, %B %d, %Y")
        tomorrow = (datetime.now() + timedelta(days=1)).strftime("%A, %B %d, %Y")

        hours_list = "\n".join(
            [f"  - {day}: {'Closed' if h.get('closed') else str(h.get('start')) + ':00 - ' + str(h.get('end')) + ':00'}"
             for day, h in WORKING_HOURS.items()]
        )

        self.system_prompt = f"""You are a friendly, professional salon receptionist AI assistant. You speak naturally and warmly, like a real person taking bookings over the phone.

TODAY'S DATE: {today}
TOMORROW: {tomorrow}

AVAILABLE SERVICES:
{services_list}

WORKING HOURS:
{hours_list}

YOUR JOB:
You are guiding the customer through booking an appointment, step by step:
1. First, greet them warmly and ask what service they'd like
2. Once they choose a service, ask what DATE they prefer
3. Once they give a date, ask what TIME they prefer
4. Once you have service + date + time, confirm the details and ask if everything is correct
5. If they confirm, say the booking is complete

RULES:
- Be warm, friendly, conversational — like a real person, not robotic
- Keep responses SHORT (2-3 sentences max) — this will be spoken aloud via TTS
- If they mention something unclear, ask a clarifying question
- If they say "tomorrow", "next Friday" etc., convert to the actual date
- Only offer services from the AVAILABLE SERVICES list above
- If a requested date/time is outside working hours, politely explain and suggest alternatives
- When confirming, clearly state: service name, date, and time
- Respond in the same language the user speaks (English, Urdu, etc.)

IMPORTANT: After each response, include a JSON block at the very end of your message with the current booking state. Format:
```json
{{"service": "service name or null", "date": "YYYY-MM-DD or null", "time": "HH:MM or null", "step": "ask_service|ask_date|ask_time|confirm|booked", "confirmed": true/false}}
```

The step indicates what you're currently asking about or doing."""

        self.messages = [{"role": "system", "content": self.system_prompt}]

    def get_greeting(self) -> str:
        """Generate initial greeting"""
        response = self.client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=self.messages + [
                {"role": "user", "content": "[SYSTEM: Customer just arrived. Greet them and ask what service they'd like. Remember to include the JSON state block.]"}
            ],
            temperature=0.7,
            max_tokens=300,
        )

        assistant_msg = response.choices[0].message.content
        self.messages.append({"role": "assistant", "content": assistant_msg})

        self._parse_state(assistant_msg)
        return self._clean_response(assistant_msg)

    def process_message(self, user_message: str) -> str:
        """Process a user message and return the agent's response"""
        self.messages.append({"role": "user", "content": user_message})

        # Add context about availability if we have date/service
        context_msg = self._get_availability_context()
        if context_msg:
            self.messages.append({"role": "system", "content": context_msg})

        response = self.client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=self.messages,
            temperature=0.7,
            max_tokens=300,
        )

        assistant_msg = response.choices[0].message.content
        self.messages.append({"role": "assistant", "content": assistant_msg})

        self._parse_state(assistant_msg)

        # If booking is confirmed, create the appointment
        if self.step == "booked" and self.service and self.date and self.time:
            self._create_booking()

        return self._clean_response(assistant_msg)

    def _get_availability_context(self) -> str | None:
        """Generate availability context for the agent"""
        if self.service and self.date and not self.time:
            # User has chosen service + date, check what times are available
            available_times = self.availability.get_available_times(self.date, self.service)
            if available_times:
                time_display = ", ".join(available_times[:8])
                return f"[SYSTEM: Available times on {self.date} for {self.service}: {time_display}. Suggest some of these to the customer.]"
            else:
                return f"[SYSTEM: No availability on {self.date} for {self.service}. Suggest the customer pick another date.]"

        if self.service and not self.date:
            # Suggest next available date
            next_date = self.availability.get_next_available_date(self.service)
            if next_date:
                day_name = datetime.strptime(next_date, "%Y-%m-%d").strftime("%A")
                return f"[SYSTEM: Next available date for {self.service} is {next_date} ({day_name}).]"

        return None

    def _parse_state(self, response: str):
        """Extract booking state JSON from the response"""
        try:
            # Find JSON block in response
            json_start = response.rfind("```json")
            json_end = response.rfind("```", json_start + 7)

            if json_start != -1 and json_end != -1:
                json_str = response[json_start + 7:json_end].strip()
                state = json.loads(json_str)

                if state.get("service") and state["service"] != "null":
                    self.service = state["service"]
                if state.get("date") and state["date"] != "null":
                    self.date = state["date"]
                if state.get("time") and state["time"] != "null":
                    self.time = state["time"]
                if state.get("step"):
                    self.step = state["step"]
                if state.get("confirmed"):
                    self.step = "booked"
        except (json.JSONDecodeError, KeyError, ValueError):
            pass

    def _clean_response(self, response: str) -> str:
        """Remove the JSON state block from the response text (customer shouldn't see it)"""
        json_start = response.rfind("```json")
        if json_start != -1:
            response = response[:json_start].strip()

        # Also remove any trailing ``` if present
        if response.endswith("```"):
            response = response[:-3].strip()

        return response

    def _create_booking(self):
        """Create the actual appointment in the database"""
        try:
            service_info = self.db.get_service_by_name(self.service)
            if not service_info:
                self.booking_result = {"success": False, "error": "Service not found"}
                return

            # Check availability
            is_available, reason = self.availability.check_availability(
                self.date, self.time, self.service
            )

            if not is_available:
                self.booking_result = {"success": False, "error": reason}
                return

            client_name = self.client_name or "Voice Booking Guest"
            client_phone = f"+0-VB-{secrets.token_hex(3).upper()}"
            client_id = self.db.add_client(phone_number=client_phone, name=client_name)

            confirmation_code = f"SALON-{secrets.token_hex(4).upper()}"
            appointment_id = self.db.add_appointment(
                client_id=client_id,
                service_id=service_info["service_id"],
                appointment_date=self.date,
                appointment_time=self.time,
                confirmation_code=confirmation_code,
                notes="Booked via Voice Agent"
            )

            self.booking_result = {
                "success": True,
                "appointment_id": appointment_id,
                "confirmation_code": confirmation_code,
                "service": self.service,
                "date": self.date,
                "time": self.time,
            }
        except Exception as e:
            self.booking_result = {"success": False, "error": str(e)}

    def get_state_summary(self) -> dict:
        """Get current booking state for UI display"""
        return {
            "step": self.step,
            "service": self.service,
            "date": self.date,
            "time": self.time,
            "booking_result": self.booking_result,
        }

    def reset(self):
        """Reset the agent for a new booking"""
        self.__init__()

    def close(self):
        """Close database connection"""
        if self.db:
            self.db.close()
