"""
Conversation manager for multi-turn voice interactions.
Handles context retention, intent recognition, and conversation flow.
"""

import re
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class Intent(Enum):
    """User intent types."""
    ANALYZE_STOCK = "analyze_stock"
    COMPARE_STOCKS = "compare_stocks"
    SHOW_PORTFOLIO = "show_portfolio"
    UPDATE_ANALYSIS = "update_analysis"
    GET_RECOMMENDATION = "get_recommendation"
    LOOKUP_TICKER = "lookup_ticker"
    CLARIFICATION = "clarification"
    CONFIRMATION = "confirmation"
    UNKNOWN = "unknown"


@dataclass
class ConversationTurn:
    """Represents a single turn in the conversation."""
    timestamp: datetime
    user_input: str
    intent: Intent
    entities: Dict[str, any]
    response: str
    mode: str = "voice"  # voice, text, or hybrid


@dataclass
class ConversationContext:
    """Maintains conversation state and context."""
    session_id: str
    turns: List[ConversationTurn] = field(default_factory=list)
    current_tickers: List[str] = field(default_factory=list)
    last_analysis_type: Optional[str] = None
    user_preferences: Dict[str, any] = field(default_factory=dict)
    awaiting_confirmation: bool = False
    pending_action: Optional[Dict[str, any]] = None

    def add_turn(self, turn: ConversationTurn):
        """Add a conversation turn."""
        self.turns.append(turn)

        # Update context based on the turn
        if turn.entities.get('tickers'):
            self.current_tickers = turn.entities['tickers']
        if turn.entities.get('analysis_type'):
            self.last_analysis_type = turn.entities['analysis_type']

    def get_recent_turns(self, n: int = 3) -> List[ConversationTurn]:
        """Get the n most recent conversation turns."""
        return self.turns[-n:] if self.turns else []

    def clear_context(self):
        """Clear the conversation context."""
        self.current_tickers = []
        self.last_analysis_type = None
        self.awaiting_confirmation = False
        self.pending_action = None


class ConversationManager:
    """Manages multi-turn conversations and intent recognition."""

    def __init__(self):
        self.contexts: Dict[str, ConversationContext] = {}

        # Common speech recognition errors for financial commands
        self.transcription_fixes = {
            # Common misheard words
            r'\bannalise\b': 'analyze',
            r'\banalise\b': 'analyze',
            r'\banalyse\b': 'analyze',
            r'\banalize\b': 'analyze',
            r'\bcompair\b': 'compare',
            r'\bcompare\b': 'compare',
            r'\bstocks?\b': 'stock',
            r'\bticker\b': 'ticker',

            # Company name corrections (common misheard)
            r'\bapple\b': 'AAPL',
            r'\bmicrosoft\b': 'MSFT',
            r'\btesla\b': 'TSLA',
            r'\bgoogle\b': 'GOOGL',
            r'\bamazon\b': 'AMZN',
            r'\bmeta\b': 'META',
            r'\bfacebook\b': 'META',
            r'\bnvidia\b': 'NVDA',
            r'\bintel\b': 'INTC',
            r'\bamd\b': 'AMD',
            r'\bboston scientific(?:\s+corporation)?\b': 'BSX',
            r'\blilly\b': 'LLY',
            r'\beli lilly\b': 'LLY',
        }

        # Intent patterns
        self.intent_patterns = {
            Intent.ANALYZE_STOCK: [
                r"analyze\s+(.+?)(?:\s+stock)?$",  # Match everything after "analyze" (including multi-word names)
                r"tell me about\s+(.+?)(?:\s+stock)?$",
                r"what do you think about\s+(.+?)(?:\s+stock)?$",
                r"look at\s+(.+?)(?:\s+stock)?$",
                r"check\s+(.+?)(?:\s+stock)?$",
                r"(?:what's|what is)\s+(?:the\s+)?ticker\s+(?:for|of|symbol\s+for)\s+(.+)",
            ],
            Intent.LOOKUP_TICKER: [
                r"(?:what's|what is)\s+(?:the\s+)?ticker\s+(?:for|of)\s+(.+)",
                r"ticker\s+(?:symbol\s+)?(?:for|of)\s+(.+)",
                r"stock\s+symbol\s+(?:for|of)\s+(.+)",
            ],
            Intent.COMPARE_STOCKS: [
                r"compare\s+(.+?)\s+(?:and|with|versus|vs)\s+(.+?)(?:\s+stocks?)?$",  # Multi-word company names
                r"compare\s+(.+?)\s+(?:and|with|versus|vs)\s+(.+)",  # Without end anchor as fallback
                r"(.+?)\s+(?:versus|vs)\s+(.+?)$",
                r"difference between\s+(.+?)\s+and\s+(.+?)$",
            ],
            Intent.SHOW_PORTFOLIO: [
                r"show\s+(?:my\s+)?portfolio",
                r"what's in my portfolio",
                r"portfolio\s+status",
                r"my\s+holdings",
            ],
            Intent.UPDATE_ANALYSIS: [
                r"update\s+(?:the\s+)?analysis",
                r"re-?run\s+(?:the\s+)?analysis",
                r"refresh\s+(?:the\s+)?(?:data|analysis)",
                r"get\s+latest\s+(?:data|info)",
            ],
            Intent.GET_RECOMMENDATION: [
                r"(?:should I|would you)\s+(?:buy|invest|sell)",
                r"(?:give me|what's your)\s+(?:recommendation|advice)",
                r"investment\s+advice",
                r"what\s+(?:should|do)\s+I\s+(?:do|invest)",
            ],
            Intent.CONFIRMATION: [
                r"yes(?:\s+please)?",
                r"sure",
                r"okay",
                r"correct",
                r"proceed",
                r"go ahead",
            ],
        }

    def get_or_create_context(self, session_id: str) -> ConversationContext:
        """Get existing context or create new one."""
        if session_id not in self.contexts:
            self.contexts[session_id] = ConversationContext(session_id=session_id)
        return self.contexts[session_id]

    def fix_transcription(self, text: str) -> str:
        """
        Apply common transcription error fixes.

        Args:
            text: Raw transcribed text

        Returns:
            Corrected text
        """
        corrected = text.lower()

        # Apply regex-based fixes
        for pattern, replacement in self.transcription_fixes.items():
            corrected = re.sub(pattern, replacement, corrected, flags=re.IGNORECASE)

        return corrected

    def recognize_intent(self, user_input: str, context: ConversationContext) -> Tuple[Intent, Dict[str, any]]:
        """
        Recognize user intent and extract entities.

        Args:
            user_input: User's input text
            context: Current conversation context

        Returns:
            Tuple of (Intent, entities dict)
        """
        # Fix common transcription errors first
        corrected_input = self.fix_transcription(user_input)
        user_input_lower = corrected_input.lower().strip()
        entities = {}

        # Check for confirmation if awaiting
        if context.awaiting_confirmation:
            for pattern in self.intent_patterns[Intent.CONFIRMATION]:
                if re.search(pattern, user_input_lower):
                    return Intent.CONFIRMATION, entities

        # Check each intent pattern
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                match = re.search(pattern, user_input_lower)
                if match:
                    # Extract tickers or company names
                    if intent == Intent.ANALYZE_STOCK:
                        ticker_or_name = match.group(1).strip()
                        entities['tickers'] = [ticker_or_name.upper()]
                        entities['analysis_type'] = 'single'
                    elif intent == Intent.LOOKUP_TICKER:
                        company_name = match.group(1).strip()
                        entities['company_name'] = company_name
                        entities['needs_lookup'] = True
                    elif intent == Intent.COMPARE_STOCKS:
                        ticker1 = match.group(1).strip().upper()
                        ticker2 = match.group(2).strip().upper() if len(match.groups()) >= 2 else None
                        if ticker2:
                            entities['tickers'] = [ticker1, ticker2]
                            entities['analysis_type'] = 'comparison'
                        else:
                            continue  # Skip this pattern if we didn't get 2 tickers

                    return intent, entities

        # If no pattern matched but we have context, might be a follow-up
        if context.current_tickers and any(word in user_input_lower for word in ['it', 'them', 'that', 'this']):
            return Intent.CLARIFICATION, {'tickers': context.current_tickers}

        return Intent.UNKNOWN, entities

    def extract_tickers(self, text: str) -> List[str]:
        """Extract stock tickers from text."""
        # Look for uppercase words that might be tickers (1-5 characters)
        potential_tickers = re.findall(r'\b[A-Z]{1,5}\b', text)

        # Filter out common words that aren't tickers
        common_words = {'I', 'A', 'THE', 'AND', 'OR', 'BUT', 'FOR', 'AT', 'BY', 'TO', 'IN', 'ON'}
        tickers = [t for t in potential_tickers if t not in common_words]

        return tickers

    def should_request_clarification(self, intent: Intent, entities: Dict[str, any]) -> bool:
        """Determine if clarification is needed."""
        if intent == Intent.UNKNOWN:
            return True

        if intent in [Intent.ANALYZE_STOCK, Intent.COMPARE_STOCKS]:
            if not entities.get('tickers'):
                return True

        return False

    def generate_clarification_request(self, intent: Intent, entities: Dict[str, any], context: ConversationContext) -> str:
        """Generate a clarification request."""
        if intent == Intent.UNKNOWN:
            if context.current_tickers:
                return f"I'm not sure what you want to do with {', '.join(context.current_tickers)}. Would you like me to analyze them?"
            else:
                return "I'm not sure I understand. You can ask me to analyze a stock, compare stocks, or show your portfolio."

        if intent == Intent.ANALYZE_STOCK and not entities.get('tickers'):
            return "Which stock would you like me to analyze?"

        if intent == Intent.COMPARE_STOCKS and not entities.get('tickers'):
            return "Which stocks would you like me to compare?"

        return "Could you please clarify what you'd like me to do?"

    def process_input(self, session_id: str, user_input: str, mode: str = "voice") -> Dict[str, any]:
        """
        Process user input and determine the appropriate action.

        Args:
            session_id: Unique session identifier
            user_input: User's input text
            mode: Interaction mode (voice, text, hybrid)

        Returns:
            Dict containing intent, entities, action, and response metadata
        """
        context = self.get_or_create_context(session_id)

        # Recognize intent and extract entities
        intent, entities = self.recognize_intent(user_input, context)

        # Check if clarification is needed
        needs_clarification = self.should_request_clarification(intent, entities)

        if needs_clarification:
            clarification = self.generate_clarification_request(intent, entities, context)
            return {
                'intent': intent,
                'entities': entities,
                'action': 'request_clarification',
                'response': clarification,
                'needs_user_input': True
            }

        # Prepare action based on intent
        action_map = {
            Intent.ANALYZE_STOCK: 'analyze_single',
            Intent.COMPARE_STOCKS: 'analyze_comparison',
            Intent.SHOW_PORTFOLIO: 'show_portfolio',
            Intent.UPDATE_ANALYSIS: 'update_analysis',
            Intent.GET_RECOMMENDATION: 'get_recommendation',
            Intent.CONFIRMATION: 'execute_pending_action',
        }

        action = action_map.get(intent, 'unknown')

        # Create conversation turn
        turn = ConversationTurn(
            timestamp=datetime.now(),
            user_input=user_input,
            intent=intent,
            entities=entities,
            response="",  # Will be filled after action execution
            mode=mode
        )
        context.add_turn(turn)

        return {
            'intent': intent,
            'entities': entities,
            'action': action,
            'context': context,
            'needs_user_input': False
        }

    def format_response_for_voice(self, response: str) -> str:
        """
        Format response text for better voice delivery.
        - Shorter sentences
        - Remove complex formatting
        - Add natural pauses
        """
        # Remove markdown formatting
        response = re.sub(r'\*\*([^*]+)\*\*', r'\1', response)  # Bold
        response = re.sub(r'\*([^*]+)\*', r'\1', response)      # Italic
        response = re.sub(r'`([^`]+)`', r'\1', response)        # Code

        # Break long sentences
        sentences = response.split('. ')
        formatted_sentences = []

        for sentence in sentences:
            # Add pause after numbers and lists
            sentence = re.sub(r'(\d+)', r'\1,', sentence)
            formatted_sentences.append(sentence)

        return '. '.join(formatted_sentences)

    def reset_session(self, session_id: str):
        """Reset a conversation session."""
        if session_id in self.contexts:
            del self.contexts[session_id]


# Example usage
if __name__ == "__main__":
    manager = ConversationManager()

    # Test conversation flow
    session_id = "test-session-1"

    # Turn 1: Analyze Apple
    result = manager.process_input(session_id, "Analyze Apple stock")
    print(f"Intent: {result['intent']}, Action: {result['action']}")
    print(f"Entities: {result['entities']}\n")

    # Turn 2: Compare stocks
    result = manager.process_input(session_id, "Compare AAPL and MSFT")
    print(f"Intent: {result['intent']}, Action: {result['action']}")
    print(f"Entities: {result['entities']}\n")

    # Turn 3: Ambiguous request
    result = manager.process_input(session_id, "What about Google?")
    print(f"Intent: {result['intent']}, Action: {result['action']}")
    print(f"Needs clarification: {result['needs_user_input']}\n")
