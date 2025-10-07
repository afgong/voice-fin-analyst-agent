"""
Voice-activated financial analyst Streamlit application.
Extends hw2 financial analysis with voice interactions.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from typing import List
import os
from dotenv import load_dotenv
from datetime import datetime
import uuid

# Import our modules
from voice_handler import VoiceInputHandler, VoiceOutputHandler, VoiceInteractionHandler
from conversation_manager import ConversationManager, Intent
from database import FinancialDatabase
from data_collector import YahooFinanceCollector
from financial_analyzer import FinancialAnalyzer
from claude_integration import ClaudeAnalyst

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Annabucks - My Personalized Financial Analyst",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'session_id' not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if 'conversation_history' not in st.session_state:
    st.session_state.conversation_history = []
if 'mode' not in st.session_state:
    st.session_state.mode = "hybrid"  # voice, text, or hybrid
if 'last_transcription' not in st.session_state:
    st.session_state.last_transcription = ""
if 'last_response' not in st.session_state:
    st.session_state.last_response = ""
if 'analysis_complete' not in st.session_state:
    st.session_state.analysis_complete = False
if 'analyzed_stocks' not in st.session_state:
    st.session_state.analyzed_stocks = []


@st.cache_resource
def initialize_components():
    """Initialize all application components."""
    try:
        # Voice components
        voice_input = VoiceInputHandler()
        voice_output = VoiceOutputHandler()

        # Conversation manager
        conv_manager = ConversationManager()

        # Financial components (from hw2)
        database = FinancialDatabase()
        data_collector = YahooFinanceCollector()
        analyzer = FinancialAnalyzer()
        claude = ClaudeAnalyst()

        return {
            'voice_input': voice_input,
            'voice_output': voice_output,
            'conversation': conv_manager,
            'database': database,
            'data_collector': data_collector,
            'analyzer': analyzer,
            'claude': claude
        }
    except Exception as e:
        st.error(f"Error initializing components: {e}")
        return None


def process_voice_input(components, duration=5):
    """Process voice input from user."""
    try:
        with st.spinner("Listening..."):
            # Record and transcribe
            transcript = components['voice_input'].listen_and_transcribe(
                duration=duration,
                engine="google"
            )
            st.session_state.last_transcription = transcript
            return transcript
    except Exception as e:
        st.error(f"Voice input error: {e}")
        return None


def process_user_input(components, user_input, mode="hybrid"):
    """Process user input and generate response."""
    try:
        # Use conversation manager to parse intent
        result = components['conversation'].process_input(
            session_id=st.session_state.session_id,
            user_input=user_input,
            mode=mode
        )

        # Check if clarification needed
        if result['needs_user_input']:
            response = result['response']
            st.session_state.last_response = response
            return response

        # Execute the action based on intent
        intent = result['intent']
        entities = result['entities']

        if intent == Intent.LOOKUP_TICKER:
            response = lookup_ticker(components, entities['company_name'], mode)
        elif intent == Intent.ANALYZE_STOCK:
            # Check if it's a company name that needs lookup
            ticker = entities['tickers'][0]
            # If it's multiple words or doesn't look like a ticker, use Claude to look it up
            if ' ' in ticker or len(ticker) > 5:
                response = lookup_and_analyze(components, ticker, mode)
            else:
                response = analyze_single_stock(components, ticker, mode)
        elif intent == Intent.COMPARE_STOCKS:
            response = compare_stocks(components, entities['tickers'], mode)
        elif intent == Intent.GET_RECOMMENDATION:
            tickers = entities.get('tickers', result['context'].current_tickers)
            if tickers:
                response = get_recommendation(components, tickers[0], mode)
            else:
                response = "Please specify which stock you'd like a recommendation for."
        else:
            response = "I'm not sure how to help with that. Try asking me to analyze a stock, compare stocks, or look up a ticker symbol."

        st.session_state.last_response = response
        return response

    except Exception as e:
        st.error(f"Error processing input: {e}")
        return f"Sorry, I encountered an error: {str(e)}"


def analyze_single_stock(components, ticker, mode="hybrid"):
    """Analyze a single stock using hw2's analysis pipeline."""
    try:
        data_collector = components['data_collector']
        analyzer = components['analyzer']
        claude = components['claude']
        db = components['database']

        # Get stock info
        stock_info = data_collector.get_stock_info(ticker)
        db.add_stock(ticker, stock_info.get('company_name'))

        # Get fundamental data
        fundamental_data = data_collector.get_fundamental_data(ticker)
        if fundamental_data:
            db.store_fundamental_data(ticker, fundamental_data)

        # Get technical data
        technical_data = data_collector.get_daily_price_data(ticker)
        if not technical_data.empty:
            db.store_technical_data(ticker, technical_data)

        # Get current price
        current_price = data_collector.get_current_price(ticker)

        # Analyze the stock
        analysis = analyzer.analyze_stock(
            ticker,
            fundamental_data,
            technical_data,
            current_price
        )

        # Store analysis result
        db.store_analysis_result(ticker, analysis)

        # Generate summary
        summary = analyzer.generate_analysis_summary(analysis)

        # Generate Claude recommendation
        stock_data = [analysis]
        claude_rec = claude.generate_investment_recommendation(stock_data)

        # Combine summary and recommendation
        response = f"{summary}\n\n{claude_rec}"

        return response

    except Exception as e:
        return f"Error analyzing {ticker}: {str(e)}"


def compare_stocks(components, tickers, mode="hybrid"):
    """Compare multiple stocks using hw2's analysis."""
    try:
        # Run full analysis for all tickers
        run_bulk_analysis(tickers, components)

        # Get all analysis results
        db = components['database']
        results_df = db.get_all_analysis_results()

        # Filter to just the requested tickers
        results_df = results_df[results_df['symbol'].isin(tickers)]

        if results_df.empty:
            return "No data available for comparison."

        # Convert to list of dicts for Claude
        stocks_data = results_df.to_dict('records')

        # Generate comparison using Claude
        claude = components['claude']
        response = claude.generate_investment_recommendation(stocks_data)

        return response

    except Exception as e:
        return f"Error comparing stocks: {str(e)}"


def lookup_ticker(components, company_name, mode="hybrid"):
    """Look up ticker symbol for a company name using Claude."""
    try:
        claude = components['claude']

        # Ask Claude to look up the ticker
        prompt = f"What is the stock ticker symbol for {company_name}? Respond with ONLY the ticker symbol (e.g., 'AAPL' for Apple, 'BSX' for Boston Scientific). If the company doesn't exist or you're unsure, respond with 'UNKNOWN'."

        message = claude.client.messages.create(
            model=claude.model,
            max_tokens=100,
            messages=[{"role": "user", "content": prompt}]
        )

        ticker = message.content[0].text.strip().upper()

        if ticker == "UNKNOWN" or len(ticker) > 5:
            return f"I couldn't find a ticker symbol for {company_name}. Please try a different company name or use the ticker directly."

        return f"The ticker symbol for {company_name} is {ticker}. Would you like me to analyze it?"

    except Exception as e:
        return f"Error looking up ticker: {str(e)}"


def lookup_and_analyze(components, company_name, mode="hybrid"):
    """Look up ticker and analyze the stock."""
    try:
        claude = components['claude']

        # Ask Claude to look up the ticker
        prompt = f"What is the stock ticker symbol for {company_name}? Respond with ONLY the ticker symbol (e.g., 'AAPL', 'BSX'). If unsure, respond with 'UNKNOWN'."

        message = claude.client.messages.create(
            model=claude.model,
            max_tokens=100,
            messages=[{"role": "user", "content": prompt}]
        )

        ticker = message.content[0].text.strip().upper()

        if ticker == "UNKNOWN" or len(ticker) > 5:
            return f"I couldn't find a ticker symbol for {company_name}. Please provide a valid ticker or company name."

        # Now analyze the stock
        return analyze_single_stock(components, ticker, mode)

    except Exception as e:
        return f"Error: {str(e)}"


def get_recommendation(components, ticker, mode="hybrid"):
    """Get investment recommendation for a stock."""
    return analyze_single_stock(components, ticker, mode)


def validate_and_clean_symbols(symbols_input: str) -> List[str]:
    """Validate and clean stock symbols"""
    if not symbols_input:
        return []

    # Split by comma and clean
    symbols = [s.strip().upper() for s in symbols_input.split(',') if s.strip()]

    # Basic validation
    valid_symbols = []
    for symbol in symbols:
        if len(symbol) <= 5 and symbol.isalpha():
            valid_symbols.append(symbol)

    return valid_symbols


def run_bulk_analysis(symbols: List[str], components):
    """Run the complete hw2 analysis workflow for multiple stocks."""
    db = components['database']
    collector = components['data_collector']
    analyzer = components['analyzer']

    # Collect and analyze data for each stock
    analysis_results = []

    for symbol in symbols:
        try:
            # Get stock info
            stock_info = collector.get_stock_info(symbol)
            db.add_stock(symbol, stock_info.get('company_name'))

            # Get fundamental data
            fundamental_data = collector.get_fundamental_data(symbol)
            if fundamental_data:
                db.store_fundamental_data(symbol, fundamental_data)

            # Get technical data
            technical_data = collector.get_daily_price_data(symbol)
            if not technical_data.empty:
                db.store_technical_data(symbol, technical_data)

            # Get current price
            current_price = collector.get_current_price(symbol)

            # Perform analysis
            analysis = analyzer.analyze_stock(
                symbol,
                fundamental_data,
                technical_data,
                current_price
            )
            analysis_results.append(analysis)

            # Store in database
            db.store_analysis_result(symbol, analysis)

        except Exception as e:
            st.warning(f"Error analyzing {symbol}: {e}")
            continue

    # Rank stocks
    if analysis_results:
        ranked_stocks = analyzer.rank_stocks(analysis_results)
        st.session_state.analyzed_stocks = ranked_stocks
        st.session_state.analysis_complete = True


def display_analysis_results(components):
    """Display hw2-style analysis results with charts and rankings."""
    db = components['database']
    claude = components['claude']

    results_df = db.get_all_analysis_results()

    if results_df.empty:
        st.info("No analysis results available. Analyze some stocks first!")
        return

    st.header("📊 Analysis Results")

    # Display ranking table
    st.subheader("Stock Rankings")

    # Prepare display dataframe
    display_df = results_df.copy()
    display_df['Rank'] = range(1, len(display_df) + 1)

    # Format columns for display
    display_df['Revenue Growth'] = display_df['revenue_growth_4q'].apply(
        lambda x: f"{x:.1f}%" if pd.notna(x) else "N/A"
    )
    display_df['Avg EBIT Margin'] = display_df['avg_ebit_margin'].apply(
        lambda x: f"{x:.1f}%" if pd.notna(x) else "N/A"
    )
    display_df['Score'] = display_df['ranking_score'].apply(
        lambda x: f"{x:.1f}" if pd.notna(x) else "N/A"
    )

    # Select columns for display
    table_df = display_df[['Rank', 'symbol', 'Revenue Growth', 'Avg EBIT Margin',
                          'Score', 'recommendation']].copy()
    table_df.columns = ['Rank', 'Symbol', 'Revenue Growth (Q)', 'EBIT Margin (%)',
                       'Score', 'Recommendation']

    st.dataframe(table_df, use_container_width=True)

    # Visualizations
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Ranking Scores")
        fig_scores = px.bar(
            results_df,
            x='symbol',
            y='ranking_score',
            title="Stock Ranking Scores",
            color='ranking_score',
            color_continuous_scale='RdYlGn'
        )
        st.plotly_chart(fig_scores, use_container_width=True)

    with col2:
        st.subheader("Revenue Growth vs EBIT Margin")

        # Filter for stocks with valid data
        valid_data = results_df[
            (results_df['revenue_growth_4q'].notna()) &
            (results_df['avg_ebit_margin'].notna())
        ].copy()

        if not valid_data.empty:
            fig_scatter = px.scatter(
                valid_data,
                x='revenue_growth_4q',
                y='avg_ebit_margin',
                size='ranking_score',
                color='ranking_score',
                hover_name='symbol',
                title="Quarterly Growth vs EBIT Margin",
                color_continuous_scale='RdYlGn',
                labels={'revenue_growth_4q': 'Revenue Growth QoQ (%)', 'avg_ebit_margin': 'EBIT Margin (%)'}
            )
            st.plotly_chart(fig_scatter, use_container_width=True)
        else:
            st.info("No valid data available for visualization")

    # Claude Analysis
    st.header("🤖 AI Investment Recommendation")

    if st.button("Generate Recommendation", type="primary"):
        with st.spinner("Generating AI recommendation..."):
            try:
                # Convert dataframe to list of dicts for Claude
                stocks_data = results_df.to_dict('records')
                recommendation = claude.generate_investment_recommendation(stocks_data)
                st.write(recommendation)

            except Exception as e:
                st.error(f"Error generating recommendation: {e}")


def main():
    """Main application."""
    st.title("📊 Annabucks, My Personalized Financial Analyst")
    st.markdown("*Voice and text enabled stock analysis with AI-powered investment analysis*")

    # Initialize components
    components = initialize_components()
    if not components:
        st.error("Failed to initialize application. Please check your configuration.")
        return

    # Sidebar
    with st.sidebar:
        st.header("Settings")

        # Model selection
        st.subheader("Claude Model")
        available_models = {
            "Claude Sonnet 4.5 (Latest & Best)": "claude-sonnet-4-5-20250929",
            "Claude Opus 4.1 (Most Powerful)": "claude-opus-4-1-20250805",
            "Claude Sonnet 4": "claude-sonnet-4-20250514",
            "Claude Sonnet 3.7": "claude-3-7-sonnet-20250219",
            "Claude Haiku 3.5 (Fast & Cheap)": "claude-3-5-haiku-20241022",
            "Claude Haiku 3": "claude-3-haiku-20240307",
        }

        selected_model_name = st.selectbox(
            "Select Model",
            options=list(available_models.keys()),
            index=0,
            help="Choose which Claude model to use for analysis"
        )
        selected_model = available_models[selected_model_name]

        # Update the model if components are initialized
        if components:
            components['claude'].model = selected_model

        # Mode selection
        mode = st.radio(
            "Interaction Mode",
            ["hybrid", "voice", "text"],
            index=0,
            help="Choose how you want to interact with the assistant"
        )
        st.session_state.mode = mode

        # Voice settings (if voice mode enabled)
        auto_speak = False  # Default for text mode
        if mode in ["voice", "hybrid"]:
            st.subheader("Voice Settings")
            recording_duration = st.slider(
                "Recording Duration (seconds)",
                min_value=3,
                max_value=15,
                value=5
            )

            # Option to disable auto voice response
            auto_speak = st.checkbox(
                "Auto-play voice responses",
                value=False,
                help="Automatically play AI responses as speech (may sound artificial)"
            )
        else:
            recording_duration = 5  # Default for when not in voice mode

        st.markdown("---")

        # Bulk analysis section
        st.header("📝 Bulk Stock Analysis")

        symbols_input = st.text_area(
            "Enter stock symbols (comma-separated):",
            value="BSX, LLY, AMZN",
            placeholder="BSX, LLY, AMZN, AAPL, MSFT",
            height=80
        )

        if st.button("🚀 Analyze All Stocks", type="primary"):
            symbols = validate_and_clean_symbols(symbols_input)
            if symbols:
                with st.spinner(f"Analyzing {len(symbols)} stocks..."):
                    run_bulk_analysis(symbols, components)
                st.success("Analysis complete!")
                st.rerun()

        st.markdown("---")

        # Conversation history
        st.subheader("Conversation History")
        if st.button("Clear History"):
            st.session_state.conversation_history = []
            components['conversation'].reset_session(st.session_state.session_id)
            st.rerun()

        # Display history
        for entry in st.session_state.conversation_history[-5:]:
            with st.expander(f"{entry['timestamp'][:19]}"):
                st.write(f"**You:** {entry['input']}")
                st.write(f"**Assistant:** {entry['response'][:100]}...")

    # Main interface - show analysis results if available
    if st.session_state.analysis_complete:
        display_analysis_results(components)
        st.markdown("---")

    # Voice/text input section - separated into distinct sections
    col1, col2 = st.columns([2, 1])

    with col1:
        # Voice input section
        if mode in ["voice", "hybrid"]:
            st.subheader("🎤 Voice Query")

            if st.button("🎤 Speak Your Query", use_container_width=True):
                transcript = process_voice_input(components, duration=recording_duration)
                if transcript:
                    # Show original transcription
                    st.info(f"Transcribed: {transcript}")

                    # Fix and show corrected version
                    corrected = components['conversation'].fix_transcription(transcript)
                    if corrected.lower() != transcript.lower():
                        st.success(f"✓ Corrected to: {corrected}")

                    response = process_user_input(components, transcript, mode)

                    # Play response if voice mode AND auto-speak is enabled
                    if mode in ["voice", "hybrid"] and auto_speak:
                        try:
                            components['voice_output'].speak(response)
                        except Exception as e:
                            st.warning(f"Could not play audio: {e}")

                    # Save to history
                    st.session_state.conversation_history.append({
                        'timestamp': datetime.now().isoformat(),
                        'input': transcript,
                        'response': response
                    })

                    st.session_state.last_response = response

            st.markdown("---")

        # Text input section
        st.subheader("⌨️ Text Query")

        text_input = st.text_input(
            "Type your question:",
            placeholder="e.g., 'Analyze AAPL' or 'Compare AAPL and MSFT' or 'What is the ticker for Boston Scientific?'"
        )

        if st.button("Submit", use_container_width=True) and text_input:
            response = process_user_input(components, text_input, mode)

            # Play response if voice mode AND auto-speak is enabled
            if mode in ["voice", "hybrid"] and auto_speak:
                try:
                    components['voice_output'].speak(response)
                except Exception as e:
                    st.warning(f"Could not play audio: {e}")

            # Save to history
            st.session_state.conversation_history.append({
                'timestamp': datetime.now().isoformat(),
                'input': text_input,
                'response': response
            })

            st.session_state.last_response = response

    with col2:
        st.subheader("Quick Actions")

        # Example queries
        if st.button("📊 Analyze AAPL"):
            with st.spinner("Analyzing AAPL..."):
                response = analyze_single_stock(components, "AAPL", mode)
                st.session_state.last_response = response

        if st.button("⚖️ Compare AAPL & MSFT"):
            with st.spinner("Comparing stocks..."):
                response = compare_stocks(components, ["AAPL", "MSFT"], mode)
                st.session_state.last_response = response

        if st.button("💡 Analyze NVDA"):
            with st.spinner("Analyzing NVDA..."):
                response = analyze_single_stock(components, "NVDA", mode)
                st.session_state.last_response = response

    # Display last response
    if st.session_state.last_response:
        st.markdown("---")
        st.subheader("🤖 Latest Response")
        st.info(st.session_state.last_response)


if __name__ == "__main__":
    main()
