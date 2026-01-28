#!/usr/bin/env python3
"""
Test script to verify all features are working correctly
"""
import sys
sys.path.append('/app/backend')

import requests
import json

BASE_URL = "http://localhost:8001/api"

def print_test(name, passed, details=""):
    status = "✓ PASS" if passed else "✗ FAIL"
    print(f"{status}: {name}")
    if details:
        print(f"   {details}")

def test_health():
    """Test health endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/health")
        passed = response.status_code == 200 and response.json()['status'] == 'healthy'
        print_test("Health Check", passed)
        return passed
    except Exception as e:
        print_test("Health Check", False, str(e))
        return False

def test_status():
    """Test status endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/status")
        data = response.json()
        passed = (
            response.status_code == 200 and
            data['databases']['mongodb']['connected'] and
            data['databases']['elasticsearch']['connected'] and
            data['databases']['vector_db']['connected']
        )
        details = f"MongoDB: {data['databases']['mongodb']['cases_count']} cases, "
        details += f"ES: {data['databases']['elasticsearch']['documents_count']} docs, "
        details += f"Vector: {data['databases']['vector_db']['embeddings_count']} embeddings"
        print_test("Database Status", passed, details)
        return passed
    except Exception as e:
        print_test("Database Status", False, str(e))
        return False

def test_get_case_by_id():
    """Test getting case details"""
    try:
        case_id = "SC_2017_4161"
        response = requests.get(f"{BASE_URL}/cases/{case_id}")
        data = response.json()
        passed = (
            response.status_code == 200 and
            data['case_id'] == case_id and
            'case_title' in data and
            'case_summary' in data
        )
        details = f"Retrieved: {data.get('case_title', '')[:60]}..."
        print_test("Get Case by ID", passed, details)
        return passed
    except Exception as e:
        print_test("Get Case by ID", False, str(e))
        return False

def test_get_related_cases():
    """Test getting related cases"""
    try:
        case_id = "SC_2017_4161"
        response = requests.get(f"{BASE_URL}/cases/{case_id}/related?top_k=5")
        data = response.json()
        passed = (
            response.status_code == 200 and
            data['case_id'] == case_id and
            len(data['related_cases']) > 0 and
            'similarity_score' in data['related_cases'][0]
        )
        details = f"Found {len(data['related_cases'])} related cases"
        print_test("Get Related Cases", passed, details)
        return passed
    except Exception as e:
        print_test("Get Related Cases", False, str(e))
        return False

def test_get_cases_by_provision():
    """Test getting cases by provision"""
    try:
        response = requests.get(f"{BASE_URL}/cases/by-provision", params={
            'type': 'article',
            'value': 'Article 21',
            'page': 1,
            'page_size': 10
        })
        data = response.json()
        passed = (
            response.status_code == 200 and
            data['provision'] == 'Article 21' and
            data['total'] > 0 and
            len(data['cases']) > 0
        )
        details = f"Found {data['total']} cases mentioning Article 21"
        print_test("Get Cases by Provision", passed, details)
        return passed
    except Exception as e:
        print_test("Get Cases by Provision", False, str(e))
        return False

def test_get_all_articles():
    """Test getting all articles with counts"""
    try:
        response = requests.get(f"{BASE_URL}/provisions/articles")
        data = response.json()
        passed = (
            response.status_code == 200 and
            data['total'] > 0 and
            len(data['articles']) > 0
        )
        details = f"Found {data['total']} unique articles"
        print_test("Get All Articles", passed, details)
        return passed
    except Exception as e:
        print_test("Get All Articles", False, str(e))
        return False

def test_get_all_sections():
    """Test getting all sections with counts"""
    try:
        response = requests.get(f"{BASE_URL}/provisions/sections")
        data = response.json()
        passed = (
            response.status_code == 200 and
            data['total'] > 0 and
            len(data['sections']) > 0
        )
        details = f"Found {data['total']} unique sections"
        print_test("Get All Sections", passed, details)
        return passed
    except Exception as e:
        print_test("Get All Sections", False, str(e))
        return False

def test_keyword_search():
    """Test keyword search"""
    try:
        response = requests.post(f"{BASE_URL}/search/keyword", json={
            'query': 'Article 21',
            'page': 1,
            'page_size': 5
        })
        data = response.json()
        passed = (
            response.status_code == 200 and
            data['total'] > 0 and
            len(data['results']) > 0
        )
        details = f"Found {data['total']} results"
        print_test("Keyword Search", passed, details)
        return passed
    except Exception as e:
        print_test("Keyword Search", False, str(e))
        return False

def test_semantic_search():
    """Test semantic search"""
    try:
        response = requests.post(f"{BASE_URL}/search/semantic", json={
            'description': 'privacy rights',
            'top_k': 5
        })
        data = response.json()
        passed = (
            response.status_code == 200 and
            len(data['results']) > 0
        )
        details = f"Found {len(data['results'])} results"
        print_test("Semantic Search", passed, details)
        return passed
    except Exception as e:
        print_test("Semantic Search", False, str(e))
        return False

def main():
    print("\n" + "="*60)
    print("Testing Legal Research Assistant Backend")
    print("="*60 + "\n")
    
    tests = [
        test_health,
        test_status,
        test_get_case_by_id,
        test_get_related_cases,
        test_get_cases_by_provision,
        test_get_all_articles,
        test_get_all_sections,
        test_keyword_search,
        test_semantic_search
    ]
    
    results = []
    for test in tests:
        results.append(test())
        print()
    
    passed = sum(results)
    total = len(results)
    
    print("="*60)
    print(f"Test Results: {passed}/{total} tests passed")
    print("="*60)
    
    if passed == total:
        print("\n✓ All tests passed! The application is working correctly.")
        return 0
    else:
        print(f"\n✗ {total - passed} test(s) failed.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
