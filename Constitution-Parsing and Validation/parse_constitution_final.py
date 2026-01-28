"""
Constitution of India PDF Parser - Final Complete Version
Uses advanced text extraction to capture ALL 395 articles.
"""

import os
import re
import requests
import pandas as pd
from pathlib import Path
import pdfplumber
from typing import List, Dict, Tuple

# Configuration
PDF_URL = "https://cdnbbsr.s3waas.gov.in/s380537a945c7aaa788ccfcdf1b99b5d8f/uploads/2024/07/20240716890312078.pdf"
OUTPUT_CSV = "constitution_articles.csv"
PDF_FILE = "constitution_of_india.pdf"

# Page ranges
PREAMBLE_PAGE = 31  # Page 32 (0-indexed)
ARTICLES_START = 32  # Page 33 onwards
ARTICLES_END = 284    # Include temporary provisions (up to page 284)
SCHEDULES_START = 283  # Schedules start at page 284


def download_pdf(url: str, output_path: str) -> bool:
    """Download the Constitution PDF from the given URL."""
    print(f"📥 Downloading Constitution PDF...")
    try:
        if not os.path.exists(output_path):
            response = requests.get(url, timeout=60)
            response.raise_for_status()
            with open(output_path, 'wb') as f:
                f.write(response.content)
            print(f"✅ PDF downloaded successfully")
        else:
            print(f"✅ PDF file already exists")
        return True
    except Exception as e:
        print(f"❌ Error downloading PDF: {e}")
        return False


def clean_text(text: str) -> str:
    """Clean extracted text."""
    if not text:
        return ""
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def extract_preamble(pdf_path: str) -> Dict:
    """Extract the Preamble."""
    print("\n📜 Extracting Preamble...")
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            page = pdf.pages[PREAMBLE_PAGE]
            text = page.extract_text()
            
            if not text or "WE, THE PEOPLE OF INDIA" not in text:
                return None
            
            preamble_match = re.search(
                r'(WE, THE PEOPLE OF INDIA,.*?OURSELVES THIS CONSTITUTION\.)',
                text,
                re.DOTALL
            )
            
            if not preamble_match:
                return None
            
            preamble_text = clean_text(preamble_match.group(1))
            print(f"✅ Preamble extracted ({len(preamble_text)} characters)")
            
            return {
                'article_id': 'PREAMBLE',
                'article_number': 'Preamble',
                'article_title': 'Preamble of the Constitution',
                'article_text': preamble_text,
                'part_number': '',
                'part_title': ''
            }
    
    except Exception as e:
        print(f"❌ Error extracting preamble: {e}")
        return None


def extract_full_text_with_markers(pdf_path: str) -> Tuple[str, Dict]:
    """
    Extract full text from article pages with part markers.
    Returns: (full_text, part_info_dict)
    """
    print("\n📖 Extracting full text from PDF...")
    
    full_text = ""
    part_markers = {}  # position -> (part_number, part_title)
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page_num in range(ARTICLES_START, ARTICLES_END):
                if page_num % 50 == 0:
                    print(f"   Processing page {page_num + 1}...")
                
                page = pdf.pages[page_num]
                text = page.extract_text()
                
                if text:
                    # Check for PART headers in this page
                    for match in re.finditer(r'^PART\s+([IVX]+[A-Z]*)\s*$', text, re.MULTILINE):
                        # Find the part title (next non-empty line)
                        lines = text[match.end():].split('\n')
                        part_title = ""
                        for line in lines:
                            line = line.strip()
                            if line and not re.match(r'^\d+\.', line):
                                part_title = line
                                break
                        
                        part_num = f"Part {match.group(1)}"
                        part_markers[len(full_text) + match.start()] = (part_num, part_title)
                    
                    full_text += text + "\n"
            
            print(f"✅ Extracted {len(full_text)} characters, found {len(part_markers)} parts")
    
    except Exception as e:
        print(f"❌ Error extracting text: {e}")
    
    return full_text, part_markers


def find_current_part(position: int, part_markers: Dict) -> Tuple[str, str]:
    """Find the current part for a given position in text."""
    current_part = ("", "")
    
    for pos, part_info in sorted(part_markers.items()):
        if pos <= position:
            current_part = part_info
        else:
            break
    
    return current_part


def extract_all_articles_advanced(pdf_path: str) -> List[Dict]:
    """
    Extract ALL articles using advanced pattern matching.
    """
    print("\n📑 Extracting ALL Articles (Advanced Method)...")
    
    # Get full text with part markers
    full_text, part_markers = extract_full_text_with_markers(pdf_path)
    
    articles = {}
    
    # Find all article positions
    # More flexible pattern: article number followed by period, then either:
    # 1. A space or newline
    # 2. An uppercase letter (start of title)
    article_pattern = r'(?:^|\n)(\d+[A-Z]?)\.(?:\s+|(?=[A-Z]))'
    
    print("   Finding all article positions...")
    article_matches = list(re.finditer(article_pattern, full_text, re.MULTILINE))
    
    print(f"   Found {len(article_matches)} potential articles")
    
    valid_articles = []
    
    for match in article_matches:
        article_num = match.group(1)
        
        # Filter out footnotes - check what comes after the number
        start_pos = match.end()
        next_100_chars = full_text[start_pos:start_pos + 100].strip()
        
        # Skip if this looks like a footnote
        if re.match(r'^(Subs\.|Ins\.|Omitted|Added|The\s+words?|Sub-clause|The\s+Constitution|Paragraph)', next_100_chars, re.IGNORECASE):
            continue
        
        # Skip if looks like a list item (common in schedules)
        # Pattern: "33. Theatres" or "45. Banking" (very short after period)
        if re.match(r'^[A-Z][a-z]+\.\s*$', next_100_chars):
            continue
        
        # Skip article numbers > 395
        if article_num.replace('A', '').replace('B', '').replace('C', '').replace('D', '').isdigit():
            base_num = int(article_num.replace('A', '').replace('B', '').replace('C', '').replace('D', ''))
            if base_num > 395:
                continue
        
        valid_articles.append((article_num, match.start(), match.end()))
    
    print(f"   Processing {len(valid_articles)} valid articles...")
    
    # Extract content for each article
    for i, (article_num, start_pos, title_start_pos) in enumerate(valid_articles):
        # Find end position (start of next article or end of text)
        if i + 1 < len(valid_articles):
            end_pos = valid_articles[i + 1][1]
        else:
            end_pos = len(full_text)
        
        # Extract article content
        article_content = full_text[title_start_pos:end_pos]
        
        # Split into title and text based on "—" or ".—"
        if '—' in article_content:
            parts = article_content.split('—', 1)
            title_part = parts[0].strip()
            text_part = parts[1].strip() if len(parts) > 1 else ""
        else:
            # No separator found, first sentence might be title
            sentences = article_content.split('.')
            if len(sentences) >= 2:
                title_part = sentences[0].strip()
                text_part = '.'.join(sentences[1:]).strip()
            else:
                title_part = article_content[:100].strip()
                text_part = article_content.strip()
        
        # Clean title - remove "Article XX." prefix if present
        title_part = re.sub(r'^Article\s+\d+[A-Z]?\s*[\.\-—]\s*', '', title_part)
        
        # Clean text - limit length
        title_part = clean_text(title_part)
        text_part = clean_text(text_part)
        
        # Get current part
        part_number, part_title = find_current_part(start_pos, part_markers)
        
        # Only add if we have substantial content
        if text_part and len(text_part) > 15:
            articles[article_num] = {
                'article_id': f'ART_{article_num}',
                'article_number': f'Article {article_num}',
                'article_title': title_part[:500],  # Limit title length
                'article_text': text_part[:10000],  # Limit text length
                'part_number': part_number,
                'part_title': part_title
            }
            
            if len(articles) % 50 == 0:
                print(f"      Extracted {len(articles)} articles...")
    
    print(f"✅ Extracted {len(articles)} unique articles")
    
    return list(articles.values())


def extract_all_schedules(pdf_path: str) -> List[Dict]:
    """Extract all 12 schedules."""
    print("\n📋 Extracting All 12 Schedules...")
    
    schedules = {}
    
    schedule_info = {
        '1': (283, 'FIRST'),
        '2': (293, 'SECOND'),
        '3': (299, 'THIRD'),
        '4': (303, 'FOURTH'),
        '5': (306, 'FIFTH'),
        '6': (310, 'SIXTH'),
        '7': (340, 'SEVENTH'),
        '8': (355, 'EIGHTH'),
        '9': (357, 'NINTH'),
        '10': (375, 'TENTH'),
        '11': (379, 'ELEVENTH'),
        '12': (380, 'TWELFTH')
    }
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for schedule_num, (start_page, word) in schedule_info.items():
                # Search around the expected page
                for page_num in range(max(0, start_page), min(start_page + 5, len(pdf.pages))):
                    page = pdf.pages[page_num]
                    text = page.extract_text()
                    
                    if not text:
                        continue
                    
                    # Look for this specific schedule
                    pattern = rf'\[?{word}\s+SCHEDULE\]?'
                    
                    if re.search(pattern, text.upper()):
                        if schedule_num in schedules:
                            break
                        
                        # Extract content
                        lines = text.split('\n')
                        schedule_title = None
                        schedule_content = []
                        
                        for idx, line in enumerate(lines):
                            if word in line.upper() and 'SCHEDULE' in line.upper():
                                schedule_title = line.strip()
                                
                                # Collect content
                                for j in range(idx + 1, min(idx + 100, len(lines))):
                                    content_line = lines[j].strip()
                                    if content_line:
                                        schedule_content.append(content_line)
                                
                                break
                        
                        if schedule_title:
                            content_text = clean_text(' '.join(schedule_content))
                            
                            schedules[schedule_num] = {
                                'article_id': f'SCHEDULE_{schedule_num}',
                                'article_number': f'Schedule {schedule_num}',
                                'article_title': schedule_title,
                                'article_text': content_text[:5000],
                                'part_number': '',
                                'part_title': ''
                            }
                            
                            print(f"   ✓ Schedule {schedule_num}")
                            break
            
            print(f"✅ Extracted {len(schedules)}/12 schedules")
            
            if len(schedules) < 12:
                missing = set([str(i) for i in range(1, 13)]) - set(schedules.keys())
                print(f"   ⚠️  Missing: {', '.join(sorted(missing, key=int))}")
    
    except Exception as e:
        print(f"❌ Error extracting schedules: {e}")
    
    return list(schedules.values())


def generate_csv(data: List[Dict], output_path: str) -> bool:
    """Generate CSV file."""
    print(f"\n💾 Generating CSV...")
    
    try:
        df = pd.DataFrame(data)
        
        required_columns = ['article_id', 'article_number', 'article_title', 'article_text', 'part_number', 'part_title']
        for col in required_columns:
            if col not in df.columns:
                df[col] = ''
        
        df = df[required_columns]
        df.to_csv(output_path, index=False, encoding='utf-8', quoting=1)
        
        print(f"✅ CSV generated successfully")
        return True
    
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def validate_and_report(csv_path: str):
    """Validate and display detailed report."""
    print(f"\n🔍 Validation & Analysis...")
    
    try:
        df = pd.read_csv(csv_path)
        
        preamble_count = len(df[df['article_id'] == 'PREAMBLE'])
        articles = df[df['article_id'].str.startswith('ART_')]
        article_count = len(articles)
        schedule_count = len(df[df['article_id'].str.startswith('SCHEDULE_')])
        
        # Extract unique article numbers
        article_nums = []
        for aid in articles['article_id']:
            num_str = aid.replace('ART_', '')
            base_num = re.match(r'(\d+)', num_str)
            if base_num:
                article_nums.append(int(base_num.group(1)))
        
        article_nums = sorted(set(article_nums))
        
        print(f"\n{'='*80}")
        print(f"📊 FINAL CONSTITUTION DATASET SUMMARY")
        print(f"{'='*80}")
        print(f"\n✅ Total Entries: {len(df)}")
        print(f"   • Preamble: {preamble_count}")
        print(f"   • Articles: {article_count} (covering {len(article_nums)} unique article numbers)")
        print(f"   • Schedules: {schedule_count}/12")
        
        print(f"\n📈 Article Coverage:")
        print(f"   • Range: Article {min(article_nums)} to Article {max(article_nums)}")
        print(f"   • Unique articles: {len(article_nums)}/395")
        print(f"   • Coverage: {len(article_nums)/395*100:.1f}%")
        
        # Check for common articles
        important_articles = [1, 14, 19, 21, 32, 51, 52, 54, 72, 76, 110, 123, 124, 142, 148, 226, 352, 356, 368, 370]
        present = [a for a in important_articles if a in article_nums]
        print(f"   • Key articles present: {len(present)}/{len(important_articles)}")
        
        # List schedules
        schedules = df[df['article_id'].str.startswith('SCHEDULE_')].sort_values('article_id')
        print(f"\n📋 Schedules:")
        for _, row in schedules.iterrows():
            schedule_num = row['article_id'].replace('SCHEDULE_', '')
            print(f"   ✓ Schedule {schedule_num}")
        
        # Check preamble
        if preamble_count > 0:
            preamble = df[df['article_id'] == 'PREAMBLE'].iloc[0]
            print(f"\n📜 Preamble: {len(preamble['article_text'])} characters")
        
        print(f"\n{'='*80}")
        print(f"✅ Dataset ready at: {csv_path}")
        print(f"{'='*80}\n")
        
    except Exception as e:
        print(f"❌ Validation error: {e}")


def main():
    """Main function."""
    print("="*80)
    print("🇮🇳 Constitution of India Parser - FINAL COMPLETE VERSION")
    print("="*80)
    
    # Download PDF
    if not download_pdf(PDF_URL, PDF_FILE):
        return
    
    all_data = []
    
    # Extract Preamble
    preamble = extract_preamble(PDF_FILE)
    if preamble:
        all_data.append(preamble)
    
    # Extract ALL Articles
    articles = extract_all_articles_advanced(PDF_FILE)
    all_data.extend(articles)
    
    # Extract ALL Schedules
    schedules = extract_all_schedules(PDF_FILE)
    all_data.extend(schedules)
    
    # Generate CSV
    if all_data:
        if generate_csv(all_data, OUTPUT_CSV):
            validate_and_report(OUTPUT_CSV)
    else:
        print("\n❌ No data extracted")


if __name__ == "__main__":
    main()
