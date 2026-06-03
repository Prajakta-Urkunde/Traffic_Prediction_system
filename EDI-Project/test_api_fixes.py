#!/usr/bin/env python3
"""
API Fix Verification Test
Tests that the API service fixes are working correctly
"""

import requests
import json

def test_api_endpoints():
    """Test the API endpoints that were causing errors"""
    print("🔧 Testing API Endpoints After Fixes")
    print("="*50)
    
    endpoints = [
        "/api/v1/traffic",
        "/api/v1/predictions", 
        "/api/v1/heatmap",
        "/api/v1/intersections",
        "/health"
    ]
    
    results = []
    
    for endpoint in endpoints:
        try:
            response = requests.get(f'http://localhost:8001{endpoint}')
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ {endpoint}: Working correctly")
                
                # Check data structure
                if endpoint == "/api/v1/traffic":
                    intersections = data.get('intersections', [])
                    print(f"   - Found {len(intersections)} intersections")
                    if intersections:
                        print(f"   - Sample intersection: {intersections[0].get('intersection', 'Unknown')}")
                
                elif endpoint == "/api/v1/predictions":
                    predictions = data.get('predictions', {})
                    high_risk = predictions.get('high_risk_intersections', [])
                    medium_risk = predictions.get('medium_risk_intersections', [])
                    print(f"   - Found {len(high_risk)} high-risk and {len(medium_risk)} medium-risk predictions")
                
                results.append((endpoint, True, None))
                
            else:
                print(f"❌ {endpoint}: Status {response.status_code}")
                results.append((endpoint, False, response.status_code))
                
        except Exception as e:
            print(f"❌ {endpoint}: Error - {e}")
            results.append((endpoint, False, str(e)))
    
    return results

def test_ml_prediction():
    """Test ML prediction endpoint"""
    print("\n🤖 Testing ML Prediction")
    print("="*30)
    
    test_data = {
        "vehicle_count": 50,
        "vehicle_type": "car",
        "location": "downtown",
        "speed_limit": 35,
        "actual_speed": 45,
        "violation_type": "speeding",
        "weather": "clear",
        "road_condition": "good",
        "traffic_density": "medium",
        "fine_amount": 150.0
    }
    
    try:
        response = requests.post(
            'http://localhost:8001/predict',
            json=test_data,
            headers={'Content-Type': 'application/json'}
        )
        
        if response.status_code == 200:
            prediction = response.json()
            print("✅ ML Prediction working")
            print(f"   - Risk Level: {prediction.get('risk_level', 'Unknown')}")
            print(f"   - Confidence: {prediction.get('confidence', 0):.4f}")
            return True
        else:
            print(f"❌ ML Prediction failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ ML Prediction error: {e}")
        return False

def main():
    """Run the API fix verification test"""
    print("🚀 API Fix Verification Test")
    print("="*40)
    print("Testing that API service fixes resolved the errors")
    print("="*40)
    
    # Test API endpoints
    api_results = test_api_endpoints()
    
    # Test ML prediction
    ml_ok = test_ml_prediction()
    
    # Summary
    print("\n" + "="*40)
    print("📊 VERIFICATION RESULTS")
    print("="*40)
    
    passed = sum(1 for _, success, _ in api_results if success)
    total = len(api_results)
    
    print(f"\n🔧 API Endpoints: {passed}/{total} working")
    
    for endpoint, success, error in api_results:
        status = "✅" if success else "❌"
        print(f"   {status} {endpoint}")
        if not success and error:
            print(f"      Error: {error}")
    
    print(f"\n🤖 ML Prediction: {'✅ Working' if ml_ok else '❌ Failed'}")
    
    overall_success = ml_ok and passed == total
    
    if overall_success:
        print("\n🎉 All API fixes are working correctly!")
        print("✅ Frontend should now load without errors")
        print("🚀 Dashboard is ready for use")
    else:
        print("\n⚠️  Some issues still exist")
        print("🔧 Check the backend logs for more details")
    
    print("\n📋 Access Points:")
    print("   • Frontend: http://localhost:3000")
    print("   • Backend: http://localhost:8001")
    print("   • API Docs: http://localhost:8001/docs")

if __name__ == "__main__":
    main()
