#!/usr/bin/env python3
"""
Constitution Viewer Feature - Comprehensive Test Script
Tests all backend APIs and validates responses
"""

import requests
import json
from colorama import init, Fore, Style

# Initialize colorama for colored output
init(autoreset=True)

BASE_URL = "http://localhost:8001/api"

def print_test(name, passed, details=""):
    """Print test result with color"""
    status = f"{Fore.GREEN}✓ PASS" if passed else f"{Fore.RED}✗ FAIL"
    print(f"{status}{Style.RESET_ALL} - {name}")
    if details:
        print(f"      {details}")

def test_constitution_stats():
    """Test 1: Get Constitution statistics"""
    try:
        response = requests.get(f"{BASE_URL}/constitution/stats")
        data = response.json()
        
        passed = (
            response.status_code == 200 and
            data.get("total_articles", 0) > 400 and
            data.get("total_parts", 0) == 21 and
            data.get("total_schedules", 0) == 12 and
            len(data.get("most_cited_articles", [])) > 0
        )
        
        details = f"Articles: {data.get('total_articles')}, Parts: {data.get('total_parts')}, Schedules: {data.get('total_schedules')}"
        if passed:
            top_article = data["most_cited_articles"][0]
            details += f", Most cited: {top_article['article']} ({top_article['cases_count']} cases)"
        
        print_test("Constitution Statistics API", passed, details)
        return passed
    except Exception as e:
        print_test("Constitution Statistics API", False, str(e))
        return False

def test_get_all_parts():
    """Test 2: Get all Parts"""
    try:
        response = requests.get(f"{BASE_URL}/constitution/parts")
        data = response.json()
        
        passed = (
            response.status_code == 200 and
            data.get("total", 0) == 21 and
            len(data.get("parts", [])) == 21
        )
        
        details = f"Found {data.get('total')} Parts"
        if passed:
            part3 = next((p for p in data["parts"] if p["part_number"] == "Part III"), None)
            if part3:
                details += f", Part III has {part3['articles_count']} articles"
        
        print_test("Get All Parts API", passed, details)
        return passed
    except Exception as e:
        print_test("Get All Parts API", False, str(e))
        return False

def test_get_article_details():
    """Test 3: Get Article 21 details"""
    try:
        response = requests.get(f"{BASE_URL}/constitution/articles/Article 21")
        data = response.json()
        
        passed = (
            response.status_code == 200 and
            data.get("article_number") == "Article 21" and
            data.get("article_title") is not None and
            len(data.get("article_text", "")) > 0 and
            data.get("cases_count", 0) > 0 and
            data.get("prev_article") == "Article 20" and
            data.get("next_article") == "Article 22"
        )
        
        details = f"Title: {data.get('article_title', '')[:50]}..."
        if passed:
            details += f", Cases: {data.get('cases_count')}, Part: {data.get('part_number')}"
        
        print_test("Get Article Details API (Article 21)", passed, details)
        return passed
    except Exception as e:
        print_test("Get Article Details API (Article 21)", False, str(e))
        return False

def test_get_preamble():
    """Test 4: Get Preamble"""
    try:
        response = requests.get(f"{BASE_URL}/constitution/preamble")
        data = response.json()
        
        passed = (
            response.status_code == 200 and
            data.get("article_number") == "Preamble" and
            "WE, THE PEOPLE OF INDIA" in data.get("article_text", "")
        )
        
        details = f"Text length: {len(data.get('article_text', ''))} chars"
        
        print_test("Get Preamble API", passed, details)
        return passed
    except Exception as e:
        print_test("Get Preamble API", False, str(e))
        return False

def test_get_articles_by_part():
    """Test 5: Get Articles by Part III"""
    try:
        response = requests.get(f"{BASE_URL}/constitution/parts/Part III/articles")
        data = response.json()
        
        passed = (
            response.status_code == 200 and
            data.get("part_number") == "Part III" and
            data.get("total", 0) >= 20 and
            len(data.get("articles", [])) >= 20
        )
        
        details = f"Found {data.get('total')} articles in Part III"
        if passed:
            articles = data.get("articles", [])
            sample = articles[0] if articles else {}
            details += f", e.g., {sample.get('article_number')}: {sample.get('article_title', '')[:40]}"
        
        print_test("Get Articles by Part API (Part III)", passed, details)
        return passed
    except Exception as e:
        print_test("Get Articles by Part API (Part III)", False, str(e))
        return False

def test_search_constitution():
    """Test 6: Search Constitution for 'equality'"""
    try:
        response = requests.post(
            f"{BASE_URL}/constitution/search",
            json={"query": "equality"}
        )
        data = response.json()
        
        passed = (
            response.status_code == 200 and
            data.get("query") == "equality" and
            data.get("total", 0) >= 5 and
            len(data.get("results", [])) >= 5
        )
        
        details = f"Found {data.get('total')} results"
        if passed:
            top_result = data["results"][0]
            details += f", Top: {top_result['article_number']} (score: {top_result['score']:.3f})"
        
        print_test("Constitution Search API", passed, details)
        return passed
    except Exception as e:
        print_test("Constitution Search API", False, str(e))
        return False

def test_get_schedules():
    """Test 7: Get Schedules"""
    try:
        response = requests.get(f"{BASE_URL}/constitution/schedules")
        data = response.json()
        
        passed = (
            response.status_code == 200 and
            isinstance(data, dict) and
            data.get("total", 0) == 12 and
            len(data.get("schedules", [])) == 12
        )
        
        details = f"Found {data.get('total', 0)} schedules"
        
        print_test("Get Schedules API", passed, details)
        return passed
    except Exception as e:
        print_test("Get Schedules API", False, str(e))
        return False

def test_cases_by_provision():
    """Test 8: Get cases citing Article 21"""
    try:
        response = requests.get(
            f"{BASE_URL}/cases/by-provision",
            params={"type": "article", "value": "Article 21", "page": 1, "limit": 10}
        )
        data = response.json()
        
        passed = (
            response.status_code == 200 and
            data.get("provision") == "Article 21" and
            data.get("total", 0) > 50 and
            len(data.get("cases", [])) > 0
        )
        
        details = f"Found {data.get('total')} cases"
        if passed:
            case = data["cases"][0]
            details += f", e.g., {case.get('case_title', '')[:50]}..."
        
        print_test("Cases by Provision API (Article 21)", passed, details)
        return passed
    except Exception as e:
        print_test("Cases by Provision API (Article 21)", False, str(e))
        return False

def test_case_detail_with_articles():
    """Test 9: Verify case detail includes articles"""
    try:
        # Get a case that cites Article 21
        response = requests.get(f"{BASE_URL}/cases/SC_2017_4161")
        data = response.json()
        
        passed = (
            response.status_code == 200 and
            isinstance(data.get("articles_mentioned", []), list) and
            "Article 21" in data.get("articles_mentioned", [])
        )
        
        details = f"Case: {data.get('case_title', '')[:50]}"
        if passed:
            details += f", Articles: {', '.join(data.get('articles_mentioned', [])[:3])}"
        
        print_test("Case Detail includes Articles", passed, details)
        return passed
    except Exception as e:
        print_test("Case Detail includes Articles", False, str(e))
        return False

def main():
    """Run all tests"""
    print("\n" + "="*70)
    print(f"{Fore.CYAN}Constitution Viewer Feature - Comprehensive Test Suite{Style.RESET_ALL}")
    print("="*70 + "\n")
    
    tests = [
        test_constitution_stats,
        test_get_all_parts,
        test_get_article_details,
        test_get_preamble,
        test_get_articles_by_part,
        test_search_constitution,
        test_get_schedules,
        test_cases_by_provision,
        test_case_detail_with_articles,
    ]
    
    results = []
    for test in tests:
        results.append(test())
        print()
    
    # Summary
    print("="*70)
    passed = sum(results)
    total = len(results)
    percentage = (passed / total * 100) if total > 0 else 0
    
    color = Fore.GREEN if passed == total else Fore.YELLOW if passed > total // 2 else Fore.RED
    print(f"{color}Test Results: {passed}/{total} passed ({percentage:.1f}%){Style.RESET_ALL}")
    print("="*70 + "\n")
    
    if passed == total:
        print(f"{Fore.GREEN}✓ All tests passed! Constitution Viewer is fully functional.{Style.RESET_ALL}\n")
    else:
        print(f"{Fore.RED}✗ Some tests failed. Please review the results above.{Style.RESET_ALL}\n")
    
    return passed == total

if __name__ == "__main__":
    import sys
    success = main()
    sys.exit(0 if success else 1)
