"""
Voice Integration - Phase 3 (Rewritten)
Speech-to-Text via OpenAI Whisper API + Text-to-Speech via OpenAI TTS
Works with browser-based audio recording (st.audio_input)
"""
import os
import io
import tempfile
from typing import Optional
from openai import OpenAI
from config import OPENAI_API_KEY


class SpeechToText:
    """Converts audio to text using OpenAI Whisper API"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or OPENAI_API_KEY
        self.client = OpenAI(api_key=self.api_key)

    def transcribe_audio_file(self, audio_path: str, language: Optional[str] = None) -> dict:
        """
        Transcribe an audio file using OpenAI Whisper API
        Args:
            audio_path: Path to audio file
            language: Language code (e.g., 'en', 'ur')
        Returns: Dict with 'text' and 'language'
        """
        try:
            with open(audio_path, "rb") as f:
                kwargs = {"model": "whisper-1", "file": f}
                if language:
                    kwargs["language"] = language
                result = self.client.audio.transcriptions.create(**kwargs)

            return {
                "text": result.text,
                "language": language or "auto",
            }
        except Exception as e:
            return {
                "text": "",
                "language": "unknown",
                "error": str(e),
            }

    def transcribe_audio_bytes(self, audio_bytes: bytes, language: Optional[str] = None) -> dict:
        """
        Transcribe raw audio bytes (from st.audio_input) using OpenAI Whisper API
        Args:
            audio_bytes: Raw audio bytes (WAV format from browser)
            language: Language code
        Returns: Dict with 'text'
        """
        tmp_path = None
        try:
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                tmp.write(audio_bytes)
                tmp_path = tmp.name

            return self.transcribe_audio_file(tmp_path, language)
        except Exception as e:
            return {
                "text": "",
                "language": "unknown",
                "error": str(e),
            }
        finally:
            if tmp_path and os.path.exists(tmp_path):
                os.unlink(tmp_path)


class TextToSpeech:
    """Converts text to speech using OpenAI TTS"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or OPENAI_API_KEY
        self.client = OpenAI(api_key=self.api_key)

    def generate_speech(self, text: str, voice: str = "nova") -> Optional[bytes]:
        """
        Generate speech audio bytes using OpenAI TTS
        Args:
            text: Text to speak
            voice: Voice options: 'alloy', 'echo', 'fable', 'onyx', 'shimmer', 'nova'
        Returns: Audio bytes (mp3) or None
        """
        try:
            response = self.client.audio.speech.create(
                model="tts-1",
                voice=voice,
                input=text,
            )
            return response.content
        except Exception as e:
            print(f"TTS Error: {e}")
            return None

    def generate_speech_to_file(self, text: str, output_path: str, voice: str = "nova") -> Optional[str]:
        """Generate speech and save to file"""
        audio_bytes = self.generate_speech(text, voice)
        if audio_bytes:
            with open(output_path, "wb") as f:
                f.write(audio_bytes)
            return output_path
        return None


class VoiceAssistant:
    """
    Complete voice booking assistant.
    Records from browser via st.audio_input, transcribes via OpenAI Whisper API,
    responds via OpenAI TTS played back in the browser.
    """

    def __init__(self, api_key: Optional[str] = None):
        key = api_key or OPENAI_API_KEY
        self.stt = SpeechToText(api_key=key)
        self.tts = TextToSpeech(api_key=key)

    def transcribe(self, audio_bytes: bytes, language: Optional[str] = None) -> str:
        """Transcribe browser-recorded audio bytes to text"""
        result = self.stt.transcribe_audio_bytes(audio_bytes, language)
        return result.get("text", "")

    def speak(self, text: str, voice: str = "nova") -> Optional[bytes]:
        """Generate TTS audio bytes for playback in the browser"""
        return self.tts.generate_speech(text, voice)


if __name__ == "__main__":
    print("=== Voice Integration Test ===\n")

    print("1️⃣  Testing OpenAI Whisper API connection...")
    try:
        stt = SpeechToText()
        print("   ✅ SpeechToText initialized (OpenAI Whisper API)")
    except Exception as e:
        print(f"   ❌ Error: {e}")

    print("\n2️⃣  Testing OpenAI TTS...")
    try:
        tts = TextToSpeech()
        audio = tts.generate_speech("Hello! Welcome to the salon.", voice="nova")
        if audio:
            print(f"   ✅ TTS generated {len(audio)} bytes of audio")
        else:
            print("   ❌ TTS returned no audio")
    except Exception as e:
        print(f"   ❌ Error: {e}")

    print("\n✅ Voice components ready!")
