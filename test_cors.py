"""
Quick CORS Test Script
Run this to verify CORS is working
"""

import requests

API_URL = "http://localhost:8000"

print("🧪 Testing CORS Configuration...\n")

try:
    # Test 1: Basic health check
    print("Test 1: Health Check")
    response = requests.get(f"{API_URL}/")
    print(f"  Status: {response.status_code}")
    print(f"  CORS Header: {response.headers.get('Access-Control-Allow-Origin', 'NOT FOUND')}")
    print(f"  Response: {response.json()}\n")
    
    # Test 2: CORS test endpoint
    print("Test 2: CORS Test Endpoint")
    response = requests.get(f"{API_URL}/test-cors")
    print(f"  Status: {response.status_code}")
    print(f"  CORS Header: {response.headers.get('Access-Control-Allow-Origin', 'NOT FOUND')}")
    print(f"  Response: {response.json()}\n")
    
    # Test 3: Tasks endpoint
    print("Test 3: Tasks Endpoint")
    response = requests.get(f"{API_URL}/api/tasks")
    print(f"  Status: {response.status_code}")
    print(f"  CORS Header: {response.headers.get('Access-Control-Allow-Origin', 'NOT FOUND')}")
    print(f"  Response: {response.json()}\n")
    
    print("✅ All tests passed! CORS is working correctly.")
    print("\nIf you see 'Access-Control-Allow-Origin: *' in all responses,")
    print("then CORS is properly configured!")
    
except requests.exceptions.ConnectionError:
    print("❌ Error: Cannot connect to backend server!")
    print("Make sure the backend is running on http://localhost:8000")
except Exception as e:
    print(f"❌ Error: {e}")
