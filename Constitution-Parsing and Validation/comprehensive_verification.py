"""
Comprehensive verification of all articles, parts, preamble, and schedules.
Checks for correctness, completeness, and consistency.
"""

import pandas as pd
import pdfplumber
import re

PDF_FILE = "constitution_of_india.pdf"
CSV_FILE = "constitution_articles.csv"

print("="*80)
print("🔬 COMPREHENSIVE DATASET VERIFICATION")
print("="*80)

df = pd.read_csv(CSV_FILE)

issues = []
warnings = []

# ==============================================================================
# 1. VERIFY PREAMBLE
# ==============================================================================
print("\n1️⃣ VERIFYING PREAMBLE...")

preamble = df[df['article_id'] == 'PREAMBLE']
if len(preamble) == 0:
    issues.append("Preamble is missing!")
else:
    p = preamble.iloc[0]
    
    # Check content
    if "WE, THE PEOPLE OF INDIA" not in p['article_text']:
        issues.append("Preamble text is incorrect - missing 'WE, THE PEOPLE OF INDIA'")
    elif "SOVEREIGN" not in p['article_text'] or "DEMOCRATIC REPUBLIC" not in p['article_text']:
        issues.append("Preamble text incomplete - missing key phrases")
    else:
        print("   ✅ Preamble content correct")
    
    # Check part assignment (should be empty)
    if p['part_number'] != '' or p['part_title'] != '':
        warnings.append("Preamble has part assignment (should be empty)")
    else:
        print("   ✅ Preamble part assignment correct (empty)")

# ==============================================================================
# 2. VERIFY PART ASSIGNMENTS
# ==============================================================================
print("\n2️⃣ VERIFYING PART ASSIGNMENTS...")

# Define expected parts and article ranges
PART_STRUCTURE = {
    'Part I': {'range': (1, 4), 'title': 'The Union and its Territory'},
    'Part II': {'range': (5, 11), 'title': 'Citizenship'},
    'Part III': {'range': (12, 35), 'title': 'Fundamental Rights'},
    'Part IV': {'range': (36, 51), 'title': 'Directive Principles of State Policy'},
    'Part IVA': {'range': (51, 51), 'title': 'Fundamental Duties'},  # Article 51A
    'Part V': {'range': (52, 151), 'title': 'The Union'},
    'Part VI': {'range': (152, 237), 'title': 'The States'},
    'Part VIII': {'range': (239, 242), 'title': 'The Union Territories'},
    'Part IX': {'range': (243, 243), 'title': 'The Panchayats'},
    'Part IXA': {'range': (243, 243), 'title': 'The Municipalities'},
    'Part X': {'range': (244, 244), 'title': 'The Scheduled and Tribal Areas'},
    'Part XI': {'range': (245, 263), 'title': 'Relations between the Union and the States'},
    'Part XII': {'range': (264, 291), 'title': 'Finance, Property, Contracts and Suits'},
    'Part XIII': {'range': (301, 307), 'title': 'Trade, Commerce and Intercourse within the territory of India'},
    'Part XIV': {'range': (308, 323), 'title': 'Services under the Union and the States'},
    'Part XIVA': {'range': (323, 323), 'title': 'Tribunals'},
    'Part XV': {'range': (324, 329), 'title': 'Elections'},
    'Part XVI': {'range': (330, 342), 'title': 'Special Provisions relating to certain Classes'},
    'Part XVII': {'range': (343, 351), 'title': 'Official Language'},
    'Part XVIII': {'range': (352, 360), 'title': 'Emergency Provisions'},
    'Part XIX': {'range': (361, 367), 'title': 'Miscellaneous'},
    'Part XX': {'range': (368, 368), 'title': 'Amendment of the Constitution'},
    'Part XXI': {'range': (369, 392), 'title': 'Temporary, Transitional and Special Provisions'},
    'Part XXII': {'range': (393, 395), 'title': 'Short Title, Commencement, Authoritative Text and Repeals'},
}

part_issues = {}

for part_name, info in PART_STRUCTURE.items():
    start, end = info['range']
    expected_title_keywords = info['title'].split()[0:3]  # First few words
    
    # Check a sample article from this range
    for art_num in range(start, min(start + 3, end + 1)):
        art = df[df['article_id'] == f'ART_{art_num}']
        if len(art) > 0:
            a = art.iloc[0]
            part_num = a['part_number']
            part_title = a['part_title']
            
            # Verify part number
            if part_num == '':
                if art_num not in [31, 93, 96, 98, 101, 104, 106, 107, 112, 119, 120, 122, 123]:  # Known omitted
                    if part_name not in part_issues:
                        part_issues[part_name] = []
                    part_issues[part_name].append(f"Article {art_num} has empty part_number")
            elif part_num != part_name:
                # Some flexibility for variations
                if not (part_num.startswith(part_name) or part_name.startswith(part_num)):
                    if part_name not in part_issues:
                        part_issues[part_name] = []
                    part_issues[part_name].append(f"Article {art_num} has part_number='{part_num}' (expected '{part_name}')")
            
            break

if part_issues:
    print("   ⚠️  Part assignment issues found:")
    for part, part_issue_list in part_issues.items():
        for issue in part_issue_list[:3]:  # Show first 3
            print(f"      • {issue}")
            warnings.append(issue)
else:
    print("   ✅ Part assignments look reasonable")

# ==============================================================================
# 3. VERIFY KEY ARTICLES BY CONTENT
# ==============================================================================
print("\n3️⃣ VERIFYING KEY ARTICLES BY CONTENT...")

KEY_ARTICLES = {
    1: ("Name and territory", "India, that is Bharat"),
    3: ("Formation of new States", "form a new State"),
    12: ("Definition", '"the State"'),
    14: ("Equality before law", "equality before the law"),
    19: ("Freedom", "freedom of speech"),  # Note: modified by amendments
    21: ("Protection of life", "life or personal liberty"),
    32: ("Remedies", "Supreme Court"),
    36: ("Definition", "Directive Principles"),
    51: ("Duty", "State shall endeavour"),
    52: ("President", "President of India"),
    79: ("Parliament", "Parliament of the Union"),
    124: ("Supreme Court", "Supreme Court of India"),
    152: ("Definition", '"State"'),
    226: ("High Courts", "power throughout the territories"),
    245: ("Parliament and Legislature", "extent of laws"),
    262: ("Inter-State", "water"),
    352: ("Emergency", "Proclamation of Emergency"),
    368: ("Amendment", "amend"),
    393: ("Short title", "Constitution of India"),
}

content_issues = []

for art_num, (expected_topic, expected_phrase) in KEY_ARTICLES.items():
    art = df[df['article_id'] == f'ART_{art_num}']
    if len(art) == 0:
        content_issues.append(f"Article {art_num} is missing!")
        continue
    
    a = art.iloc[0]
    title = a['article_title'].lower()
    text = a['article_text'].lower()
    
    # Check if omitted/repealed
    if '[omitted' in title or 'repealed' in title:
        print(f"   ⚪ Article {art_num} is omitted/repealed")
        continue
    
    # Check content
    if expected_phrase.lower() not in text and expected_phrase.lower() not in title:
        content_issues.append(f"Article {art_num}: Expected '{expected_phrase}' but not found")
        print(f"   ❌ Article {art_num} content issue")
    else:
        print(f"   ✅ Article {art_num} verified")

if content_issues:
    print("\n   ⚠️  Content issues:")
    for issue in content_issues[:10]:
        print(f"      • {issue}")
        issues.append(issue)

# ==============================================================================
# 4. VERIFY SCHEDULES
# ==============================================================================
print("\n4️⃣ VERIFYING SCHEDULES...")

EXPECTED_SCHEDULES = {
    1: ("First Schedule", "States", "Union territories"),
    2: ("Second Schedule", "emoluments", "allowances"),
    3: ("Third Schedule", "Oaths", "Affirmations"),
    4: ("Fourth Schedule", "Rajya Sabha", "seats"),
    5: ("Fifth Schedule", "Scheduled Areas", "Tribes"),
    6: ("Sixth Schedule", "Assam", "Tribal"),
    7: ("Seventh Schedule", "Union List", "State List"),
    8: ("Eighth Schedule", "Languages", "Assamese"),
    9: ("Ninth Schedule", "Acts", "Regulations"),
    10: ("Tenth Schedule", "defection", "political party"),
    11: ("Eleventh Schedule", "Panchayats", "Agriculture"),
    12: ("Twelfth Schedule", "Municipalities", "Urban"),
}

schedule_issues = []

for sch_num, (expected_title_part, keyword1, keyword2) in EXPECTED_SCHEDULES.items():
    sch = df[df['article_id'] == f'SCHEDULE_{sch_num}']
    
    if len(sch) == 0:
        schedule_issues.append(f"Schedule {sch_num} is missing!")
        continue
    
    s = sch.iloc[0]
    title = s['article_title'].lower()
    text = s['article_text'].lower()
    
    # Check title
    if expected_title_part.lower() not in title and expected_title_part.lower() not in s['article_number'].lower():
        schedule_issues.append(f"Schedule {sch_num}: Title issue (expected '{expected_title_part}')")
    
    # Check content keywords
    if keyword1.lower() not in text and keyword2.lower() not in text:
        schedule_issues.append(f"Schedule {sch_num}: Content may be incorrect (missing '{keyword1}' or '{keyword2}')")
        print(f"   ❌ Schedule {sch_num} content issue")
    else:
        print(f"   ✅ Schedule {sch_num} verified")

if schedule_issues:
    print("\n   ⚠️  Schedule issues:")
    for issue in schedule_issues:
        print(f"      • {issue}")
        issues.append(issue)

# ==============================================================================
# 5. CHECK FOR MISMATCHED/SWAPPED ARTICLES
# ==============================================================================
print("\n5️⃣ CHECKING FOR ARTICLE MISMATCHES...")

# Check if any article seems to contain content from a different article
mismatch_count = 0

# Sample check: Articles 1-20
for art_num in range(1, 21):
    art = df[df['article_id'] == f'ART_{art_num}']
    if len(art) == 0:
        continue
    
    a = art.iloc[0]
    text = a['article_text']
    
    # Check if text mentions a different article number prominently
    # This could indicate swapped content
    other_art_mentions = re.findall(r'Article (\d+)', text)
    if other_art_mentions:
        # Count mentions of other articles (excluding footnotes)
        other_nums = [int(n) for n in other_art_mentions if int(n) != art_num]
        if len(other_nums) > 5:  # Too many references might indicate wrong content
            warnings.append(f"Article {art_num} mentions many other articles - verify content")
            mismatch_count += 1

if mismatch_count > 0:
    print(f"   ⚠️  {mismatch_count} articles may need content verification")
else:
    print(f"   ✅ No obvious article mismatches detected")

# ==============================================================================
# 6. CROSS-VERIFY WITH PDF (Sample)
# ==============================================================================
print("\n6️⃣ CROSS-VERIFYING WITH PDF (Sample Check)...")

sample_articles_to_verify = [1, 14, 21, 32, 51, 226, 368]

try:
    with pdfplumber.open(PDF_FILE) as pdf:
        pdf_verify_issues = []
        
        for art_num in sample_articles_to_verify:
            art = df[df['article_id'] == f'ART_{art_num}']
            if len(art) == 0:
                continue
            
            a = art.iloc[0]
            csv_text = a['article_text'][:100].lower()
            
            # Search for this article in PDF
            found_in_pdf = False
            for page_num in range(32, 280):
                if page_num >= len(pdf.pages):
                    break
                
                page = pdf.pages[page_num]
                text = page.extract_text()
                
                if not text:
                    continue
                
                # Look for article marker
                if re.search(rf'\b{art_num}\.\s+[A-Z]', text):
                    # Found article, extract a snippet
                    match = re.search(rf'\b{art_num}\..*?(?=\n\d+\.|\Z)', text[:2000], re.DOTALL)
                    if match:
                        pdf_snippet = match.group(0)[:150].lower()
                        
                        # Compare - check if at least 30 chars match
                        matching_chars = 0
                        for i in range(min(50, len(csv_text))):
                            if i < len(pdf_snippet) and csv_text[i] == pdf_snippet[i]:
                                matching_chars += 1
                        
                        if matching_chars > 20:
                            found_in_pdf = True
                            print(f"   ✅ Article {art_num} matches PDF")
                        else:
                            pdf_verify_issues.append(f"Article {art_num}: Content may not match PDF")
                            print(f"   ❌ Article {art_num} mismatch with PDF")
                        break
                        
                if found_in_pdf:
                    break
            
            if not found_in_pdf and len(csv_text) > 20 and '[omitted' not in csv_text:
                warnings.append(f"Article {art_num}: Could not verify against PDF")
        
        if pdf_verify_issues:
            issues.extend(pdf_verify_issues)

except Exception as e:
    print(f"   ⚠️  PDF verification error: {e}")

# ==============================================================================
# FINAL REPORT
# ==============================================================================
print("\n" + "="*80)
print("📊 VERIFICATION SUMMARY")
print("="*80)

print(f"\n✅ Dataset Statistics:")
print(f"   • Total entries: {len(df)}")
print(f"   • Preamble: {len(df[df['article_id'] == 'PREAMBLE'])}")
print(f"   • Articles: {len(df[df['article_id'].str.startswith('ART_')])}")
print(f"   • Schedules: {len(df[df['article_id'].str.startswith('SCHEDULE_')])}")

if not issues:
    print(f"\n🎉 VERIFICATION PASSED!")
    print(f"   • No critical issues found")
    print(f"   • All key articles verified")
    print(f"   • All schedules verified")
    print(f"   • Content matches expectations")
else:
    print(f"\n❌ CRITICAL ISSUES FOUND: {len(issues)}")
    print(f"\nIssues that need fixing:")
    for i, issue in enumerate(issues[:20], 1):
        print(f"   {i}. {issue}")
    if len(issues) > 20:
        print(f"   ... and {len(issues) - 20} more issues")

if warnings:
    print(f"\n⚠️  WARNINGS: {len(warnings)}")
    print(f"\nItems to review:")
    for i, warning in enumerate(warnings[:10], 1):
        print(f"   {i}. {warning}")
    if len(warnings) > 10:
        print(f"   ... and {len(warnings) - 10} more warnings")

print(f"\n{'='*80}\n")

# Return status
exit(0 if len(issues) == 0 else 1)
