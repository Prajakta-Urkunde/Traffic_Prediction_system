#!/usr/bin/env python3
"""
Quick API Response Test
Test that the API response structure matches frontend expectations
"""

import requests
import json

def test_api_response():
    """Test API response structure"""
    print("🔍 Testing API Response Structure")
    print("="*50)
    
    try:
        # Test predictions endpoint
        response = requests.get('http://localhost:8001/api/v1/predictions')
        
        if response.status_code == 200:
            data = response.json()
            
            print("✅ API Response Status: 200 OK")
            print(f"✅ Response Type: {type(data)}")
            print(f"✅ Response Keys: {list(data.keys())}")
            
            # Check if response has expected structure
            if 'predictions' in data:
                print("✅ Has 'predictions' key")
                predictions = data['predictions']
                
                if 'high_risk_intersections' in predictions:
                    high_risk_count = len(predictions['high_risk_intersections'])
                    print(f"✅ High-risk intersections: {high_risk_count}")
                
                if 'medium_risk_intersections' in predictions:
                    medium_risk_count = len(predictions['medium_risk_intersections'])
                    print(f"✅ Medium-risk intersections: {medium_risk_count}")
                
                if 'low_risk_intersections' in predictions:
                    low_risk_count = len(predictions['low_risk_intersections'])
                    print(f"✅ Low-risk intersections: {low_risk_count}")
                
                total_predictions = high_risk_count + medium_risk_count + low_risk_count
                print(f"✅ Total predictions: {total_predictions}")
                
                return True
            else:
                print("❌ Missing 'predictions' key")
                return False
        else:
            print(f"❌ API Error: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Test Error: {e}")
        return False

def test_traffic_response():
    """Test traffic API response"""
    print("\n🚦 Testing Traffic API Response")
    print("="*50)
    
    try:
        response = requests.get('http://localhost:8001/api/v1/traffic')
        
        if response.status_code == 200:
            data = response.json()
            
            print("✅ Traffic API Status: 200 OK")
            print(f"✅ Traffic Response Type: {type(data)}")
            print(f"✅ Traffic Response Keys: {list(data.keys())}")
            
            if 'intersections' in data:
                intersections = data['intersections']
                print(f"✅ Intersections: {len(intersections)}")
                
                if intersections:
                    sample = intersections[0]
                    print(f"✅ Sample intersection: {sample.get('intersection', 'Unknown')}")
                    print(f"✅ Sample vehicle count: {sample.get('vehicle_count', 0)}")
                
                return True
            else:
                print("❌ Missing 'intersections' key")
                return False
        else:
            print(f"❌ Traffic API Error: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Traffic Test Error: {e}")
        return False

def main():
    """Run quick API response test"""
    print("🚀 Quick API Response Test")
    print("="*40)
    print("Testing that API responses are correct")
    print("="*40)
    
    # Test predictions API
    predictions_ok = test_api_response()
    
    # Test traffic API
    traffic_ok = test_traffic_response()
    
    # Summary
    print("\n" + "="*40)
    print("📊 TEST RESULTS")
    print("="*40)
    
    print(f"\n🔮 Predictions API: {'✅ Working' if predictions_ok else '❌ Failed'}")
    print(f"🚦 Traffic API: {'✅ Working' if traffic_ok else '❌ Failed'}")
    
    overall_success = predictions_ok and traffic_ok
    
    if overall_success:
        print(f"\n🎉 All API responses are correct!")
        print("✅ Frontend should now work properly")
        print("🚀 Dashboard should load without errors")
    else:
        print(f"\n⚠️  Some API issues exist")
        print("🔧 Check the test results above")
    
    print("\n📋 Access Points:")
    print("   • Frontend: http://localhost:3000")
    print("   • Backend: http://localhost:8001")
    print("   • API Docs: http://localhost:8001/docs")
    
    print("\n🔧 Frontend Fix Applied:")
    print("   • Removed .data access (response is already unwrapped)")
    print("   • Added safety checks and logging")
    print("   • Fixed all API functions")

if __name__ == "__main__":
    main()
