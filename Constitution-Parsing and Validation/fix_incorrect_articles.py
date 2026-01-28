"""
Fix incorrectly extracted articles (especially Articles 1, 2, 3)
"""

import pandas as pd
import pdfplumber
import re

PDF_FILE = "constitution_of_india.pdf"
CSV_FILE = "constitution_articles.csv"

print("="*80)
print("🔧 FIXING INCORRECTLY EXTRACTED ARTICLES")
print("="*80)

# Load existing CSV
df = pd.read_csv(CSV_FILE)

# Articles to fix with their expected content
articles_to_verify = {
    1: "India, that is Bharat, shall be a Union of States",
    2: "Parliament may by law admit into the Union, or establish, new States",
    3: "Parliament may by law.*form a new State",
    4: "Laws made under articles 2 and 3"
}

fixes_needed = []

print("\n🔍 Checking articles 1-10 for correctness...\n")

for art_num in range(1, 11):
    art_entry = df[df['article_id'] == f'ART_{art_num}']
    if len(art_entry) > 0:
        art = art_entry.iloc[0]
        text = art['article_text']
        
        if art_num in articles_to_verify:
            expected = articles_to_verify[art_num]
            if not re.search(expected, text, re.IGNORECASE):
                print(f"❌ Article {art_num} - INCORRECT")
                print(f"   Current title: {art['article_title']}")
                print(f"   Current text (first 100): {text[:100]}...")
                fixes_needed.append(art_num)
            else:
                print(f"✅ Article {art_num} - Correct")
        else:
            print(f"⚪ Article {art_num} - Not verified")

# Now extract the correct content for articles that need fixing
if fixes_needed:
    print(f"\n🔨 Fixing {len(fixes_needed)} incorrect articles...\n")
    
    with pdfplumber.open(PDF_FILE) as pdf:
        for art_num in fixes_needed:
            print(f"Extracting correct content for Article {art_num}...")
            
            # Search pages 32-45 (early articles are here)
            found = False
            for page_num in range(32, 45):
                page = pdf.pages[page_num]
                text = page.extract_text()
                
                if not text:
                    continue
                
                # Look for this specific article
                patterns = [
                    rf'\b{art_num}\.\s+[A-Z]',
                    rf'\b{art_num}\.—',
                    rf'\n{art_num}\. ',
                ]
                
                for pattern in patterns:
                    match = re.search(pattern, text)
                    if match:
                        # Extract content
                        start_pos = match.start()
                        
                        # Find the next article or end of section
                        next_art = re.search(r'\n\d+\.\s+[A-Z]', text[start_pos + 10:])
                        if next_art:
                            end_pos = start_pos + 10 + next_art.start()
                        else:
                            end_pos = min(len(text), start_pos + 1500)
                        
                        content = text[start_pos:end_pos]
                        
                        # Parse title and text
                        if '—' in content[:300] or '.—' in content[:100]:
                            # Standard format with em-dash
                            parts = re.split(r'[\.—]—', content, 1)
                            if len(parts) < 2:
                                parts = content.split('—', 1)
                            
                            first_line = parts[0].strip()
                            # Remove article number from title
                            title = re.sub(rf'^{art_num}\s*[\.—]*\s*', '', first_line)
                            article_text = parts[1].strip() if len(parts) > 1 else content
                        else:
                            # Try to split by period after article number
                            lines = content.split('\n')
                            first_line = lines[0] if lines else content[:200]
                            title = re.sub(rf'^{art_num}\s*\.\s*', '', first_line).strip()
                            article_text = '\n'.join(lines[1:]).strip() if len(lines) > 1 else content
                        
                        # Clean up
                        def clean_text(t):
                            t = re.sub(r'\s+', ' ', t)
                            return t.strip()
                        
                        title = clean_text(title)[:500]
                        article_text = clean_text(article_text)[:10000]
                        
                        # Determine part
                        part_num = ""
                        part_title = ""
                        if art_num <= 4:
                            part_num = "Part I"
                            part_title = "The Union and its Territory"
                        
                        # Update in dataframe
                        idx = df[df['article_id'] == f'ART_{art_num}'].index[0]
                        df.at[idx, 'article_title'] = title
                        df.at[idx, 'article_text'] = article_text
                        df.at[idx, 'part_number'] = part_num
                        df.at[idx, 'part_title'] = part_title
                        
                        print(f"   ✓ Fixed Article {art_num}")
                        print(f"     Title: {title[:80]}...")
                        print(f"     Text: {article_text[:100]}...")
                        found = True
                        break
                
                if found:
                    break
            
            if not found:
                print(f"   ⚠️  Could not find correct content for Article {art_num}")
    
    # Save updated CSV
    df.to_csv(CSV_FILE, index=False, encoding='utf-8', quoting=1)
    print(f"\n✅ Updated CSV saved")

else:
    print(f"\n✅ No fixes needed - all checked articles are correct!")

print(f"\n{'='*80}\n")
