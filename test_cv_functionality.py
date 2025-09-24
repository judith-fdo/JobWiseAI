#!/usr/bin/env python3
"""
Test script to verify CV processing and vector storage functionality
"""

import requests
import json
import os
from pathlib import Path

# API base URL
API_BASE = "http://127.0.0.1:8000"

def test_cv_processing():
    """Test the CV processing endpoints"""
    
    print("🧪 Testing CV Processing Functionality\n")
    
    # Create a sample CV content (simulating a PDF/DOCX file)
    sample_cv_content = """
    John Doe
    Software Developer
    
    Experience:
    - 3 years of Python development
    - React.js frontend development
    - Machine learning with TensorFlow
    - Database design with MongoDB
    
    Skills:
    Python, JavaScript, React, Node.js, MongoDB, SQL, Git, Docker, AWS
    
    Education:
    Bachelor of Science in Computer Science
    """
    
    # Create a temporary test file with PDF extension (simulating PDF)
    test_file_path = "temp_test_cv.pdf"
    with open(test_file_path, 'w', encoding='utf-8') as f:
        f.write(sample_cv_content)
    
    try:
        # Test 1: Process CV
        print("📄 Test 1: Processing CV...")
        
        with open(test_file_path, 'rb') as f:
            files = {'file': ('test_cv.pdf', f, 'application/pdf')}
            data = {
                'user_id': 'test_user_123',
                'metadata': json.dumps({'test': True})
            }
            
            response = requests.post(f"{API_BASE}/api/cv-process/process", files=files, data=data)
            
        if response.status_code == 200:
            result = response.json()
            cv_id = result.get('cv_id')
            print(f"✅ CV processed successfully!")
            print(f"   CV ID: {cv_id}")
            print(f"   Skills found: {result.get('skills', [])}")
            print(f"   Text length: {len(result.get('text', ''))}")
            
            # Test 2: Get processing stats
            print(f"\n📊 Test 2: Getting processing stats...")
            stats_response = requests.get(f"{API_BASE}/api/cv-process/stats")
            
            if stats_response.status_code == 200:
                stats = stats_response.json()
                print(f"✅ Stats retrieved successfully!")
                print(f"   Total CVs processed: {stats.get('total_cvs', 0)}")
                print(f"   Index dimension: {stats.get('index_dimension', 'N/A')}")
            else:
                print(f"❌ Failed to get stats: {stats_response.text}")
            
            # Test 3: Search similar CVs (if we have a CV ID)
            if cv_id:
                print(f"\n🔍 Test 3: Finding similar CVs...")
                similar_response = requests.get(f"{API_BASE}/api/cv-process/similar/{cv_id}")
                
                if similar_response.status_code == 200:
                    similar_cvs = similar_response.json()
                    print(f"✅ Similar CV search completed!")
                    print(f"   Found {len(similar_cvs)} similar CVs")
                else:
                    print(f"❌ Failed to find similar CVs: {similar_response.text}")
            
            # Test 4: Search by keywords
            print(f"\n🔎 Test 4: Searching by keywords...")
            search_data = {
                'query': 'Python developer machine learning',
                'limit': 5
            }
            search_response = requests.post(f"{API_BASE}/api/cv-process/search", json=search_data)
            
            if search_response.status_code == 200:
                search_results = search_response.json()
                print(f"✅ Keyword search completed!")
                print(f"   Found {len(search_results)} matching CVs")
            else:
                print(f"❌ Failed to search by keywords: {search_response.text}")
                
        else:
            print(f"❌ Failed to process CV: {response.status_code}")
            print(f"   Error: {response.text}")
    
    finally:
        # Clean up test file
        if os.path.exists(test_file_path):
            os.remove(test_file_path)
    
    print(f"\n🎉 CV Processing Test Complete!")

def test_api_health():
    """Test if the API is responding"""
    print("🏥 Testing API Health...\n")
    
    try:
        # Test the docs endpoint
        response = requests.get(f"{API_BASE}/docs")
        if response.status_code == 200:
            print("✅ API is running and accessible!")
        else:
            print(f"❌ API health check failed: {response.status_code}")
            
        # Test root endpoint
        root_response = requests.get(f"{API_BASE}/")
        if root_response.status_code == 200:
            print("✅ Root endpoint is working!")
        else:
            print(f"⚠️  Root endpoint returned: {root_response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to API. Make sure the server is running at http://127.0.0.1:8000")
        return False
    
    return True

if __name__ == "__main__":
    print("=" * 50)
    print("CV PROCESSING FUNCTIONALITY TEST")
    print("=" * 50)
    
    # First check if API is running
    if test_api_health():
        print("\n" + "=" * 50)
        test_cv_processing()
    
    print("\n" + "=" * 50)
    print("Testing complete! Check the results above.")
    print("=" * 50)