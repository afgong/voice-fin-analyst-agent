# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Voice-activated financial analyst agent that extends an existing financial analysis system (hw2) with voice interactions using Google Cloud Speech services. Users speak queries about stocks and receive spoken investment recommendations.

## Architecture

### Core Components

**Reused from hw2 (no modifications needed):**
- `database.py` - Financial data persistence
- `data_collector.py` - Stock data collection
- `financial_analyzer.py` - Financial metrics calculation

**New voice modules:**
- `voice_handler.py` - Contains `VoiceInputHandler` (microphone capture + Google Speech-to-Text) and `VoiceOutputHandler` (Google TTS + audio playback)
- `conversation_manager.py` - Multi-turn conversation state, context retention, intent recognition

**Modified components:**
- `app.py` - Streamlit UI with voice recording button, transcription display, audio player, mode toggle (text/voice/hybrid)
- `claude_integration.py` - Prompts optimized for conversational spoken delivery (shorter, clearer sentences)

### Voice Interaction Flow

1. User speaks command (e.g., "Analyze Apple stock")
2. `VoiceInputHandler` captures audio via microphone, streams to Google Speech-to-Text
3. `conversation_manager.py` parses intent and maintains context
4. Existing financial analysis pipeline executes (data_collector → financial_analyzer → claude_integration)
5. `VoiceOutputHandler` converts response to speech via Google TTS and plays audio
6. Streamlit UI displays transcription and provides audio playback controls

### Supported Voice Commands

- Single stock: "Analyze [TICKER]"
- Comparison: "Compare [TICKER1] and [TICKER2]"
- Portfolio: "Show my portfolio"
- Re-run: "Update analysis for [TICKER]"
- Recommendations: "Give me investment advice for [TICKER]"

## Environment Setup

Required environment variables in `.env`:
```
ANTHROPIC_API_KEY=<your-key>
GOOGLE_APPLICATION_CREDENTIALS=path/to/service-account-key.json
GOOGLE_CLOUD_PROJECT_ID=your-project-id
```

## Dependencies

Google Cloud APIs for speech:
- `google-cloud-speech>=2.20.0`
- `google-cloud-texttospeech>=2.14.0`

Audio handling:
- `pyaudio>=0.2.13` or `sounddevice>=0.4.6`
- `pydub>=0.25.1`

Streamlit components:
- `streamlit-audiorecorder>=0.0.5`
- `streamlit-webrtc>=0.47.0`

## Error Handling Strategy

- No microphone access → fall back to text mode
- Google API failures → show error and retry option
- Poor audio quality → request user to repeat
- Ambiguous commands → ask for clarification via voice
- Missing financial data → explain unavailability via voice

## Implementation Phases

Phase 1: Basic voice I/O (Google APIs, STT/TTS, simple commands)
Phase 2: Integration (connect voice to analysis pipeline, basic Streamlit UI)
Phase 3: Conversational features (multi-turn support, context, confirmations)
Phase 4: Polish (better intent recognition, optimized prompts, testing)
