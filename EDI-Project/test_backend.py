#!/usr/bin/env python3
"""
FastAPI Backend Client Test Script
Tests the traffic violation prediction API endpoints
"""

import requests
import json
from datetime import datetime
import time

# API configuration
BASE_URL = "http://localhost:8001"
API_BASE = f"{BASE_URL}/api"

def test_health_endpoint():
    """Test the health endpoint"""
    print("🏥 Testing Health Endpoint")
    print("="*40)
    
    try:
        response = requests.get(f"{BASE_URL}/health")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Status: {data['status']}")
            print(f"🤖 Model Loaded: {data['model_loaded']}")
            print(f"📊 Model Type: {data.get('model_type', 'N/A')}")
            print(f"📈 Accuracy: {data.get('accuracy', 'N/A')}")
            print(f"🚀 Version: {data['version']}")
            return True
        else:
            print(f"❌ Error: {response.status_code} - {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection Error: Backend server not running")
        print("💡 Please start the backend with: python fastapi_backend.py")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_model_info():
    """Test the model info endpoint"""
    print("\n📋 Testing Model Info Endpoint")
    print("="*40)
    
    try:
        response = requests.get(f"{BASE_URL}/model/info")
        
        if response.status_code == 200:
            data = response.json()
            print(f"🤖 Model Name: {data['model_name']}")
            print(f"📊 Model Type: {data['model_type']}")
            print(f"📈 Accuracy: {data['accuracy']:.4f}")
            print(f"📊 Training Samples: {data['training_samples']}")
            print(f"🔢 Features Count: {data['features_count']}")
            print(f"🎯 Target Classes: {data['target_classes']}")
            print(f"📋 Target Column: {data['target_column']}")
            return True
        else:
            print(f"❌ Error: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_single_prediction():
    """Test single prediction endpoint"""
    print("\n🔮 Testing Single Prediction")
    print("="*40)
    
    # Test data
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
            f"{BASE_URL}/predict",
            json=test_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Success: {data['success']}")
            print(f"🎯 Prediction: {data['prediction']}")
            print(f"🚦 Risk Level: {data['risk_level']}")
            print(f"📊 Confidence: {data['confidence']:.4f}")
            print(f"📈 Probabilities:")
            for risk, prob in data['probabilities'].items():
                print(f"   {risk}: {prob:.2%}")
            print(f"🕐 Timestamp: {data['timestamp']}")
            print(f"🤖 Model Info:")
            model_info = data['model_info']
            print(f"   Type: {model_info['model_type']}")
            print(f"   Accuracy: {model_info['accuracy']:.4f}")
            print(f"   Features: {model_info['features_used']}")
            return True
        else:
            print(f"❌ Error: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_batch_prediction():
    """Test batch prediction endpoint"""
    print("\n📦 Testing Batch Prediction")
    print("="*40)
    
    # Test data for multiple predictions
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
            },
            {
                "vehicle_count": 10,
                "vehicle_type": "motorcycle",
                "location": "residential",
                "speed_limit": 25,
                "actual_speed": 30,
                "violation_type": "red_light",
                "weather": "cloudy",
                "road_condition": "fair",
                "traffic_density": "low",
                "fine_amount": 200.0
            }
        ]
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/predict/batch",
            json=batch_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Success: {data['success']}")
            print(f"📊 Total Predictions: {data['total_predictions']}")
            print(f"⏱️ Processing Time: {data['processing_time']:.4f}s")
            
            print(f"\n📋 Results:")
            for i, result in enumerate(data['results'], 1):
                print(f"\n   Prediction {i}:")
                print(f"   🎯 Risk Level: {result['risk_level']}")
                print(f"   📊 Confidence: {result['confidence']:.4f}")
                print(f"   ✅ Success: {result['success']}")
            
            return True
        else:
            print(f"❌ Error: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_sample_prediction():
    """Test sample prediction endpoint"""
    print("\n🎲 Testing Sample Prediction")
    print("="*40)
    
    try:
        response = requests.get(f"{BASE_URL}/predict/sample")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Success: {data['success']}")
            print(f"🎯 Prediction: {data['prediction']}")
            print(f"🚦 Risk Level: {data['risk_level']}")
            print(f"📊 Confidence: {data['confidence']:.4f}")
            print(f"📈 Probabilities:")
            for risk, prob in data['probabilities'].items():
                print(f"   {risk}: {prob:.2%}")
            return True
        else:
            print(f"❌ Error: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_root_endpoint():
    """Test the root endpoint"""
    print("\n🏠 Testing Root Endpoint")
    print("="*40)
    
    try:
        response = requests.get(BASE_URL)
        
        if response.status_code == 200:
            data = response.json()
            print(f"📖 API: {data['message']}")
            print(f"🚀 Version: {data['version']}")
            print(f"🤖 Model Loaded: {data['model_loaded']}")
            print(f"📋 Available Endpoints:")
            for name, path in data['endpoints'].items():
                print(f"   {name}: {path}")
            return True
        else:
            print(f"❌ Error: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    """Main function to run all tests"""
    print("🚦 FastAPI Backend Test Suite")
    print("="*50)
    print(f"🌐 Testing API at: {BASE_URL}")
    print(f"📖 Documentation: {BASE_URL}/docs")
    print(f"🔍 ReDoc: {BASE_URL}/redoc")
    print("="*50)
    
    # Run all tests
    tests = [
        ("Health Check", test_health_endpoint),
        ("Root Endpoint", test_root_endpoint),
        ("Model Info", test_model_info),
        ("Sample Prediction", test_sample_prediction),
        ("Single Prediction", test_single_prediction),
        ("Batch Prediction", test_batch_prediction),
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
        time.sleep(0.5)
    
    # Summary
    print("\n" + "="*50)
    print("📊 TEST SUMMARY")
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
        print("🎉 All tests passed! Backend is working correctly!")
    else:
        print("⚠️ Some tests failed. Please check the backend server.")
    
    print(f"\n🚀 API Documentation: {BASE_URL}/docs")
    print(f"🔍 ReDoc: {BASE_URL}/redoc")

if __name__ == "__main__":
    main()
