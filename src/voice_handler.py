"""
Voice input/output handlers using open source libraries.
Uses SpeechRecognition for STT and pyttsx3 for TTS.
"""

import os
import io
import tempfile
import wave
from typing import Optional
import speech_recognition as sr
import pyttsx3
from pydub import AudioSegment
from pydub.playback import play


class VoiceInputHandler:
    """Handles voice input via microphone using SpeechRecognition library."""

    def __init__(self, energy_threshold: int = 4000, pause_threshold: float = 0.8):
        """
        Initialize the voice input handler.

        Args:
            energy_threshold: Minimum audio energy to consider for recording
            pause_threshold: Seconds of silence to mark the end of a phrase
        """
        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = energy_threshold
        self.recognizer.pause_threshold = pause_threshold
        self.recognizer.dynamic_energy_threshold = True

    def record_audio(self, duration: Optional[int] = None, use_ambient_adjustment: bool = True) -> sr.AudioData:
        """
        Record audio from microphone.

        Args:
            duration: Recording duration in seconds (None for automatic stop on silence)
            use_ambient_adjustment: Whether to adjust for ambient noise

        Returns:
            AudioData object
        """
        with sr.Microphone() as source:
            if use_ambient_adjustment:
                print("Adjusting for ambient noise... Please wait.")
                self.recognizer.adjust_for_ambient_noise(source, duration=1)

            print("Listening... Speak now!")

            if duration:
                audio = self.recognizer.record(source, duration=duration)
            else:
                audio = self.recognizer.listen(source)

            print("Recording complete.")
            return audio

    def transcribe_audio(self, audio_data: sr.AudioData, engine: str = "google") -> str:
        """
        Transcribe audio data using specified speech recognition engine.

        Args:
            audio_data: AudioData object from recording
            engine: Recognition engine to use ("google", "sphinx", "wit", "bing", "houndify")

        Returns:
            Transcribed text
        """
        try:
            # Use Google Speech Recognition (free, no API key required)
            if engine == "google":
                transcript = self.recognizer.recognize_google(audio_data)

            # Use CMU Sphinx (offline, less accurate)
            elif engine == "sphinx":
                transcript = self.recognizer.recognize_sphinx(audio_data)

            # Use Wit.ai (requires API key)
            elif engine == "wit":
                wit_key = os.getenv("WIT_AI_KEY")
                if not wit_key:
                    raise ValueError("WIT_AI_KEY not found in environment")
                transcript = self.recognizer.recognize_wit(audio_data, key=wit_key)

            # Use Microsoft Bing (requires API key)
            elif engine == "bing":
                bing_key = os.getenv("BING_KEY")
                if not bing_key:
                    raise ValueError("BING_KEY not found in environment")
                transcript = self.recognizer.recognize_bing(audio_data, key=bing_key)

            # Use Houndify (requires API keys)
            elif engine == "houndify":
                houndify_client_id = os.getenv("HOUNDIFY_CLIENT_ID")
                houndify_client_key = os.getenv("HOUNDIFY_CLIENT_KEY")
                if not houndify_client_id or not houndify_client_key:
                    raise ValueError("HOUNDIFY credentials not found in environment")
                transcript = self.recognizer.recognize_houndify(
                    audio_data,
                    client_id=houndify_client_id,
                    client_key=houndify_client_key
                )

            else:
                raise ValueError(f"Unsupported engine: {engine}")

            return transcript.strip()

        except sr.UnknownValueError:
            raise Exception("Could not understand audio")
        except sr.RequestError as e:
            raise Exception(f"Speech recognition service error: {str(e)}")
        except Exception as e:
            raise Exception(f"Transcription failed: {str(e)}")

    def listen_and_transcribe(self, duration: Optional[int] = None, engine: str = "google") -> str:
        """
        Convenience method to record and transcribe in one call.

        Args:
            duration: Recording duration in seconds (None for automatic)
            engine: Recognition engine to use

        Returns:
            Transcribed text
        """
        audio = self.record_audio(duration=duration)
        return self.transcribe_audio(audio, engine=engine)

    def save_audio(self, audio_data: sr.AudioData, output_path: str) -> None:
        """
        Save audio data to WAV file.

        Args:
            audio_data: AudioData object
            output_path: Path to save audio file
        """
        with open(output_path, "wb") as f:
            f.write(audio_data.get_wav_data())


class VoiceOutputHandler:
    """Handles voice output using pyttsx3 (offline TTS)."""

    def __init__(self, rate: int = 150, volume: float = 0.9, voice_index: int = 0):
        """
        Initialize the voice output handler.

        Args:
            rate: Speech rate (words per minute)
            volume: Volume level (0.0 to 1.0)
            voice_index: Index of voice to use (0 for default)
        """
        self.engine = pyttsx3.init()

        # Set properties
        self.engine.setProperty('rate', rate)
        self.engine.setProperty('volume', volume)

        # Set voice
        voices = self.engine.getProperty('voices')
        if voice_index < len(voices):
            self.engine.setProperty('voice', voices[voice_index].id)

    def speak(self, text: str, block: bool = True) -> None:
        """
        Convert text to speech and play it.

        Args:
            text: Text to speak
            block: Whether to block until speech is complete
        """
        try:
            self.engine.say(text)
            if block:
                self.engine.runAndWait()
        except Exception as e:
            raise Exception(f"Speech synthesis failed: {str(e)}")

    def save_to_file(self, text: str, output_path: str) -> None:
        """
        Convert text to speech and save to audio file.

        Args:
            text: Text to convert
            output_path: Path to save audio file
        """
        try:
            self.engine.save_to_file(text, output_path)
            self.engine.runAndWait()
        except Exception as e:
            raise Exception(f"Failed to save audio: {str(e)}")

    def list_voices(self) -> list:
        """Get list of available voices."""
        voices = self.engine.getProperty('voices')
        return [{'id': v.id, 'name': v.name, 'languages': v.languages} for v in voices]

    def set_voice(self, voice_index: int) -> None:
        """
        Change the voice.

        Args:
            voice_index: Index of voice to use
        """
        voices = self.engine.getProperty('voices')
        if voice_index < len(voices):
            self.engine.setProperty('voice', voices[voice_index].id)
        else:
            raise ValueError(f"Voice index {voice_index} out of range. Available: {len(voices)}")

    def set_rate(self, rate: int) -> None:
        """
        Change speech rate.

        Args:
            rate: Words per minute
        """
        self.engine.setProperty('rate', rate)

    def set_volume(self, volume: float) -> None:
        """
        Change volume.

        Args:
            volume: Volume level (0.0 to 1.0)
        """
        if 0.0 <= volume <= 1.0:
            self.engine.setProperty('volume', volume)
        else:
            raise ValueError("Volume must be between 0.0 and 1.0")


class VoiceInteractionHandler:
    """Combined handler for complete voice interactions."""

    def __init__(
        self,
        stt_engine: str = "google",
        tts_rate: int = 150,
        tts_volume: float = 0.9,
        tts_voice_index: int = 0
    ):
        """
        Initialize combined voice interaction handler.

        Args:
            stt_engine: Speech-to-text engine
            tts_rate: Text-to-speech rate
            tts_volume: Text-to-speech volume
            tts_voice_index: Text-to-speech voice index
        """
        self.input_handler = VoiceInputHandler()
        self.output_handler = VoiceOutputHandler(
            rate=tts_rate,
            volume=tts_volume,
            voice_index=tts_voice_index
        )
        self.stt_engine = stt_engine

    def listen_and_respond(self, response_text: str, duration: Optional[int] = None) -> str:
        """
        Listen to user input and respond with speech.

        Args:
            response_text: Text to speak as response
            duration: Recording duration for input

        Returns:
            Transcribed user input
        """
        # Listen to user
        user_input = self.input_handler.listen_and_transcribe(
            duration=duration,
            engine=self.stt_engine
        )

        # Respond
        self.output_handler.speak(response_text)

        return user_input


# Example usage
if __name__ == "__main__":
    print("=== Testing Voice Input Handler ===")
    voice_input = VoiceInputHandler()

    # Test recording and transcription
    print("\nTest 1: Record for 5 seconds")
    try:
        transcript = voice_input.listen_and_transcribe(duration=5, engine="google")
        print(f"You said: {transcript}")
    except Exception as e:
        print(f"Error: {e}")

    print("\n=== Testing Voice Output Handler ===")
    voice_output = VoiceOutputHandler()

    # List available voices
    print("\nAvailable voices:")
    for i, voice in enumerate(voice_output.list_voices()):
        print(f"{i}: {voice['name']}")

    # Test speech synthesis
    print("\nTest 2: Text-to-speech")
    voice_output.speak("Hello! I'm your financial analyst assistant. How can I help you today?")

    # Test combined handler
    print("\n=== Testing Combined Handler ===")
    handler = VoiceInteractionHandler()

    print("\nTest 3: Interactive conversation")
    print("Say something about stocks...")
    try:
        user_input = handler.listen_and_respond(
            response_text="Thank you for your question. Let me analyze that for you.",
            duration=5
        )
        print(f"User said: {user_input}")
    except Exception as e:
        print(f"Error: {e}")
