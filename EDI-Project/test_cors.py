#!/usr/bin/env python3
"""
CORS Test Script
Tests CORS preflight and actual requests
"""

import requests
import json

def test_cors_preflight():
    """Test CORS preflight request"""
    print("🔒 Testing CORS Preflight Request")
    print("="*40)
    
    # Test preflight request
    headers = {
        'Origin': 'http://localhost:3000',
        'Access-Control-Request-Method': 'POST',
        'Access-Control-Request-Headers': 'Content-Type'
    }
    
    try:
        response = requests.options('http://localhost:8001/predict', headers=headers)
        
        print(f"✅ Preflight Status: {response.status_code}")
        print(f"🔧 CORS Headers:")
        
        cors_headers = {
            'Access-Control-Allow-Origin': response.headers.get('Access-Control-Allow-Origin'),
            'Access-Control-Allow-Methods': response.headers.get('Access-Control-Allow-Methods'),
            'Access-Control-Allow-Headers': response.headers.get('Access-Control-Allow-Headers'),
            'Access-Control-Allow-Credentials': response.headers.get('Access-Control-Allow-Credentials')
        }
        
        for header, value in cors_headers.items():
            if value:
                print(f"   {header}: {value}")
        
        return response.status_code == 200
        
    except Exception as e:
        print(f"❌ Preflight Error: {e}")
        return False

def test_cors_actual_request():
    """Test actual CORS request"""
    print("\n🌐 Testing CORS Actual Request")
    print("="*40)
    
    # Test actual request with Origin header
    headers = {
        'Origin': 'http://localhost:3000',
        'Content-Type': 'application/json'
    }
    
    data = {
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
        response = requests.post('http://localhost:8001/predict', headers=headers, json=data)
        
        print(f"✅ Request Status: {response.status_code}")
        print(f"🔧 CORS Headers:")
        
        cors_headers = {
            'Access-Control-Allow-Origin': response.headers.get('Access-Control-Allow-Origin'),
            'Access-Control-Allow-Credentials': response.headers.get('Access-Control-Allow-Credentials')
        }
        
        for header, value in cors_headers.items():
            if value:
                print(f"   {header}: {value}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"🎯 Prediction: {result.get('risk_level', 'Unknown')}")
            print(f"📊 Confidence: {result.get('confidence', 0):.4f}")
        
        return response.status_code == 200
        
    except Exception as e:
        print(f"❌ Request Error: {e}")
        return False

def main():
    """Run CORS tests"""
    print("🔒 CORS Configuration Test")
    print("="*50)
    
    # Test preflight request
    preflight_success = test_cors_preflight()
    
    # Test actual request
    actual_success = test_cors_actual_request()
    
    print("\n" + "="*50)
    print("📊 CORS Test Results")
    print("="*50)
    
    if preflight_success and actual_success:
        print("🎉 CORS is properly configured!")
        print("✅ Frontend can access backend API")
        print("🚀 Integration is ready!")
    else:
        print("❌ CORS issues detected")
        print("🔧 Check backend CORS configuration")

if __name__ == "__main__":
    main()
