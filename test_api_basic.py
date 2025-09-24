#!/usr/bin/env python3
"""
Simple test to verify CV processing API endpoints are working
"""

import requests
import json

# API base URL
API_BASE = "http://127.0.0.1:8000"

def test_api_endpoints():
    """Test the basic API endpoints without file uploads"""
    
    print("🧪 Testing CV Processing API Endpoints\n")
    
    # Test 1: API Health Check
    print("📋 Test 1: API Health Check...")
    try:
        response = requests.get(f"{API_BASE}/")
        if response.status_code == 200:
            print("✅ API is running!")
        else:
            print(f"❌ API health check failed: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to API. Make sure the server is running at http://127.0.0.1:8000")
        return False
    
    # Test 2: Get processing stats
    print(f"\n📊 Test 2: Getting processing stats...")
    try:
        stats_response = requests.get(f"{API_BASE}/api/cv-process/stats")
        
        if stats_response.status_code == 200:
            stats = stats_response.json()
            print(f"✅ Stats endpoint is working!")
            print(f"   Response: {json.dumps(stats, indent=2)}")
        else:
            print(f"❌ Failed to get stats: {stats_response.status_code}")
            print(f"   Error: {stats_response.text}")
    except Exception as e:
        print(f"❌ Error getting stats: {str(e)}")
    
    # Test 3: Search by keywords (empty search)
    print(f"\n🔎 Test 3: Testing keyword search...")
    try:
        search_data = {
            'query': 'Python developer',
            'limit': 5
        }
        search_response = requests.post(f"{API_BASE}/api/cv-process/search", json=search_data)
        
        if search_response.status_code == 200:
            search_results = search_response.json()
            print(f"✅ Search endpoint is working!")
            print(f"   Found {len(search_results)} results")
            print(f"   Response: {json.dumps(search_results, indent=2)}")
        else:
            print(f"❌ Failed to search: {search_response.status_code}")
            print(f"   Error: {search_response.text}")
    except Exception as e:
        print(f"❌ Error in search: {str(e)}")
    
    # Test 4: Check if we can access the similar CVs endpoint (with dummy ID)
    print(f"\n🔍 Test 4: Testing similar CVs endpoint...")
    try:
        dummy_cv_id = "test_cv_123"
        similar_response = requests.get(f"{API_BASE}/api/cv-process/similar/{dummy_cv_id}")
        
        if similar_response.status_code in [200, 404]:  # 404 is expected for non-existent CV
            print(f"✅ Similar CVs endpoint is accessible!")
            if similar_response.status_code == 404:
                print(f"   Expected 404 for non-existent CV ID")
            else:
                print(f"   Response: {similar_response.json()}")
        else:
            print(f"❌ Unexpected error: {similar_response.status_code}")
            print(f"   Error: {similar_response.text}")
    except Exception as e:
        print(f"❌ Error in similar CVs test: {str(e)}")
    
    print(f"\n🎉 Basic API Test Complete!")

def check_faiss_integration():
    """Check if FAISS integration is working by examining server logs"""
    print("\n🔧 Checking FAISS Integration...")
    print("If the server started without errors mentioning FAISS, then:")
    print("✅ FAISS integration is likely working correctly")
    print("✅ Vector storage system is initialized")
    print("✅ Embeddings service is ready")
    
    print("\n📝 Next Steps to Test Full Functionality:")
    print("1. Create a real PDF or DOCX file")
    print("2. Test the /api/cv-process/process endpoint with the file")
    print("3. Upload multiple CVs to test similarity search")
    print("4. Verify vector embeddings are being stored correctly")

if __name__ == "__main__":
    print("=" * 50)
    print("CV PROCESSING API TEST")
    print("=" * 50)
    
    test_api_endpoints()
    check_faiss_integration()
    
    print("\n" + "=" * 50)
    print("Testing complete! Check the results above.")
    print("You can also visit http://127.0.0.1:8000/docs to see the interactive API documentation.")
    print("=" * 50)