"""
Test script for hw2 integration into hw4 voice analyst
"""
import sys
sys.path.insert(0, 'src')

from database import FinancialDatabase
from data_collector import YahooFinanceCollector
from financial_analyzer import FinancialAnalyzer
from claude_integration import ClaudeAnalyst

def test_components():
    """Test that all hw2 components work properly"""
    print("Testing hw2 integration...")

    # Test 1: Database initialization
    print("\n1. Testing database initialization...")
    try:
        db = FinancialDatabase()
        print("✓ Database initialized successfully")
    except Exception as e:
        print(f"✗ Database failed: {e}")
        return False

    # Test 2: Data collector
    print("\n2. Testing data collector...")
    try:
        collector = YahooFinanceCollector()
        print("✓ Data collector initialized")

        # Try to get stock info for AAPL
        info = collector.get_stock_info("AAPL")
        print(f"✓ Successfully fetched info for {info.get('company_name', 'AAPL')}")
    except Exception as e:
        print(f"✗ Data collector failed: {e}")
        return False

    # Test 3: Financial analyzer
    print("\n3. Testing financial analyzer...")
    try:
        analyzer = FinancialAnalyzer()
        print("✓ Financial analyzer initialized")
    except Exception as e:
        print(f"✗ Analyzer failed: {e}")
        return False

    # Test 4: Claude integration
    print("\n4. Testing Claude integration...")
    try:
        claude = ClaudeAnalyst()
        print("✓ Claude integration initialized")
        print(f"  Using model: {claude.model}")
    except Exception as e:
        print(f"✗ Claude integration failed: {e}")
        return False

    print("\n" + "="*50)
    print("✓ All components initialized successfully!")
    print("="*50)

    # Test 5: Quick analysis test (optional, commented out to save time)
    print("\n5. Quick analysis test (collecting data for AAPL)...")
    try:
        # Get fundamental data
        fundamental = collector.get_fundamental_data("AAPL")
        print(f"✓ Got {len(fundamental)} quarters of fundamental data")

        # Get technical data
        technical = collector.get_daily_price_data("AAPL")
        print(f"✓ Got {len(technical)} days of technical data")

        # Get current price
        price = collector.get_current_price("AAPL")
        print(f"✓ Current AAPL price: ${price:.2f}")

        # Run analysis
        analysis = analyzer.analyze_stock("AAPL", fundamental, technical, price)
        print(f"✓ Analysis complete:")
        print(f"  - Revenue Growth: {analysis.get('revenue_growth_4q', 'N/A')}%")
        print(f"  - EBIT Margin: {analysis.get('avg_ebit_margin', 'N/A')}%")
        print(f"  - Ranking Score: {analysis.get('ranking_score', 'N/A')}/100")
        print(f"  - Recommendation: {analysis.get('recommendation', 'N/A')}")

    except Exception as e:
        print(f"✗ Analysis test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

    print("\n" + "="*50)
    print("✓ FULL INTEGRATION TEST PASSED!")
    print("="*50)
    print("\nReady to run: streamlit run src/app.py")

    return True

if __name__ == "__main__":
    success = test_components()
    sys.exit(0 if success else 1)
