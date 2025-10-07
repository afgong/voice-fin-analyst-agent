# Voice-Enabled Financial Analyst Agent

Voice-activated financial analyst combining hw2's proven analysis with voice interactions. Speak stock queries and receive AI-powered investment recommendations with interactive charts and rankings.

## Project Overview

This project integrates hw2's complete financial analysis system with voice interaction capabilities. Users can:
- **Speak or type** queries like "Analyze Apple stock" or "Compare AAPL and MSFT"
- **View interactive charts** with Plotly visualizations
- **See stock rankings** with scoring from 0-100
- **Get AI recommendations** from Claude with multiple model options
- **Analyze multiple stocks** in bulk with comprehensive metrics

**Key Technologies:**
- **Speech-to-Text:** SpeechRecognition library (uses Google's free API)
- **Text-to-Speech:** pyttsx3 (offline TTS)
- **Financial Data:** yfinance for stock data collection
- **Analysis:** Custom metrics (revenue growth, EBIT margins, technical indicators)
- **AI:** Anthropic Claude API for investment recommendations
- **Visualization:** Plotly charts for interactive data display
- **UI:** Streamlit with voice recording components

## Prerequisites

- Python 3.8 or higher (3.12+ recommended)
- **macOS users:** Homebrew (for PortAudio dependency)
- Microphone access on your computer
- Anthropic API key for Claude integration
- Existing hw2 financial analyst codebase (or use provided placeholders)

## Step-by-Step Setup Guide

### 1. Install System Dependencies (macOS)

**Important:** On macOS, you must install PortAudio before installing PyAudio (required for microphone input).

```bash
# Install Homebrew if you haven't already
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Install PortAudio
brew install portaudio
```

**Linux users:**
```bash
# Ubuntu/Debian
sudo apt-get install portaudio19-dev python3-pyaudio

# Fedora
sudo dnf install portaudio-devel
```

**Windows users:**
- PyAudio wheels are available on PyPI and should install directly with pip

### 2. Clone and Structure Your Repository

```bash
# Create project directory
mkdir voice-fin-analyst-agent
cd voice-fin-analyst-agent

# Initialize git
git init

# Create directory structure
mkdir -p src tests data
touch .env .gitignore README.md requirements.txt
```

Your repository structure should look like:
```
voice-fin-analyst-agent/
├── .env                          # Environment variables (DO NOT commit)
├── .env.example                  # Environment template
├── .gitignore                    # Git ignore file
├── README.md                     # This file
├── requirements.txt              # Python dependencies
├── src/
│   ├── __init__.py
│   ├── app.py                    # Streamlit application
│   ├── voice_handler.py          # Voice input/output (SpeechRecognition + pyttsx3)
│   ├── conversation_manager.py   # Multi-turn conversation & intent recognition
│   ├── database.py               # Data persistence
│   ├── data_collector.py         # Stock data collection (yfinance)
│   ├── financial_analyzer.py     # Financial metrics calculation
│   └── claude_integration.py     # Anthropic Claude API integration
├── tests/
│   └── __init__.py
└── data/
    └── financial_data.db         # SQLite database (auto-created)
```

### 3. Set Up Python Environment

#### 3.1 Create Virtual Environment
```bash
# Create virtual environment
python -m venv venv

# Activate it
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate
```

#### 3.2 Install Dependencies

**The `requirements.txt` is already provided in the repository.**

Install all dependencies:
```bash
pip install -r requirements.txt
```

**Important for macOS users:**

If you get a PyAudio installation error, you **must** install PortAudio first (Step 1):

```bash
# 1. Install PortAudio via Homebrew
brew install portaudio

# 2. Then install PyAudio
pip install pyaudio
```

The complete installation sequence for macOS:
```bash
# System dependency
brew install portaudio

# Python dependencies
pip install -r requirements.txt

# If PyAudio still fails, try:
pip install pyaudio
```

### 4. Configure Environment Variables

Create `.env` file from the template:
```bash
cp .env.example .env
```

Edit `.env` and add your Anthropic API key:
```bash
# Anthropic API (REQUIRED)
ANTHROPIC_API_KEY=sk-ant-your-api-key-here

# Optional: Alternative STT engines (if not using Google's free API)
# WIT_AI_KEY=your-wit-ai-key
# BING_KEY=your-bing-key
# HOUNDIFY_CLIENT_ID=your-houndify-client-id
# HOUNDIFY_CLIENT_KEY=your-houndify-client-key
```

**Note:** This project uses:
- **SpeechRecognition** with Google's free API (no credentials needed for basic use)
- **pyttsx3** for offline TTS (no API required)
- You only need the Anthropic API key for Claude integration

### 5. Run the Application

```bash
# From project root
streamlit run src/app.py
```

The app will open in your browser at `http://localhost:8501`

**Grant microphone permissions** when prompted by your OS.

### 6. Using the Application

The app provides multiple ways to interact and analyze stocks:

#### Bulk Stock Analysis (Primary Feature)

1. **In the sidebar**, enter comma-separated stock symbols:
   ```
   BSX, LLY, AMZN
   ```

2. **Click "🚀 Analyze All Stocks"**

3. **View comprehensive results:**
   - **Rankings table** with scores, revenue growth, EBIT margins
   - **Interactive charts** showing scores and growth vs margins
   - **AI recommendations** from Claude

#### Voice/Text Queries (Secondary Feature)

**Interaction Modes:**
- **Hybrid** (default): Use both voice and text input
- **Voice**: Voice-only interaction
- **Text**: Traditional text-based interaction

**Voice Commands** (click 🎤 Speak button):
- "Analyze Apple" → Full analysis of AAPL stock
- "Compare Apple and Microsoft" → Side-by-side comparison
- "What is the ticker for Boston Scientific?" → Ticker lookup
- "Give me a recommendation for Tesla" → Investment advice

**Text Commands** (type in input box):
- `Analyze AAPL`
- `Compare AAPL and MSFT`
- `What's the ticker for Nvidia?`

**Quick Action Buttons:**
- 📊 Analyze AAPL
- ⚖️ Compare AAPL & MSFT
- 💡 Analyze NVDA

#### Model Selection

Choose your Claude model in the sidebar:
- **Claude Sonnet 4.5** (Latest & Best) - Recommended
- **Claude Opus 4.1** (Most Powerful)
- **Claude Haiku 3.5** (Fast & Cheap)

#### Voice Settings

- **Recording Duration**: 3-15 seconds
- **Auto-play responses**: Toggle TTS on/off (default: off)

## What Gets Analyzed

For each stock, the system calculates:

**Fundamental Metrics:**
- Revenue growth (quarter-over-quarter)
- EBIT margin average (4 quarters)
- EBIT margin trend

**Technical Indicators:**
- Current price
- Moving averages (20, 50, 200-day)
- Price vs MA analysis
- MA50 rising trend

**Ranking System:**
- **0-100 score** based on:
  - Revenue growth (40 points)
  - EBIT margin (40 points)
  - Rising MA50 (20 points)

**AI Recommendations:**
- Claude analyzes all metrics
- Provides buy/hold/sell recommendations
- Suggests portfolio allocations
- Identifies risks and opportunities

## Troubleshooting

### PyAudio Installation Issues (macOS)

**Error:** `portaudio.h file not found` or `Failed building wheel for PyAudio`

**Solution:**
```bash
# Install PortAudio first
brew install portaudio

# Then install PyAudio
pip install pyaudio
```

### Microphone Not Working

**macOS:**
1. Go to System Settings → Privacy & Security → Microphone
2. Enable access for Terminal or your Python app
3. Restart the Streamlit app

**Linux:**
```bash
# Check if microphone is detected
arecord -l

# Install ALSA utils if needed
sudo apt-get install alsa-utils
```

### Speech Recognition Errors

**Error:** `Could not understand audio`
- Speak more clearly and slowly
- Ensure you're in a quiet environment
- Adjust recording duration in the sidebar (3-15 seconds)

**Error:** `Speech recognition service error`
- Check your internet connection (Google's free API requires internet)
- If using offline mode, install pocketsphinx:
  ```bash
  pip install pocketsphinx
  ```

### Text-to-Speech Issues

**pyttsx3 not speaking on macOS:**
- pyttsx3 uses macOS's built-in speech synthesis
- Try adjusting voice settings in the code
- Alternative: Install `espeak`:
  ```bash
  brew install espeak
  ```

### Database Errors

**Error:** `unable to open database file`
- The database is auto-created in `data/financial_data.db`
- Ensure the `data/` directory exists
- Check write permissions

## Architecture

### Voice Processing Flow
1. User clicks "Speak" button
2. `VoiceInputHandler` records audio via microphone
3. SpeechRecognition transcribes audio using Google's API
4. `ConversationManager` parses intent and extracts entities
5. Financial analysis is performed (hw2 pipeline)
6. Response is formatted and displayed
7. (Optional) `VoiceOutputHandler` converts to speech via pyttsx3

### Financial Analysis Pipeline (from hw2)
1. **Data Collection** (`data_collector.py`):
   - Yahoo Finance API via yfinance
   - Quarterly fundamentals (revenue, EBIT, margins)
   - Daily price data with moving averages
   - Current stock prices

2. **Analysis** (`financial_analyzer.py`):
   - Calculate revenue growth (QoQ)
   - Compute EBIT margin averages
   - Analyze technical indicators (MA20, MA50, MA200)
   - Generate 0-100 ranking scores
   - Assign recommendations (Strong Buy → Sell)

3. **Storage** (`database.py`):
   - SQLite database for persistence
   - Stores fundamentals, technicals, analysis results
   - Enables historical tracking

4. **AI Recommendations** (`claude_integration.py`):
   - Claude API integration
   - Professional investment reports
   - Portfolio allocation suggestions
   - Risk/opportunity identification

### Key Components

**Voice Modules (new in hw4):**
- `voice_handler.py` - STT/TTS using SpeechRecognition + pyttsx3
- `conversation_manager.py` - Intent recognition, transcription fixes, context

**Financial Modules (from hw2):**
- `database.py` - SQLite persistence layer
- `data_collector.py` - Yahoo Finance data fetching
- `financial_analyzer.py` - Metrics calculation and ranking
- `claude_integration.py` - AI-powered recommendations

**UI:**
- `app.py` - Streamlit application combining both systems

## Project Features

### Voice Capabilities (hw4)
✅ **Voice Input**: Microphone recording with speech-to-text
✅ **Voice Output**: Optional text-to-speech with adjustable settings
✅ **Multi-turn Conversations**: Context retention across queries
✅ **Intent Recognition**: Parse natural language commands
✅ **Transcription Fixes**: Auto-correct common STT errors
✅ **Hybrid Mode**: Switch between voice, text, or both
✅ **Conversation History**: Track past interactions

### Financial Analysis (hw2)
✅ **Bulk Stock Analysis**: Analyze multiple stocks simultaneously
✅ **Comprehensive Metrics**: Revenue growth, EBIT margins, technical indicators
✅ **Ranking System**: 0-100 scoring with buy/hold/sell recommendations
✅ **Interactive Charts**: Plotly visualizations for scores and metrics
✅ **Database Storage**: SQLite persistence for historical data
✅ **AI Recommendations**: Claude-powered investment reports
✅ **Model Selection**: Choose from multiple Claude models
✅ **Real-time Data**: Live stock prices and fundamentals via yfinance

### User Experience
✅ **Quick Actions**: One-click analysis buttons
✅ **Ticker Lookup**: Natural language company name → ticker conversion
✅ **Progress Indicators**: Real-time feedback during analysis
✅ **Error Handling**: Graceful fallbacks for missing data

## Testing

Run the integration test to verify all components:

```bash
python test_integration.py
```

Expected output:
```
✓ All components initialized successfully!
✓ Analysis complete for AAPL
✓ FULL INTEGRATION TEST PASSED!
```

## Example Session

```bash
# 1. Start the app
streamlit run src/app.py

# 2. In sidebar: Enter stocks
BSX, LLY, AMZN

# 3. Click "Analyze All Stocks"
# → View rankings table and charts

# 4. Click "Generate AI Recommendation"
# → Get Claude's investment report

# 5. Try voice query:
# Click 🎤 and say: "Analyze Boston Scientific"
# → Get detailed BSX analysis
```

## Next Steps

- [ ] Add portfolio tracking across sessions
- [ ] Implement voice interruption for long responses
- [ ] Add audio caching for repeated queries
- [ ] Support for multiple languages (STT/TTS)
- [ ] Historical comparison (compare current vs past analysis)
- [ ] Email/PDF report generation
- [ ] Deploy to Streamlit Cloud

## License

See LICENSE file for details.
