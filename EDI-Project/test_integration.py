#!/usr/bin/env python3
"""
Frontend-Backend Integration Test
Tests the connection between React frontend and FastAPI backend
"""

import requests
import json
from datetime import datetime
import time

def test_backend_health():
    """Test backend health endpoint"""
    print("🏥 Testing Backend Health")
    print("="*40)
    
    try:
        response = requests.get('http://localhost:8001/health')
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Backend Status: {data['status']}")
            print(f"🤖 Model Loaded: {data['model_loaded']}")
            print(f"📊 Model Type: {data.get('model_type', 'N/A')}")
            print(f"📈 Accuracy: {data.get('accuracy', 'N/A')}")
            return True
        else:
            print(f"❌ Backend Error: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Backend Connection Error: {e}")
        return False

def test_ml_prediction():
    """Test ML prediction endpoint"""
    print("\n🔮 Testing ML Prediction")
    print("="*40)
    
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
        "timestamp": datetime.now().isoformat(),
        "fine_amount": 150.0
    }
    
    try:
        response = requests.post(
            'http://localhost:8001/predict',
            json=test_data,
            headers={'Content-Type': 'application/json'}
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Prediction Success: {data['success']}")
            print(f"🎯 Risk Level: {data['risk_level']}")
            print(f"📊 Confidence: {data['confidence']:.4f}")
            print(f"📈 Probabilities:")
            for risk, prob in data['probabilities'].items():
                print(f"   {risk}: {prob:.2%}")
            return True
        else:
            print(f"❌ Prediction Error: {response.status_code}")
            print(f"Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Prediction Request Error: {e}")
        return False

def test_sample_prediction():
    """Test sample prediction endpoint"""
    print("\n🎲 Testing Sample Prediction")
    print("="*40)
    
    try:
        response = requests.get('http://localhost:8001/predict/sample')
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Sample Success: {data['success']}")
            print(f"🎯 Risk Level: {data['risk_level']}")
            print(f"📊 Confidence: {data['confidence']:.4f}")
            return True
        else:
            print(f"❌ Sample Error: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Sample Request Error: {e}")
        return False

def test_batch_prediction():
    """Test batch prediction endpoint"""
    print("\n📦 Testing Batch Prediction")
    print("="*40)
    
    batch_data = {
        "predictions": [
            {
                "vehicle_count": 30,
                "vehicle_type": "car",
                "location": "downtown",
                "speed_limit": 35,
                "actual_speed": 45,
                "violation_type": "speeding",
                "weather": "clear",
                "road_condition": "good",
                "traffic_density": "medium",
                "fine_amount": 150.0
            },
            {
                "vehicle_count": 20,
                "vehicle_type": "truck",
                "location": "highway",
                "speed_limit": 55,
                "actual_speed": 75,
                "violation_type": "speeding",
                "weather": "rainy",
                "road_condition": "poor",
                "traffic_density": "high",
                "fine_amount": 300.0
            }
        ]
    }
    
    try:
        response = requests.post(
            'http://localhost:8001/predict/batch',
            json=batch_data,
            headers={'Content-Type': 'application/json'}
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Batch Success: {data['success']}")
            print(f"📊 Total Predictions: {data['total_predictions']}")
            print(f"⏱️ Processing Time: {data['processing_time']:.4f}s")
            print(f"📋 Results:")
            for i, result in enumerate(data['results'], 1):
                print(f"   Prediction {i}: {result['risk_level']} ({result['confidence']:.2f})")
            return True
        else:
            print(f"❌ Batch Error: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Batch Request Error: {e}")
        return False

def test_frontend_access():
    """Test if frontend is accessible"""
    print("\n🌐 Testing Frontend Access")
    print("="*40)
    
    try:
        response = requests.get('http://localhost:3000', timeout=5)
        if response.status_code == 200:
            print("✅ Frontend is accessible at http://localhost:3000")
            print("🌐 Browser Preview: http://127.0.0.1:50566")
            return True
        else:
            print(f"❌ Frontend Error: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Frontend Connection Error: {e}")
        return False

def main():
    """Run all integration tests"""
    print("🚦 Frontend-Backend Integration Test Suite")
    print("="*50)
    print("Testing React Frontend + FastAPI Backend Integration")
    print("="*50)
    
    # Test backend services
    tests = [
        ("Backend Health", test_backend_health),
        ("Sample Prediction", test_sample_prediction),
        ("ML Prediction", test_ml_prediction),
        ("Batch Prediction", test_batch_prediction),
        ("Frontend Access", test_frontend_access),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
            results.append((test_name, False))
        
        # Small delay between tests
        time.sleep(1)
    
    # Summary
    print("\n" + "="*50)
    print("📊 INTEGRATION TEST SUMMARY")
    print("="*50)
    
    passed = 0
    total = len(results)
    
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
        if success:
            passed += 1
    
    print(f"\n📈 Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All integration tests passed!")
        print("🚀 Frontend-Backend integration is working correctly!")
        print("\n📋 Access Points:")
        print("   • Frontend Dashboard: http://localhost:3000")
        print("   • Backend API: http://localhost:8001")
        print("   • API Docs: http://localhost:8001/docs")
        print("   • Browser Preview: http://127.0.0.1:50566")
    else:
        print("⚠️ Some integration tests failed.")
        print("🔧 Please check the services and try again.")
    
    return passed == total

if __name__ == "__main__":
    main()
