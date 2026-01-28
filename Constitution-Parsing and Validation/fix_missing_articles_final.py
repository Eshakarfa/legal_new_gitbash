"""
Fix remaining missing/incorrect articles: 124, 368, and others
"""

import pandas as pd
import pdfplumber
import re

PDF_FILE = "constitution_of_india.pdf"
CSV_FILE = "constitution_articles.csv"

print("="*80)
print("🔧 FIXING MISSING/INCORRECT ARTICLES")
print("="*80)

df = pd.read_csv(CSV_FILE)

fixes_to_apply = []

# ==============================================================================
# 1. FIND AND FIX ARTICLE 124
# ==============================================================================
print("\n1️⃣ Searching for Article 124 in PDF...")

with pdfplumber.open(PDF_FILE) as pdf:
    # Article 124 should be in Part V (The Union), around page 90-100
    for page_num in range(85, 105):
        page = pdf.pages[page_num]
        text = page.extract_text()
        
        if not text:
            continue
        
        # Look for "124. " at start of line
        if re.search(r'\n124\.\s+[A-Z]', text) or re.search(r'^124\.\s+[A-Z]', text, re.MULTILINE):
            print(f"   Found Article 124 on page {page_num + 1}")
            
            # Extract content
            match = re.search(r'124\..*?(?=\n125\.|\Z)', text, re.DOTALL)
            if match:
                content = match.group(0)
                
                # Parse title and text
                if '—' in content[:200]:
                    parts = content.split('—', 1)
                    title_part = re.sub(r'^124\s*[\.—]*\s*', '', parts[0]).strip()
                    text_part = parts[1].strip() if len(parts) > 1 else content
                else:
                    lines = content.split('\n', 1)
                    title_part = re.sub(r'^124\s*\.\s*', '', lines[0]).strip()
                    text_part = lines[1].strip() if len(lines) > 1 else content
                
                # Clean
                title_part = re.sub(r'\s+', ' ', title_part).strip()
                text_part = re.sub(r'\s+', ' ', text_part).strip()
                
                fixes_to_apply.append({
                    'article_id': 'ART_124',
                    'article_number': 'Article 124',
                    'article_title': title_part[:500],
                    'article_text': text_part[:10000],
                    'part_number': 'Part V',
                    'part_title': 'The Union'
                })
                
                print(f"   ✓ Title: {title_part[:60]}")
                print(f"   ✓ Text: {text_part[:100]}...")
                break

# ==============================================================================
# 2. FIX ARTICLE 368 (should NOT be omitted - it's the Amendment article)
# ==============================================================================
print("\n2️⃣ Checking Article 368...")

art368 = df[df['article_id'] == 'ART_368']
if len(art368) > 0:
    a = art368.iloc[0]
    if '[omitted' in a['article_title'].lower() or 'repealed' in a['article_title'].lower():
        print("   Article 368 incorrectly marked as omitted")
        print("   This is the Amendment of the Constitution article - should be active")
        
        # Search PDF for correct content
        with pdfplumber.open(PDF_FILE) as pdf:
            for page_num in range(250, 270):
                page = pdf.pages[page_num]
                text = page.extract_text()
                
                if not text:
                    continue
                
                if re.search(r'\n368\.\s+[A-Z]', text) or 'Amendment of the Constitution' in text:
                    print(f"   Found Article 368 on page {page_num + 1}")
                    
                    # Extract
                    match = re.search(r'368\..*?(?=\n369\.|\n\nPART|\Z)', text, re.DOTALL)
                    if match:
                        content = match.group(0)
                        
                        # Parse
                        if '—' in content[:200]:
                            parts = content.split('—', 1)
                            title = re.sub(r'^368\s*[\.—]*\s*', '', parts[0]).strip()
                            art_text = parts[1].strip() if len(parts) > 1 else content
                        else:
                            lines = content.split('\n', 1)
                            title = re.sub(r'^368\s*\.\s*', '', lines[0]).strip()
                            art_text = lines[1].strip() if len(lines) > 1 else content
                        
                        title = re.sub(r'\s+', ' ', title).strip()
                        art_text = re.sub(r'\s+', ' ', art_text).strip()
                        
                        # Update existing entry
                        idx = df[df['article_id'] == 'ART_368'].index[0]
                        df.at[idx, 'article_title'] = title[:500]
                        df.at[idx, 'article_text'] = art_text[:10000]
                        df.at[idx, 'part_number'] = 'Part XX'
                        df.at[idx, 'part_title'] = 'Amendment of the Constitution'
                        
                        print(f"   ✓ Fixed Article 368")
                        print(f"   ✓ Title: {title[:60]}")
                        break

# ==============================================================================
# 3. CHECK OTHER POTENTIALLY WRONG "OMITTED" ARTICLES
# ==============================================================================
print("\n3️⃣ Checking other potentially incorrect 'omitted' articles...")

# Articles that should NOT be omitted
SHOULD_BE_ACTIVE = [
    (356, 'President rule', 'Part XVIII'),
    (360, 'Financial emergency', 'Part XVIII'),
    (361, 'Protection of President', 'Part XIX'),
]

with pdfplumber.open(PDF_FILE) as pdf:
    for art_num, expected_topic, part_num in SHOULD_BE_ACTIVE:
        art = df[df['article_id'] == f'ART_{art_num}']
        if len(art) > 0:
            a = art.iloc[0]
            if '[omitted' in a['article_title'].lower() and len(a['article_text']) > 200:
                # It has content, so probably not truly omitted
                # Just fix the title
                print(f"   Article {art_num} has content but marked omitted - fixing title")
                
                # Search PDF for proper title
                for page_num in range(220, 280):
                    page = pdf.pages[page_num]
                    text = page.extract_text()
                    
                    if not text:
                        continue
                    
                    match = re.search(rf'{art_num}\.\s*([A-Z][^\n]{{20,150}})', text)
                    if match:
                        proper_title = match.group(1).strip()
                        proper_title = re.sub(r'[—\-].*$', '', proper_title).strip()
                        
                        idx = df[df['article_id'] == f'ART_{art_num}'].index[0]
                        df.at[idx, 'article_title'] = proper_title[:500]
                        
                        print(f"   ✓ Fixed Article {art_num} title: {proper_title[:60]}")
                        break

# ==============================================================================
# APPLY FIXES
# ==============================================================================

if fixes_to_apply:
    print(f"\n4️⃣ Applying {len(fixes_to_apply)} fixes...")
    
    for fix in fixes_to_apply:
        article_id = fix['article_id']
        
        # Check if exists
        existing = df[df['article_id'] == article_id]
        
        if len(existing) == 0:
            # Add new entry
            df = pd.concat([df, pd.DataFrame([fix])], ignore_index=True)
            print(f"   ✓ Added {article_id}")
        else:
            # Update existing
            idx = existing.index[0]
            for key, value in fix.items():
                df.at[idx, key] = value
            print(f"   ✓ Updated {article_id}")
    
    # Sort properly
    def sort_key(article_id):
        if article_id == 'PREAMBLE':
            return (0, 0, '')
        elif article_id.startswith('ART_'):
            num_str = article_id.replace('ART_', '')
            match = re.match(r'(\d+)([A-Z]*)', num_str)
            if match:
                return (1, int(match.group(1)), match.group(2))
            return (1, 9999, '')
        elif article_id.startswith('SCHEDULE_'):
            num_str = article_id.replace('SCHEDULE_', '')
            try:
                return (2, int(num_str), '')
            except:
                return (2, 99, '')
        return (3, 0, '')
    
    df['_sort'] = df['article_id'].apply(sort_key)
    df = df.sort_values('_sort').drop('_sort', axis=1)
    df = df.reset_index(drop=True)
    
    # Save
    df.to_csv(CSV_FILE, index=False, encoding='utf-8', quoting=1)
    print(f"\n✅ Fixes applied and CSV saved")

else:
    # Still save if we made updates to existing articles
    df.to_csv(CSV_FILE, index=False, encoding='utf-8', quoting=1)
    print(f"\n✅ Updates applied and CSV saved")

print(f"\n{'='*80}\n")
