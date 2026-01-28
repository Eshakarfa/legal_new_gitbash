#!/usr/bin/env python3
"""
Comprehensive test script for Legal Research Assistant
Tests all backend APIs and features
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8001"

def print_test(name, success, message=""):
    """Print test result"""
    status = "✓ PASS" if success else "✗ FAIL"
    print(f"{status} - {name}")
    if message:
        print(f"  └─ {message}")

def test_health():
    """Test health endpoints"""
    print("\n=== Testing Health Endpoints ===")
    
    # Test API health
    response = requests.get(f"{BASE_URL}/api/health")
    print_test("API Health", response.status_code == 200, f"Status: {response.status_code}")
    
    # Test system status
    response = requests.get(f"{BASE_URL}/api/status")
    print_test("System Status", response.status_code == 200)
    if response.ok:
        data = response.json()
        print(f"  └─ MongoDB: {data['databases']['mongodb']['cases_count']} cases")
        print(f"  └─ Elasticsearch: {data['databases']['elasticsearch']['documents_count']} documents")
        print(f"  └─ Vector DB: {data['databases']['vector_db']['embeddings_count']} embeddings")

def test_search():
    """Test search endpoints"""
    print("\n=== Testing Search Endpoints ===")
    
    # Test keyword search
    payload = {"query": "privacy", "page": 1, "page_size": 5}
    response = requests.post(f"{BASE_URL}/api/search/keyword", json=payload)
    print_test("Keyword Search", response.status_code == 200 and response.json()['total'] > 0, 
                f"Found {response.json()['total']} results" if response.ok else "Failed")
    
    # Test semantic search
    payload = {"description": "fundamental right to privacy", "top_k": 5}
    response = requests.post(f"{BASE_URL}/api/search/semantic", json=payload)
    print_test("Semantic Search", response.status_code == 200 and response.json()['total'] > 0,
                f"Found {response.json()['total']} results" if response.ok else "Failed")
    
    # Test hybrid search
    payload = {"query": "Article 21 privacy", "top_k": 5}
    response = requests.post(f"{BASE_URL}/api/search/hybrid", json=payload)
    print_test("Hybrid Search", response.status_code == 200 and response.json()['total'] > 0,
                f"Found {response.json()['total']} results" if response.ok else "Failed")

def test_case_detail():
    """Test case detail endpoints"""
    print("\n=== Testing Case Detail Endpoints ===")
    
    case_id = "SC_2017_4161"  # Privacy case
    
    # Test get case by ID
    response = requests.get(f"{BASE_URL}/api/cases/{case_id}")
    print_test("Get Case by ID", response.status_code == 200 and response.json()['case_id'] == case_id,
                f"Retrieved: {response.json()['case_title'][:50]}..." if response.ok else "Failed")
    
    # Test get related cases
    response = requests.get(f"{BASE_URL}/api/cases/{case_id}/related?top_k=5")
    print_test("Get Related Cases", response.status_code == 200 and len(response.json()['related_cases']) > 0,
                f"Found {len(response.json()['related_cases'])} related cases" if response.ok else "Failed")
    
    # Test case statistics
    response = requests.get(f"{BASE_URL}/api/cases/{case_id}/statistics")
    print_test("Get Case Statistics", response.status_code == 200,
                f"Articles: {response.json()['total_articles_mentioned']}" if response.ok else "Failed")

def test_provisions():
    """Test provision endpoints"""
    print("\n=== Testing Provision Endpoints ===")
    
    # Test get all articles
    response = requests.get(f"{BASE_URL}/api/provisions/articles")
    print_test("Get All Articles", response.status_code == 200 and response.json()['total'] > 0,
                f"Found {response.json()['total']} unique articles" if response.ok else "Failed")
    
    # Test get all sections
    response = requests.get(f"{BASE_URL}/api/provisions/sections")
    print_test("Get All Sections", response.status_code == 200 and response.json()['total'] > 0,
                f"Found {response.json()['total']} unique sections" if response.ok else "Failed")
    
    # Test get cases by provision (Article)
    response = requests.get(f"{BASE_URL}/api/cases/by-provision?type=article&value=Article 21&page=1&page_size=10")
    print_test("Get Cases by Article", response.status_code == 200 and response.json()['total'] > 0,
                f"Found {response.json()['total']} cases citing Article 21" if response.ok else "Failed")
    
    # Test get cases by provision (Section)
    response = requests.get(f"{BASE_URL}/api/cases/by-provision?type=section&value=Section 302 IPC&page=1&page_size=10")
    print_test("Get Cases by Section", response.status_code == 200,
                f"Found {response.json()['total']} cases citing Section 302 IPC" if response.ok else "Failed")

def test_error_handling():
    """Test error handling"""
    print("\n=== Testing Error Handling ===")
    
    # Test invalid case ID
    response = requests.get(f"{BASE_URL}/api/cases/INVALID_ID")
    print_test("Invalid Case ID", response.status_code == 404, f"Status: {response.status_code}")
    
    # Test invalid provision type
    response = requests.get(f"{BASE_URL}/api/cases/by-provision?type=invalid&value=test")
    print_test("Invalid Provision Type", response.status_code == 400, f"Status: {response.status_code}")

def main():
    print("="*60)
    print("LEGAL RESEARCH ASSISTANT - COMPREHENSIVE TEST")
    print("="*60)
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Target: {BASE_URL}")
    
    try:
        test_health()
        test_search()
        test_case_detail()
        test_provisions()
        test_error_handling()
        
        print("\n" + "="*60)
        print("ALL TESTS COMPLETED")
        print("="*60)
        
    except Exception as e:
        print(f"\n✗ Test suite failed with error: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
