"""
Constitution of India PDF Parser - Improved Complete Version
Handles all 395 articles including edge cases and special formatting.
"""

import os
import re
import requests
import pandas as pd
from pathlib import Path
import pdfplumber
from typing import List, Dict, Tuple, Set
from collections import defaultdict

# Configuration
PDF_URL = "https://cdnbbsr.s3waas.gov.in/s380537a945c7aaa788ccfcdf1b99b5d8f/uploads/2024/07/20240716890312078.pdf"
OUTPUT_CSV = "constitution_articles.csv"
PDF_FILE = "constitution_of_india.pdf"

# Page ranges
PREAMBLE_PAGE = 31
ARTICLES_START = 32
ARTICLES_END = 284
SCHEDULES_START = 283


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
    # Normalize whitespace
    text = re.sub(r'\s+', ' ', text)
    # Remove excessive spaces
    text = re.sub(r' +', ' ', text)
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


def extract_full_text_with_context(pdf_path: str) -> Tuple[str, Dict, Dict]:
    """
    Extract full text with part markers and page boundaries.
    Returns: (full_text, part_info_dict, page_boundaries)
    """
    print("\n📖 Extracting full text from PDF...")
    
    full_text = ""
    part_markers = {}  # position -> (part_number, part_title)
    page_boundaries = {}  # page_num -> text_position
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page_num in range(ARTICLES_START, ARTICLES_END):
                if page_num % 50 == 0:
                    print(f"   Processing page {page_num + 1}...")
                
                page = pdf.pages[page_num]
                text = page.extract_text()
                
                if text:
                    # Record page boundary
                    page_boundaries[page_num] = len(full_text)
                    
                    # Check for PART headers
                    for match in re.finditer(r'^PART\s+([IVX]+[A-Z]*)\s*$', text, re.MULTILINE):
                        # Find the part title
                        lines = text[match.end():].split('\n')
                        part_title = ""
                        for line in lines:
                            line = line.strip()
                            if line and not re.match(r'^\d+\.', line) and not line.isupper():
                                part_title = line
                                break
                        
                        if not part_title:
                            # Part title might be in all caps
                            for line in lines:
                                line = line.strip()
                                if line and len(line) > 3:
                                    part_title = line
                                    break
                        
                        part_num = f"Part {match.group(1)}"
                        part_markers[len(full_text) + match.start()] = (part_num, part_title)
                    
                    full_text += text + "\n"
            
            print(f"✅ Extracted {len(full_text)} characters, found {len(part_markers)} parts")
    
    except Exception as e:
        print(f"❌ Error extracting text: {e}")
    
    return full_text, part_markers, page_boundaries


def find_current_part(position: int, part_markers: Dict) -> Tuple[str, str]:
    """Find the current part for a given position in text."""
    current_part = ("", "")
    
    for pos, part_info in sorted(part_markers.items()):
        if pos <= position:
            current_part = part_info
        else:
            break
    
    return current_part


def is_valid_article_marker(text_after: str) -> bool:
    """
    Validate if a number marker is actually an article start.
    Filters out footnotes, amendments, and list items.
    """
    text_after = text_after[:200].strip()
    
    # Skip if empty
    if not text_after:
        return False
    
    # Skip footnote patterns
    footnote_patterns = [
        r'^(Subs\.|Ins\.|Omitted|Added|Repealed)',
        r'^(The\s+words?|Sub-clause|The\s+Constitution)',
        r'^(Art\.|Article)\s+\d+',
        r'^\d+\.\s+[A-Z][a-z]+\.\s*$',  # Short list items
        r'^w\.e\.f\.',
    ]
    
    for pattern in footnote_patterns:
        if re.match(pattern, text_after, re.IGNORECASE):
            return False
    
    # Must start with uppercase or contain a dash/period separator
    if re.match(r'^[A-Z(]', text_after) or '—' in text_after[:100]:
        return True
    
    return False


def extract_all_articles_comprehensive(pdf_path: str) -> List[Dict]:
    """
    Extract ALL articles using comprehensive pattern matching.
    Handles multiple article formats and edge cases.
    """
    print("\n📑 Extracting ALL Articles (Comprehensive Method)...")
    
    # Get full text with context
    full_text, part_markers, page_boundaries = extract_full_text_with_context(pdf_path)
    
    # Dictionary to store articles by number
    articles_dict = {}
    
    # Multiple patterns to catch different article formats
    patterns = [
        # Standard: "123. " or "123A. "
        r'(?:^|\n)(\d+[A-Z]?)\.[ \t]+',
        # With parentheses: "(123) " 
        r'(?:^|\n)\((\d+[A-Z]?)\)[ \t]+',
        # Bold or emphasized: "123.—" or "123. —"
        r'(?:^|\n)(\d+[A-Z]?)\.[ \t]*[—\-][ \t]*',
    ]
    
    all_matches = []
    
    for pattern in patterns:
        for match in re.finditer(pattern, full_text, re.MULTILINE):
            article_num = match.group(1)
            
            # Skip if article number > 395
            base_num_match = re.match(r'(\d+)', article_num)
            if base_num_match:
                base_num = int(base_num_match.group(1))
                if base_num > 395 or base_num < 1:
                    continue
            else:
                continue
            
            # Get text after the marker
            text_after = full_text[match.end():match.end() + 200]
            
            # Validate this is a real article
            if is_valid_article_marker(text_after):
                all_matches.append((article_num, match.start(), match.end()))
    
    # Remove duplicates and sort by position
    seen_positions = {}
    for article_num, start_pos, end_pos in all_matches:
        if article_num not in seen_positions or start_pos < seen_positions[article_num][0]:
            seen_positions[article_num] = (start_pos, end_pos)
    
    valid_articles = [(num, pos[0], pos[1]) for num, pos in seen_positions.items()]
    valid_articles.sort(key=lambda x: x[1])  # Sort by position
    
    print(f"   Found {len(valid_articles)} unique article markers")
    
    # Extract content for each article
    for i, (article_num, start_pos, title_start_pos) in enumerate(valid_articles):
        # Find end position
        if i + 1 < len(valid_articles):
            end_pos = valid_articles[i + 1][1]
        else:
            end_pos = min(len(full_text), start_pos + 5000)
        
        # Extract article content
        article_content = full_text[title_start_pos:end_pos]
        
        # Limit length
        article_content = article_content[:8000]
        
        # Split into title and text
        title_part = ""
        text_part = article_content
        
        # Try to find the separator
        if '—' in article_content[:300]:
            parts = article_content.split('—', 1)
            title_part = parts[0].strip()
            text_part = parts[1].strip() if len(parts) > 1 else article_content
        elif '.-' in article_content[:50]:
            parts = article_content.split('.-', 1)
            title_part = parts[0].strip()
            text_part = parts[1].strip() if len(parts) > 1 else article_content
        else:
            # Try to extract title from first line/sentence
            lines = article_content.split('\n')
            if len(lines) > 0:
                first_line = lines[0].strip()
                if len(first_line) < 200 and first_line:
                    title_part = first_line
                    text_part = '\n'.join(lines[1:]).strip()
        
        # Clean title
        title_part = re.sub(r'^Article\s+\d+[A-Z]?\s*[\.\-—]\s*', '', title_part)
        title_part = re.sub(r'^\d+[A-Z]?\s*[\.\-—]\s*', '', title_part)
        
        # Clean text
        title_part = clean_text(title_part)[:500]
        text_part = clean_text(text_part)
        
        # Get current part
        part_number, part_title = find_current_part(start_pos, part_markers)
        
        # Only add if we have substantial content
        if text_part and len(text_part) > 10:
            articles_dict[article_num] = {
                'article_id': f'ART_{article_num}',
                'article_number': f'Article {article_num}',
                'article_title': title_part if title_part else f'Article {article_num}',
                'article_text': text_part[:10000],
                'part_number': part_number,
                'part_title': part_title
            }
            
            if len(articles_dict) % 50 == 0:
                print(f"      Extracted {len(articles_dict)} articles...")
    
    print(f"✅ Extracted {len(articles_dict)} unique articles")
    
    # Check for missing articles
    article_numbers = set()
    for article_id in articles_dict.keys():
        match = re.match(r'(\d+)', article_id)
        if match:
            article_numbers.add(int(match.group(1)))
    
    missing = []
    for i in range(1, 396):
        if i not in article_numbers:
            missing.append(i)
    
    if missing:
        print(f"\n⚠️  Missing {len(missing)} articles: {missing[:30]}{'...' if len(missing) > 30 else ''}")
    
    return list(articles_dict.values())


def extract_missing_articles_manually(pdf_path: str, missing_article_nums: List[int]) -> List[Dict]:
    """
    Manually extract specific missing articles by searching through pages.
    """
    print(f"\n🔍 Manually searching for {len(missing_article_nums)} missing articles...")
    
    found_articles = []
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for article_num in missing_article_nums:
                # Search through relevant pages
                for page_num in range(ARTICLES_START, ARTICLES_END):
                    page = pdf.pages[page_num]
                    text = page.extract_text()
                    
                    if not text:
                        continue
                    
                    # Look for this specific article with various patterns
                    patterns = [
                        rf'\b{article_num}\.\s+[A-Z(]',
                        rf'\b{article_num}\.—',
                        rf'Article\s+{article_num}\.',
                        rf'\({article_num}\)',
                    ]
                    
                    for pattern in patterns:
                        match = re.search(pattern, text)
                        if match:
                            # Extract content around this position
                            start_pos = match.start()
                            # Find end (next article or end of page)
                            end_match = re.search(r'\n\d+\.', text[start_pos + 10:])
                            if end_match:
                                end_pos = start_pos + 10 + end_match.start()
                            else:
                                end_pos = min(len(text), start_pos + 2000)
                            
                            content = text[start_pos:end_pos]
                            
                            # Split into title and text
                            if '—' in content[:200]:
                                parts = content.split('—', 1)
                                title = clean_text(parts[0])
                                article_text = clean_text(parts[1] if len(parts) > 1 else content)
                            else:
                                lines = content.split('\n', 1)
                                title = clean_text(lines[0])
                                article_text = clean_text(lines[1] if len(lines) > 1 else content)
                            
                            # Clean up title
                            title = re.sub(rf'^\(?{article_num}\)?\s*[\.\-—]*\s*', '', title)
                            
                            if article_text and len(article_text) > 10:
                                found_articles.append({
                                    'article_id': f'ART_{article_num}',
                                    'article_number': f'Article {article_num}',
                                    'article_title': title[:500] if title else f'Article {article_num}',
                                    'article_text': article_text[:10000],
                                    'part_number': '',
                                    'part_title': ''
                                })
                                print(f"   ✓ Found Article {article_num}")
                                break
                    
                    if found_articles and found_articles[-1]['article_id'] == f'ART_{article_num}':
                        break
    
    except Exception as e:
        print(f"❌ Error in manual extraction: {e}")
    
    print(f"✅ Manually found {len(found_articles)} additional articles")
    return found_articles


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
        
        # Remove duplicates
        df = df.drop_duplicates(subset=['article_id'], keep='first')
        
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
        article_nums = set()
        for _, row in articles.iterrows():
            num_str = row['article_id'].replace('ART_', '')
            match = re.match(r'(\d+)', num_str)
            if match:
                article_nums.add(int(match.group(1)))
        
        article_nums = sorted(article_nums)
        
        print(f"\n{'='*80}")
        print(f"📊 FINAL CONSTITUTION DATASET SUMMARY")
        print(f"{'='*80}")
        print(f"\n✅ Total Entries: {len(df)}")
        print(f"   • Preamble: {preamble_count}")
        print(f"   • Articles: {article_count} (covering {len(article_nums)} unique article numbers)")
        print(f"   • Schedules: {schedule_count}/12")
        
        print(f"\n📈 Article Coverage:")
        if article_nums:
            print(f"   • Range: Article {min(article_nums)} to Article {max(article_nums)}")
            print(f"   • Unique articles: {len(article_nums)}/395")
            print(f"   • Coverage: {len(article_nums)/395*100:.1f}%")
            
            # Find missing
            missing = []
            for i in range(1, 396):
                if i not in article_nums:
                    missing.append(i)
            
            if missing:
                print(f"   • Missing: {len(missing)} articles")
                print(f"   • Missing list: {missing[:50]}{'...' if len(missing) > 50 else ''}")
        
        print(f"\n{'='*80}")
        print(f"✅ Dataset ready at: {csv_path}")
        print(f"{'='*80}\n")
        
        return missing if 'missing' in locals() else []
        
    except Exception as e:
        print(f"❌ Validation error: {e}")
        return []


def main():
    """Main function."""
    print("="*80)
    print("🇮🇳 Constitution of India Parser - IMPROVED COMPLETE VERSION")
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
    articles = extract_all_articles_comprehensive(PDF_FILE)
    all_data.extend(articles)
    
    # Generate initial CSV and check for missing
    if all_data:
        generate_csv(all_data, OUTPUT_CSV)
        missing = validate_and_report(OUTPUT_CSV)
        
        # Try to find missing articles manually
        if missing:
            print(f"\n🔍 Attempting to find {len(missing)} missing articles manually...")
            additional_articles = extract_missing_articles_manually(PDF_FILE, missing[:50])
            if additional_articles:
                all_data.extend(additional_articles)
    
    # Extract ALL Schedules
    schedules = extract_all_schedules(PDF_FILE)
    all_data.extend(schedules)
    
    # Generate final CSV
    if all_data:
        if generate_csv(all_data, OUTPUT_CSV):
            validate_and_report(OUTPUT_CSV)
    else:
        print("\n❌ No data extracted")


if __name__ == "__main__":
    main()
