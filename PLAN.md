# Voice-Enabled Financial Analyst Agent - Implementation Plan

## Project Overview

This project extends the existing financial analyst agent (hw2) to support voice interactions using Google's speech services. Users will be able to speak queries about stocks and receive spoken responses with investment recommendations.

## Architecture Components

### 1. Voice Input Processing
- **Google Speech-to-Text API** integration for voice recognition
- Microphone input capture and audio preprocessing
- Voice command parsing (e.g., "Analyze AAPL", "Show my portfolio", "Compare MSFT and GOOGL")
- Error handling for unclear or incomplete speech
- Support for natural language queries

### 2. Voice Output Generation
- **Google Text-to-Speech API** for converting AI responses to speech
- Natural-sounding voice selection for financial analysis
- Audio streaming for real-time responses
- Adjustable speech rate and voice parameters
- Audio file caching for repeated responses

### 3. New Modules

#### `voice_handler.py`
- `VoiceInputHandler` class
  - Microphone capture using `pyaudio` or `sounddevice`
  - Audio buffering and streaming to Google Speech-to-Text
  - Real-time transcription display

- `VoiceOutputHandler` class
  - Text-to-speech conversion via Google TTS
  - Audio playback management
  - Voice configuration (language, pitch, speed)

#### `conversation_manager.py`
- Multi-turn conversation state management
- Context retention across voice queries
- Intent recognition for voice commands
- Confirmation flows for analysis requests

### 4. UI Modifications (Streamlit)
- Voice recording button with visual feedback
- Recording status indicator (listening/processing/speaking)
- Transcription display showing what was heard
- Audio player for TTS responses
- Mode toggle: text-only / voice-only / hybrid
- Volume controls and voice settings

### 5. Conversational Flow

**Example Interaction:**
```
User: "Analyze Apple stock"
Agent: [Speech] "I'll analyze Apple Inc. Please wait while I collect the financial data..."
Agent: [Speech] "Based on 3-year analysis, Apple shows a revenue CAGR of 8.5% and improving EBIT margins.
         The stock scores 78 out of 100. Would you like detailed recommendations?"
User: "Yes"
Agent: [Speech] "Here's my investment recommendation for Apple..."
```

**Supported Commands:**
- Single stock analysis: "Analyze [TICKER]"
- Multi-stock comparison: "Compare [TICKER1] and [TICKER2]"
- Portfolio view: "Show my portfolio" / "What stocks did I analyze?"
- Re-run analysis: "Update analysis for [TICKER]"
- Get recommendations: "Give me investment advice for [TICKER]"

### 6. Enhanced Features
- **Voice Confirmation**: Ask for confirmation before running analyses
- **Progress Updates**: Provide spoken status updates during data collection
- **Error Recovery**: Natural language error messages via voice
- **Conversation History**: Display text transcript of voice conversation
- **Interrupt Handling**: Allow users to interrupt long responses

### 7. Integration with Existing System

**Reuse from hw2:**
- `database.py` - No changes needed
- `data_collector.py` - No changes needed
- `financial_analyzer.py` - No changes needed
- `claude_integration.py` - Enhance prompts for conversational responses

**Modified Components:**
- `app.py` - Add voice UI components and handlers
- Claude prompts - Optimize for spoken delivery (shorter, clearer sentences)

### 8. New Dependencies

**Option A: Google Cloud APIs (requires credentials & billing)**
```
google-cloud-speech>=2.20.0
google-cloud-texttospeech>=2.14.0
pyaudio>=0.2.13
sounddevice>=0.4.6
streamlit-audiorecorder>=0.0.5
streamlit-webrtc>=0.47.0
pydub>=0.25.1
```

**Option B: Free Open-Source Libraries (RECOMMENDED)**

Add to `requirements.txt`:
```
# Speech-to-Text options
openai-whisper>=20231117        # Best accuracy, offline, state-of-the-art
SpeechRecognition>=3.10.0       # Easy to use, supports multiple engines
vosk>=0.3.45                    # Fast, lightweight, offline

# Text-to-Speech options
pyttsx3>=2.90                   # Simple, offline, cross-platform
gTTS>=2.5.0                     # Google TTS free API, natural voices
TTS>=0.22.0                     # Coqui TTS, high-quality neural voices, offline

# Audio handling (required for all options)
pyaudio>=0.2.13
sounddevice>=0.4.6
pydub>=0.25.1
streamlit-audiorecorder>=0.0.5
streamlit-webrtc>=0.47.0
```

**Recommended Combinations:**

1. **Best Overall (offline, high accuracy)**
   - STT: `openai-whisper` - Excellent accuracy for financial terms
   - TTS: `pyttsx3` - Simple, no setup required

2. **Fastest Setup (online, easy)**
   - STT: `SpeechRecognition` with Google backend - No API keys needed
   - TTS: `gTTS` - Natural voices, free Google API

3. **Best Quality (offline, advanced)**
   - STT: `openai-whisper` with large model
   - TTS: `TTS` (Coqui) - Neural voices, customizable

**Library Comparisons:**

**Speech-to-Text:**
| Library | Pros | Cons | Internet Required |
|---------|------|------|-------------------|
| Whisper | State-of-the-art accuracy, offline, handles accents well | Slower (needs GPU for fast), larger download | No |
| SpeechRecognition | Easy API, multiple backends | Less accurate, usage limits on free tier | Yes (Google backend) |
| Vosk | Fast, lightweight, offline | Less accurate than Whisper | No |

**Text-to-Speech:**
| Library | Pros | Cons | Internet Required |
|---------|------|------|-------------------|
| pyttsx3 | Dead simple, instant setup, offline | Robotic voice quality | No |
| gTTS | Natural-sounding voices | Requires internet, slight delay | Yes |
| Coqui TTS | Best quality, voice cloning, offline | Complex setup, larger models | No |

### 9. Environment Variables

**For Google Cloud APIs (Option A):**
```
ANTHROPIC_API_KEY=<existing>
GOOGLE_APPLICATION_CREDENTIALS=path/to/service-account-key.json
GOOGLE_CLOUD_PROJECT_ID=your-project-id
```

**For Free Open-Source Libraries (Option B):**
```
ANTHROPIC_API_KEY=<existing>
# No additional credentials needed for Whisper, pyttsx3, or Vosk
# gTTS uses free Google API (no key required, but has usage limits)
```

### 10. Error Handling Strategy

- **No microphone access**: Gracefully fall back to text mode
- **Google API failures**: Show error message and retry option
- **Poor audio quality**: Request user to repeat
- **Ambiguous commands**: Ask for clarification via voice
- **Missing financial data**: Explain via voice what's unavailable

### 11. Testing Approach

**Component Testing:**
- Voice input: Test with various accents and background noise
- Voice output: Verify audio quality and naturalness
- Intent recognition: Test command parsing accuracy
- API integration: Test Google Speech APIs with sample audio

**Integration Testing:**
- End-to-end voice analysis workflow
- Multi-turn conversations
- Error recovery scenarios
- Performance with multiple stocks

**User Testing:**
- Natural language query variations
- Voice clarity in real environments
- Response time and user experience

### 12. Implementation Phases

**Phase 1: Basic Voice I/O**
- Choose speech library (recommended: Whisper + pyttsx3 for offline)
- Implement basic speech-to-text
- Implement basic text-to-speech
- Simple command recognition

**Phase 2: Integration**
- Connect voice input to existing analysis pipeline
- Voice output for analysis results
- Basic Streamlit UI for voice

**Phase 3: Conversational Features**
- Multi-turn conversation support
- Context management
- Confirmation flows
- Error recovery

**Phase 4: Polish**
- Improved intent recognition
- Better voice prompts
- Performance optimization
- Comprehensive testing

## Success Criteria

- Users can analyze stocks using only voice commands
- Speech recognition accuracy >90% in quiet environments
- Response latency <5 seconds for simple queries
- Natural-sounding TTS output
- Graceful error handling and fallbacks
- Seamless integration with existing financial analysis features

## Future Enhancements

- Support for multiple languages
- Voice authentication for portfolio access
- Real-time stock price queries via voice
- Voice-activated alerts and notifications
- Mobile app with voice-first interface
