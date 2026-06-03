#!/usr/bin/env python3
"""
Dynamic Dashboard Test Script
Tests all the dynamic features of the updated dashboard
"""

import requests
import json
from datetime import datetime
import time

def test_api_endpoints():
    """Test all API endpoints used by the dashboard"""
    print("🔧 Testing API Endpoints")
    print("="*50)
    
    endpoints = [
        ("/api/v1/traffic", "Traffic Data"),
        ("/api/v1/predictions", "Predictions Data"),
        ("/api/v1/heatmap", "Heatmap Data"),
        ("/api/v1/intersections", "Intersections Data"),
        ("/health", "Health Check"),
        ("/predict/sample", "Sample Prediction"),
    ]
    
    results = []
    
    for endpoint, name in endpoints:
        try:
            response = requests.get(f'http://localhost:8001{endpoint}')
            status = "✅ PASS" if response.status_code == 200 else f"❌ FAIL ({response.status_code})"
            print(f"{status} {name}: {endpoint}")
            
            if response.status_code == 200:
                data = response.json()
                results.append((name, endpoint, True, data))
            else:
                results.append((name, endpoint, False, None))
                
        except Exception as e:
            print(f"❌ ERROR {name}: {endpoint} - {e}")
            results.append((name, endpoint, False, None))
    
    return results

def test_data_freshness():
    """Test if data is fresh and updating"""
    print("\n🕐 Testing Data Freshness")
    print("="*50)
    
    try:
        # Get initial data
        response1 = requests.get('http://localhost:8001/api/v1/traffic')
        data1 = response1.json()
        timestamp1 = data1.get('timestamp', '')
        
        print(f"✅ Initial timestamp: {timestamp1}")
        
        # Wait a moment and get data again
        time.sleep(2)
        
        response2 = requests.get('http://localhost:8001/api/v1/traffic')
        data2 = response2.json()
        timestamp2 = data2.get('timestamp', '')
        
        print(f"✅ Updated timestamp: {timestamp2}")
        
        # Check if timestamps are different
        if timestamp1 != timestamp2:
            print("✅ Data is updating correctly")
            return True
        else:
            print("⚠️  Data may not be updating (timestamps same)")
            return False
            
    except Exception as e:
        print(f"❌ Error testing data freshness: {e}")
        return False

def test_ml_integration():
    """Test ML prediction integration"""
    print("\n🤖 Testing ML Integration")
    print("="*50)
    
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
            print("✅ ML Prediction API working")
            print(f"   Risk Level: {prediction.get('risk_level', 'Unknown')}")
            print(f"   Confidence: {prediction.get('confidence', 0):.4f}")
            print(f"   Success: {prediction.get('success', False)}")
            return True
        else:
            print(f"❌ ML Prediction API failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error testing ML integration: {e}")
        return False

def test_dashboard_features():
    """Test specific dashboard features"""
    print("\n📊 Testing Dashboard Features")
    print("="*50)
    
    features = []
    
    # Test traffic data for metrics
    try:
        response = requests.get('http://localhost:8001/api/v1/traffic')
        traffic_data = response.json()
        intersections = traffic_data.get('intersections', [])
        
        total_vehicles = sum(i.get('vehicle_count', 0) for i in intersections)
        high_risk = sum(1 for i in intersections if i.get('violation_probability', 0) > 0.7)
        
        print(f"✅ Vehicle Metrics: {total_vehicles} total, {high_risk} high-risk")
        features.append(("Vehicle Metrics", True))
        
    except Exception as e:
        print(f"❌ Vehicle Metrics Error: {e}")
        features.append(("Vehicle Metrics", False))
    
    # Test predictions for alerts
    try:
        response = requests.get('http://localhost:8001/api/v1/predictions')
        predictions_data = response.json()
        
        high_risk_predictions = predictions_data.get('predictions', {}).get('high_risk_intersections', [])
        medium_risk_predictions = predictions_data.get('predictions', {}).get('medium_risk_intersections', [])
        
        print(f"✅ Prediction Alerts: {len(high_risk_predictions)} high-risk, {len(medium_risk_predictions)} medium-risk")
        features.append(("Prediction Alerts", True))
        
    except Exception as e:
        print(f"❌ Prediction Alerts Error: {e}")
        features.append(("Prediction Alerts", False))
    
    # Test heatmap for map data
    try:
        response = requests.get('http://localhost:8001/api/v1/heatmap')
        heatmap_data = response.json()
        
        zones = heatmap_data.get('zones', [])
        high_intensity_zones = [z for z in zones if z.get('intensity', 0) > 0.7]
        
        print(f"✅ Heatmap Zones: {len(zones)} total, {len(high_intensity_zones)} high-intensity")
        features.append(("Heatmap Data", True))
        
    except Exception as e:
        print(f"❌ Heatmap Data Error: {e}")
        features.append(("Heatmap Data", False))
    
    return features

def main():
    """Run all dynamic dashboard tests"""
    print("🚀 Dynamic Dashboard Test Suite")
    print("="*60)
    print("Testing all dynamic features of the updated dashboard")
    print("="*60)
    
    # Test API endpoints
    api_results = test_api_endpoints()
    
    # Test data freshness
    freshness_ok = test_data_freshness()
    
    # Test ML integration
    ml_ok = test_ml_integration()
    
    # Test dashboard features
    feature_results = test_dashboard_features()
    
    # Summary
    print("\n" + "="*60)
    print("📊 TEST SUMMARY")
    print("="*60)
    
    # API Results
    print("\n🔧 API Endpoints:")
    api_passed = sum(1 for _, _, success, _ in api_results if success)
    api_total = len(api_results)
    for name, endpoint, success, _ in api_results:
        status = "✅" if success else "❌"
        print(f"   {status} {name}")
    
    print(f"\n   API Success Rate: {api_passed}/{api_total} ({(api_passed/api_total)*100:.0f}%)")
    
    # Feature Results
    print("\n📱 Dashboard Features:")
    feature_passed = sum(1 for _, success in feature_results if success)
    feature_total = len(feature_results)
    for name, success in feature_results:
        status = "✅" if success else "❌"
        print(f"   {status} {name}")
    
    print(f"\n   Feature Success Rate: {feature_passed}/{feature_total} ({(feature_passed/feature_total)*100:.0f}%)")
    
    # ML Integration
    print(f"\n🤖 ML Integration: {'✅ Working' if ml_ok else '❌ Failed'}")
    
    # Data Freshness
    print(f"🕐 Data Freshness: {'✅ Updating' if freshness_ok else '❌ Static'}")
    
    # Overall Result
    total_tests = api_total + feature_total + 2  # +2 for ML and freshness
    total_passed = api_passed + feature_passed + (1 if ml_ok else 0) + (1 if freshness_ok else 0)
    overall_success_rate = (total_passed / total_tests) * 100
    
    print(f"\n🎯 OVERALL SUCCESS RATE: {total_passed}/{total_tests} ({overall_success_rate:.0f}%)")
    
    if overall_success_rate >= 80:
        print("🎉 Dynamic Dashboard is working excellently!")
        print("✅ All major features are functional")
        print("🚀 Ready for production use")
    elif overall_success_rate >= 60:
        print("⚠️  Dynamic Dashboard is mostly working")
        print("🔧 Some features may need attention")
    else:
        print("❌ Dynamic Dashboard has significant issues")
        print("🛠️  Major debugging required")
    
    print("\n📋 Access Points:")
    print("   • Frontend Dashboard: http://localhost:3000")
    print("   • Browser Preview: http://127.0.0.1:50566")
    print("   • Backend API: http://localhost:8001")
    print("   • API Documentation: http://localhost:8001/docs")

if __name__ == "__main__":
    main()
