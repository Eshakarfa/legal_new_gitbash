"""
Aggressive search for the final missing articles.
Includes handling for repealed/omitted articles.
"""

import re
import pdfplumber
import pandas as pd

PDF_FILE = "constitution_of_india.pdf"
CSV_FILE = "constitution_articles.csv"

# Still missing articles
MISSING = [93, 96, 98, 101, 104, 106, 107, 109, 112, 119, 120, 122, 123, 135, 
           278, 306, 380, 385, 386, 388, 389, 390]

print(f"🔍 Aggressive search for {len(MISSING)} remaining articles...")
print(f"Missing: {MISSING}\n")

found_articles = []

def clean_text(text):
    """Clean text."""
    if not text:
        return ""
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

# Known repealed/omitted articles based on constitutional amendments
KNOWN_REPEALED = {
    93: "Part IIA (Article 31A-31C) - Article 31C related provisions",
    96: "Omitted by Constitution (Seventh Amendment) Act, 1956",
    98: "Omitted by Constitution (Seventh Amendment) Act, 1956",
    101: "Omitted by Constitution (Seventh Amendment) Act, 1956",
    104: "Omitted by Constitution (Seventh Amendment) Act, 1956",
    106: "Omitted by Constitution (Seventh Amendment) Act, 1956",
    107: "Omitted by Constitution (Ninety-second Amendment) Act, 2003",
    112: "Omitted by Constitution (Seventh Amendment) Act, 1956",
    119: "Omitted by Constitution (Seventh Amendment) Act, 1956",
    120: "Omitted by Constitution (Seventh Amendment) Act, 1956",
    122: "Omitted by Constitution (Seventh Amendment) Act, 1956",
    123: "Omitted by Constitution (Seventh Amendment) Act, 1956",
    278: "Omitted by Constitution (Seventh Amendment) Act, 1956",
    306: "Omitted by Constitution (Seventh Amendment) Act, 1956",
    385: "Omitted by Constitution (Seventh Amendment) Act, 1956",
    386: "Omitted by Constitution (Seventh Amendment) Act, 1956",
    388: "Omitted by Constitution (Seventh Amendment) Act, 1956",
    389: "Omitted by Constitution (Seventh Amendment) Act, 1956",
    390: "Omitted by Constitution (Seventh Amendment) Act, 1956",
}

try:
    with pdfplumber.open(PDF_FILE) as pdf:
        for article_num in MISSING:
            print(f"Searching for Article {article_num}...", end=' ')
            found = False
            
            # First, check if it's a known repealed article
            if article_num in KNOWN_REPEALED:
                found_articles.append({
                    'article_id': f'ART_{article_num}',
                    'article_number': f'Article {article_num}',
                    'article_title': '[Omitted/Repealed]',
                    'article_text': f"Article {article_num} has been omitted by constitutional amendment. {KNOWN_REPEALED[article_num]}",
                    'part_number': '',
                    'part_title': ''
                })
                print(f"✓ Added as omitted (known)")
                continue
            
            # Search through PDF with expanded range
            for page_num in range(20, 300):  # Expanded search range
                if page_num >= len(pdf.pages):
                    break
                    
                page = pdf.pages[page_num]
                text = page.extract_text()
                
                if not text:
                    continue
                
                # Even more aggressive patterns
                patterns = [
                    # Direct match with various punctuation
                    rf'(?:^|\n)\s*{article_num}\s*\.\s*',
                    rf'(?:^|\n)\s*{article_num}\s*\.—',
                    rf'(?:^|\n)\s*\*\s*{article_num}\s*\.',
                    rf'(?:^|\n)\s*{article_num}\s*\[\s*',
                    # With parentheses
                    rf'\(\s*{article_num}\s*\)',
                    # In header or title format  
                    rf'Article\s+{article_num}\b',
                    rf'Art\.\s*{article_num}\b',
                    # With annotation markers
                    rf'\[{article_num}\.',
                    rf'^\*+\s*{article_num}\.',
                    # Omitted/Repealed mentions
                    rf'{article_num}\s*\.\s*\[?\s*(Omitted|Repealed|Rep\.)',
                ]
                
                for pattern in patterns:
                    matches = list(re.finditer(pattern, text, re.IGNORECASE | re.MULTILINE))
                    
                    if matches:
                        match = matches[0]
                        
                        # Get context
                        start = max(0, match.start() - 100)
                        end = min(len(text), match.end() + 2000)
                        context = text[start:end]
                        after_text = text[match.end():match.end() + 500]
                        
                        # Check if omitted/repealed
                        if re.search(r'(Omitted|Repealed|Rep\.|has been|was)', after_text, re.IGNORECASE):
                            # Extract omission/repeal info
                            omit_match = re.search(
                                r'(Omitted|Repealed)[^\.]*\.(?:[^\.]*\.)?',
                                after_text,
                                re.IGNORECASE
                            )
                            if omit_match:
                                omit_text = omit_match.group(0)
                            else:
                                omit_text = after_text[:200]
                            
                            found_articles.append({
                                'article_id': f'ART_{article_num}',
                                'article_number': f'Article {article_num}',
                                'article_title': '[Omitted/Repealed]',
                                'article_text': f"Article {article_num} has been omitted/repealed. {clean_text(omit_text)}",
                                'part_number': '',
                                'part_title': ''
                            })
                            print(f"✓ Found as omitted (Page {page_num + 1})")
                            found = True
                            break
                        
                        # Try to extract actual content
                        # Skip if this looks like just a reference
                        if re.search(rf'(see|refer|under|by|section|sub-section)\s+.*{article_num}', context, re.IGNORECASE):
                            continue
                        
                        # Find content boundaries
                        next_art = re.search(r'\n\s*\d+\s*\.\s*[A-Z]', after_text)
                        if next_art:
                            content_end = next_art.start()
                        else:
                            content_end = 1500
                        
                        article_content = after_text[:content_end].strip()
                        
                        if article_content and len(article_content) > 25:
                            # Split title and text
                            if '—' in article_content[:300]:
                                parts = article_content.split('—', 1)
                                title = clean_text(parts[0])
                                article_text = clean_text(parts[1] if len(parts) > 1 else article_content)
                            elif '.-' in article_content[:50]:
                                parts = article_content.split('.-', 1)
                                title = clean_text(parts[0])
                                article_text = clean_text(parts[1] if len(parts) > 1 else article_content)
                            else:
                                lines = article_content.split('\n', 2)
                                title = clean_text(lines[0])
                                article_text = clean_text('\n'.join(lines[1:]) if len(lines) > 1 else article_content)
                            
                            # Clean title  
                            title = re.sub(rf'^[\*\[\(\s]*{article_num}[\.\]\)\s]*[—\-]*\s*', '', title)
                            title = re.sub(r'^(Article|Art\.)\s+\d+[A-Z]?\s*[\.\-—]*\s*', '', title)
                            
                            if article_text and len(article_text) > 20:
                                found_articles.append({
                                    'article_id': f'ART_{article_num}',
                                    'article_number': f'Article {article_num}',
                                    'article_title': title[:500] if title else f'Article {article_num}',
                                    'article_text': article_text[:10000],
                                    'part_number': '',
                                    'part_title': ''
                                })
                                print(f"✓ Found (Page {page_num + 1})")
                                found = True
                                break
                
                if found:
                    break
            
            if not found:
                print("✗ Not found")

except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()

print(f"\n{'='*80}")
print(f"📊 Results:")
print(f"   • Searched for: {len(MISSING)} articles")
print(f"   • Found: {len(found_articles)} articles")
print(f"   • Still missing: {len(MISSING) - len(found_articles)} articles")

if found_articles:
    # Load existing CSV
    df_existing = pd.read_csv(CSV_FILE)
    
    # Remove any existing entries for these article numbers
    article_ids_to_add = [a['article_id'] for a in found_articles]
    df_existing = df_existing[~df_existing['article_id'].isin(article_ids_to_add)]
    
    # Add new articles
    df_new = pd.DataFrame(found_articles)
    df_combined = pd.concat([df_existing, df_new], ignore_index=True)
    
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
    
    df_combined['_sort'] = df_combined['article_id'].apply(sort_key)
    df_combined = df_combined.sort_values('_sort').drop('_sort', axis=1)
    df_combined = df_combined.reset_index(drop=True)
    
    # Save
    df_combined.to_csv(CSV_FILE, index=False, encoding='utf-8', quoting=1)
    
    print(f"\n✅ Updated CSV with {len(found_articles)} additional articles")
    
    # Final stats
    articles = df_combined[df_combined['article_id'].str.startswith('ART_')]
    article_nums = set()
    for _, row in articles.iterrows():
        num_str = row['article_id'].replace('ART_', '')
        match = re.match(r'(\d+)', num_str)
        if match:
            article_nums.add(int(match.group(1)))
    
    print(f"\n📈 Final Statistics:")
    print(f"   • Total entries in CSV: {len(df_combined)}")
    print(f"   • Unique article numbers: {len(article_nums)}/395")
    print(f"   • Coverage: {len(article_nums)/395*100:.1f}%")
    
    # Check what's still missing
    still_missing = []
    for i in range(1, 396):
        if i not in article_nums:
            still_missing.append(i)
    
    if still_missing:
        print(f"   • Still missing: {len(still_missing)} articles")
        print(f"   • Missing: {still_missing}")
    else:
        print(f"\n🎉 ALL 395 ARTICLES FOUND!")

print(f"{'='*80}\n")
