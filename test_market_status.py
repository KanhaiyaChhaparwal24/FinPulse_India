#!/usr/bin/env python3
"""
Test script for FinPulse India Market Status API
"""

import asyncio
import json
from datetime import datetime
import sys
import os

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from backend.services.market_data import MarketDataService


async def test_market_status():
    """Test the market status functionality"""
    print("🔍 Testing FinPulse India Market Status API...")
    print("=" * 50)
    
    # Initialize the market data service
    market_service = MarketDataService()
    
    try:
        # Test market status
        print("\n📊 Testing Market Status...")
        status = await market_service.get_market_status()
        
        print("✅ Market Status Response:")
        print(f"   Status: {status['marketState']['last']}")
        print(f"   Session: {status['marketState']['session']}")
        print(f"   Current Time: {status['marketState']['currentTime']}")
        print(f"   Next Open: {status['marketState']['nextOpen']}")
        
        # Test NIFTY data
        if 'indices' in status and 'nifty' in status['indices']:
            nifty = status['indices']['nifty']
            print(f"\n📈 NIFTY 50:")
            print(f"   Price: ₹{nifty['lastPrice']:,.2f}")
            print(f"   Change: {nifty['change']:+.2f} ({nifty['pChange']:+.2f}%)")
        
        # Test SENSEX data
        if 'indices' in status and 'sensex' in status['indices']:
            sensex = status['indices']['sensex']
            print(f"\n📈 SENSEX:")
            print(f"   Price: ₹{sensex['lastPrice']:,.2f}")
            print(f"   Change: {sensex['change']:+.2f} ({sensex['pChange']:+.2f}%)")
        
        print(f"\n🕐 Last Updated: {status.get('lastUpdated', 'N/A')}")
        
    except Exception as e:
        print(f"❌ Error testing market status: {e}")
        return False
    
    try:
        # Test major indices
        print("\n📊 Testing Major Indices...")
        indices = await market_service.get_major_indices()
        
        print("✅ Major Indices Response:")
        for index in indices[:2]:  # Show first 2
            print(f"   {index['name']}: ₹{index['lastPrice']:,.2f} ({index['pChange']:+.2f}%)")
            
    except Exception as e:
        print(f"❌ Error testing indices: {e}")
        return False
    
    try:
        # Test market summary
        print("\n📊 Testing Market Summary...")
        summary = await market_service.get_market_summary()
        
        print("✅ Market Summary Response:")
        print(f"   Data Source: {summary.get('data_source', 'N/A')}")
        print(f"   Labels: {summary.get('labels', [])}")
        print(f"   Values (sample): {summary.get('values', [])[:3]}...")  # Show first 3 values
        
    except Exception as e:
        print(f"❌ Error testing market summary: {e}")
        return False
    
    print("\n" + "=" * 50)
    print("✅ All tests completed successfully!")
    print("\n🚀 Ready to start FinPulse India with real-time data!")
    return True


async def main():
    """Main test function"""
    print(f"🕒 Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Run the tests
    success = await test_market_status()
    
    if success:
        print("\n✨ Market data integration is working perfectly!")
        print("   You can now run 'start_finpulse.ps1' or 'start_finpulse.bat'")
    else:
        print("\n⚠️  Some tests failed. Check your internet connection and try again.")
    
    print(f"\n🕒 Test completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")


if __name__ == "__main__":
    asyncio.run(main())
