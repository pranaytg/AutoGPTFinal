#!/usr/bin/env python3
"""
Simple test to verify date handling in estimated flights
"""
import asyncio
import os
from dotenv import load_dotenv
from agent.tools import _generate_estimated_flight_data

# Load environment variables
load_dotenv()

def test_estimated_flight_dates():
    """Test that estimated flights use the correct date"""
    
    print("🗓️ Testing Estimated Flight Date Handling")
    print("=" * 50)
    
    # Test with specific dates
    test_cases = [
        ("DEL", "BOM", "2025-07-23"),
        ("DEL", "BOM", "2025-07-25"), 
        ("DEL", "BOM", "2025-08-01"),
    ]
    
    for origin, dest, date_str in test_cases:
        print(f"\n🔍 Testing: {origin} → {dest} on {date_str}")
        print("-" * 40)
        
        try:
            result = _generate_estimated_flight_data(origin, dest, date_str)
            
            # Check if the result contains the expected date
            if "07/23/2025" in result and date_str == "2025-07-23":
                print("✅ Correct date found in estimated flights")
            elif "07/25/2025" in result and date_str == "2025-07-25":
                print("✅ Correct date found in estimated flights")
            elif "08/01/2025" in result and date_str == "2025-08-01":
                print("✅ Correct date found in estimated flights")
            else:
                print("❌ Date may not be correctly handled")
            
            # Show a sample of the result
            lines = result.split('\n')
            for line in lines[:8]:  # Show first 8 lines
                print(line)
            
        except Exception as e:
            print(f"❌ Error: {e}")
        
        print("\n" + "="*50)

if __name__ == "__main__":
    test_estimated_flight_dates()
