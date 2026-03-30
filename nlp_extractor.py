"""
Natural Language Understanding - Phase 2 (Updated)
Extracts structured data from raw user input using LangChain and OpenAI.
ConversationManager now merges entities across turns for multi-turn booking.
"""
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, timedelta
import json
import re

# ===== PYDANTIC MODELS FOR STRUCTURED OUTPUT =====

class BookingRequest(BaseModel):
    """Structured booking request extracted from natural language"""
    services: list[str] = Field(description="List of services requested (e.g., ['Haircut', 'Shave'])")
    date: Optional[str] = Field(default=None, description="Appointment date in YYYY-MM-DD format")
    time: Optional[str] = Field(default=None, description="Appointment time in HH:MM format")
    time_period: Optional[str] = Field(default=None, description="Time period if specific time not mentioned (e.g., 'morning', 'afternoon', 'evening')")
    client_name: Optional[str] = Field(default=None, description="Client name if mentioned")
    phone_number: Optional[str] = Field(default=None, description="Client phone number if mentioned")
    email: Optional[str] = Field(default=None, description="Client email if mentioned")
    duration_preference: Optional[str] = Field(default=None, description="Preference about appointment duration")
    special_requests: Optional[str] = Field(default=None, description="Any special requests or notes")
    is_ambiguous: bool = Field(default=False, description="True if the request requires clarification")
    clarification_needed: Optional[str] = Field(default=None, description="What information is missing or unclear")


class EntityExtractor:
    """Extracts booking entities from natural language using LangChain"""

    def __init__(self, api_key=None):
        from config import OPENAI_API_KEY
        self.api_key = api_key or OPENAI_API_KEY
        self.llm = ChatOpenAI(
            model="gpt-3.5-turbo",
            temperature=0,
            api_key=self.api_key,
            max_tokens=500
        )
        self.parser = PydanticOutputParser(pydantic_object=BookingRequest)

    def extract_entities(self, user_input: str, available_services: list[str]) -> BookingRequest:
        """
        Extract structured data from user input
        """
        prompt = PromptTemplate(
            template="""You are a helpful salon booking assistant. Extract booking information from the user's request.

Available services: {services}
Today's date: {today}

User request: "{user_input}"

Extract the following information:
1. Which services the user wants (must match Available services exactly)
2. Preferred date (in YYYY-MM-DD format, TODAY = {today})
3. Preferred time (in HH:MM 24-hour format) or time period (morning/afternoon/evening/late)
4. Client name/phone/email if mentioned
5. Any special requests or notes
6. Whether clarification is needed

If the user says "tomorrow", interpret as {tomorrow}
If the user says "next Friday", calculate the actual date
If the user mentions "afternoon", set time_period to "afternoon"

{format_instructions}

Remember: Be strict about service names - only use exact matches from the Available services list.
If a service isn't in the list, mark is_ambiguous=true and list which services are not available.""",

            input_variables=["user_input", "services"],
            partial_variables={
                "today": datetime.now().strftime("%Y-%m-%d"),
                "tomorrow": (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d"),
                "format_instructions": self.parser.get_format_instructions()
            }
        )

        chain = prompt | self.llm | self.parser

        result = chain.invoke({
            "user_input": user_input,
            "services": ", ".join(available_services)
        })

        return result

    def clarify_missing_info(self, booking_request: BookingRequest, context: str = "") -> str:
        """
        Generate a clarification question for missing information
        """
        missing_items = []

        if not booking_request.services:
            missing_items.append("service")

        if not booking_request.date and not booking_request.time_period:
            missing_items.append("date/time")

        if booking_request.is_ambiguous:
            missing_items.append(booking_request.clarification_needed)

        if not missing_items:
            return "I have all the information needed. Let me confirm your booking."

        prompt_template = PromptTemplate(
            template="""You are a friendly salon booking assistant. Generate a natural, conversational clarification question.

Booking details received so far:
- Services: {services}
- Date: {date}
- Time: {time}
- Time Period: {time_period}
- Special Requests: {special_requests}

Missing information needed: {missing_items}

Generate ONE natural, friendly question to ask the user to clarify the missing information.
Keep it conversational and helpful. Do NOT mention all missing items, just ask about the most important one first.""",

            input_variables=["services", "date", "time", "time_period", "special_requests", "missing_items"]
        )

        chain = prompt_template | self.llm

        response = chain.invoke({
            "services": booking_request.services or "Not specified",
            "date": booking_request.date or "Not specified",
            "time": booking_request.time or "Not specified",
            "time_period": booking_request.time_period or "Not specified",
            "special_requests": booking_request.special_requests or "None",
            "missing_items": ", ".join(missing_items)
        })

        return response.content

    def parse_time_period_to_time(self, time_period: str) -> str:
        """Convert time period to specific time slot"""
        period_map = {
            "morning": "09:00",
            "morning early": "08:00",
            "morning late": "11:00",
            "afternoon": "14:00",
            "afternoon early": "12:00",
            "afternoon late": "16:00",
            "evening": "18:00",
            "late": "19:00",
        }
        return period_map.get(time_period.lower(), "14:00")

    def combine_services(self, services: list[str]) -> str:
        """Combine multiple services into a single service if available"""
        if len(services) == 1:
            return services[0]

        services_sorted = sorted(services)
        combo_key = " & ".join(services_sorted)

        from config import SERVICE_MENU
        if combo_key in SERVICE_MENU:
            return combo_key

        return services[0]


class ConversationManager:
    """Manages multi-turn conversations to refine booking requests.
    Now merges entities across turns so partial info accumulates."""

    def __init__(self):
        self.extractor = EntityExtractor()
        self.conversation_history = []
        self.accumulated = BookingRequest(services=[])

    def _merge(self, new: BookingRequest):
        """Merge new extraction into accumulated booking request"""
        if new.services:
            self.accumulated.services = new.services
        if new.date:
            self.accumulated.date = new.date
        if new.time:
            self.accumulated.time = new.time
        if new.time_period:
            self.accumulated.time_period = new.time_period
        if new.client_name:
            self.accumulated.client_name = new.client_name
        if new.phone_number:
            self.accumulated.phone_number = new.phone_number
        if new.email:
            self.accumulated.email = new.email
        if new.special_requests:
            self.accumulated.special_requests = new.special_requests
        # Clear ambiguity if new extraction is clear
        self.accumulated.is_ambiguous = new.is_ambiguous
        self.accumulated.clarification_needed = new.clarification_needed

    def process_user_message(self, message: str, available_services: list[str]) -> tuple[BookingRequest, bool]:
        """
        Process a user message and determine if booking is complete.
        Merges information across multiple turns.
        """
        booking_request = self.extractor.extract_entities(message, available_services)

        self.conversation_history.append({
            "role": "user",
            "content": message,
            "booking_request": booking_request
        })

        # Merge into accumulated state
        self._merge(booking_request)

        # Check if we have all required information
        is_complete = (
            self.accumulated.services and
            (self.accumulated.date or self.accumulated.time_period) and
            not self.accumulated.is_ambiguous
        )

        return self.accumulated, is_complete

    def get_confirmation_message(self, booking_request: BookingRequest = None) -> str:
        """Generate a confirmation message for the user"""
        br = booking_request or self.accumulated

        date_display = br.date or br.time_period or "TBD"
        time_display = br.time or "As available"
        services_display = " and ".join(br.services) if br.services else "Services"

        message = f"Perfect! Let me confirm your booking:\n\n"
        message += f"📋 Services: {services_display}\n"
        message += f"📅 Date: {date_display}\n"
        message += f"🕐 Time: {time_display}\n"

        if br.special_requests:
            message += f"📝 Special Requests: {br.special_requests}\n"

        message += f"\nDoes this look correct?"
        return message

    def reset(self):
        """Reset conversation state"""
        self.conversation_history = []
        self.accumulated = BookingRequest(services=[])


if __name__ == "__main__":
    from config import SERVICE_MENU

    print("=== Entity Extraction Test ===\n")

    available_services = list(SERVICE_MENU.keys())
    print(f"Available services: {available_services}\n")

    extractor = EntityExtractor()

    test_inputs = [
        "I want a trim and a shave tomorrow afternoon.",
        "Can I get a haircut on Friday at 4 PM?",
        "I need a facial",
        "Haircut please, sometime next week",
    ]

    for user_input in test_inputs:
        print(f"User: {user_input}")
        try:
            booking = extractor.extract_entities(user_input, available_services)
            print(f"Extracted: {booking.model_dump_json(indent=2)}\n")
        except Exception as e:
            print(f"Error: {e}\n")
