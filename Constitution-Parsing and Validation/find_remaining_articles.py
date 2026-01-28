"""
Find and extract remaining missing articles with special handling.
"""

import re
import pdfplumber
import pandas as pd

PDF_FILE = "constitution_of_india.pdf"
CSV_FILE = "constitution_articles.csv"

# Missing articles we need to find
MISSING = [93, 96, 98, 100, 101, 102, 103, 104, 106, 107, 108, 109, 110, 111, 112, 
           113, 114, 115, 116, 119, 120, 122, 123, 133, 135, 136, 238, 278, 298, 
           305, 306, 370, 380, 382, 385, 386, 388, 389, 390, 391]

print(f"🔍 Searching for {len(MISSING)} missing articles...")
print(f"Missing: {MISSING}\n")

found_articles = []

def clean_text(text):
    """Clean text."""
    if not text:
        return ""
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

try:
    with pdfplumber.open(PDF_FILE) as pdf:
        for article_num in MISSING:
            print(f"Searching for Article {article_num}...", end=' ')
            found = False
            
            # Search through all pages
            for page_num in range(32, 284):
                page = pdf.pages[page_num]
                text = page.extract_text()
                
                if not text:
                    continue
                
                # Multiple search patterns
                patterns = [
                    # Standard patterns
                    rf'\b{article_num}\.\s+[A-Z(]',
                    rf'\b{article_num}\.—',
                    rf'\b{article_num}\. —',
                    # Special cases
                    rf'Article\s+{article_num}\b',
                    rf'\*{article_num}\.',
                    rf'\[{article_num}\.',
                    # Omitted/Repealed patterns
                    rf'\b{article_num}\.\s+\[?(Omitted|Repealed)',
                    rf'\*\*\*\*\s+{article_num}\.',
                ]
                
                for pattern in patterns:
                    matches = list(re.finditer(pattern, text, re.IGNORECASE))
                    
                    if matches:
                        match = matches[0]
                        # Extract surrounding context
                        start = max(0, match.start() - 50)
                        end = min(len(text), match.end() + 1500)
                        content = text[start:end]
                        
                        # Check if this is the actual article or just a reference
                        # Look for article markers
                        after_text = text[match.end():match.end() + 200]
                        
                        # Check if it's omitted/repealed
                        if re.search(r'(Omitted|Repealed)', after_text, re.IGNORECASE):
                            # Still add it with omitted status
                            article_text = f"[Article {article_num} has been omitted/repealed]"
                            title = f"[Omitted/Repealed]"
                            found_articles.append({
                                'article_id': f'ART_{article_num}',
                                'article_number': f'Article {article_num}',
                                'article_title': title,
                                'article_text': article_text,
                                'part_number': '',
                                'part_title': ''
                            })
                            print(f"✓ Found (Omitted/Repealed)")
                            found = True
                            break
                        
                        # Try to extract meaningful content
                        # Find next article boundary
                        next_article = re.search(r'\n\d+\.\s+[A-Z]', after_text)
                        if next_article:
                            end_offset = next_article.start()
                        else:
                            end_offset = 1000
                        
                        article_content = after_text[:end_offset]
                        
                        if article_content and len(article_content.strip()) > 20:
                            # Split title and text
                            if '—' in article_content[:200]:
                                parts = article_content.split('—', 1)
                                title = clean_text(parts[0])
                                article_text = clean_text(parts[1] if len(parts) > 1 else article_content)
                            else:
                                lines = article_content.split('\n', 1)
                                title = clean_text(lines[0])
                                article_text = clean_text(lines[1] if len(lines) > 1 else article_content)
                            
                            # Clean title
                            title = re.sub(rf'^[\*\[]?{article_num}[\.\]]*\s*[—\-]*\s*', '', title)
                            
                            if article_text and len(article_text) > 15:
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

print(f"\n{'='*80}")
print(f"📊 Results:")
print(f"   • Searched for: {len(MISSING)} articles")
print(f"   • Found: {len(found_articles)} articles")
print(f"   • Still missing: {len(MISSING) - len(found_articles)} articles")

if found_articles:
    # Load existing CSV
    df_existing = pd.read_csv(CSV_FILE)
    
    # Remove any existing entries for these article numbers (in case of duplicates)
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

print(f"{'='*80}\n")
