"""
Constitution CSV Cleaning Script
Cleans and validates the constitution_articles.csv file
"""

import pandas as pd
import re
import unicodedata

def clean_text(text):
    """Deep clean text content."""
    if pd.isna(text) or text == '':
        return ''
    
    text = str(text)
    
    # Normalize unicode characters
    text = unicodedata.normalize('NFKC', text)
    
    # Remove any null bytes
    text = text.replace('\x00', '')
    
    # Fix common Unicode issues
    text = text.replace('\u200b', '')  # Zero-width space
    text = text.replace('\u200c', '')  # Zero-width non-joiner
    text = text.replace('\u200d', '')  # Zero-width joiner
    text = text.replace('\ufeff', '')  # Zero-width no-break space
    
    # Normalize whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove leading/trailing whitespace
    text = text.strip()
    
    # Fix multiple periods
    text = re.sub(r'\.{3,}', '...', text)
    
    # Fix spaces before punctuation
    text = re.sub(r'\s+([.,;:!?])', r'\1', text)
    
    # Ensure space after punctuation
    text = re.sub(r'([.,;:!?])([A-Z])', r'\1 \2', text)
    
    return text


def extract_article_sort_key(article_id):
    """
    Extract sorting key from article_id.
    Returns tuple: (type_order, number, variant)
    """
    if article_id == 'PREAMBLE':
        return (0, 0, '')
    elif article_id.startswith('ART_'):
        num_str = article_id.replace('ART_', '')
        # Extract base number and variant (e.g., '21A' -> 21, 'A')
        match = re.match(r'(\d+)([A-Z]*)', num_str)
        if match:
            base_num = int(match.group(1))
            variant = match.group(2)
            return (1, base_num, variant)
        return (1, 9999, '')
    elif article_id.startswith('SCHEDULE_'):
        num_str = article_id.replace('SCHEDULE_', '')
        try:
            return (2, int(num_str), '')
        except:
            return (2, 99, '')
    return (3, 0, '')


def validate_article_id(article_id):
    """Validate article_id format."""
    if article_id == 'PREAMBLE':
        return True
    elif article_id.startswith('ART_'):
        num_str = article_id.replace('ART_', '')
        match = re.match(r'^\d+[A-Z]?$', num_str)
        return match is not None
    elif article_id.startswith('SCHEDULE_'):
        num_str = article_id.replace('SCHEDULE_', '')
        return num_str.isdigit() and 1 <= int(num_str) <= 12
    return False


def clean_constitution_csv(input_file, output_file):
    """Main cleaning function."""
    
    print("="*80)
    print("🧹 CLEANING CONSTITUTION CSV")
    print("="*80)
    
    # Load CSV
    print(f"\n📂 Loading {input_file}...")
    df = pd.read_csv(input_file)
    initial_count = len(df)
    print(f"   Initial rows: {initial_count}")
    
    # 1. Remove duplicates
    print("\n1️⃣  Removing duplicates...")
    df_before = len(df)
    df = df.drop_duplicates(subset=['article_id'], keep='first')
    removed = df_before - len(df)
    if removed > 0:
        print(f"   ✓ Removed {removed} duplicate entries")
    else:
        print(f"   ✓ No duplicates found")
    
    # 2. Validate article IDs
    print("\n2️⃣  Validating article IDs...")
    invalid_ids = []
    for idx, row in df.iterrows():
        if not validate_article_id(row['article_id']):
            invalid_ids.append(idx)
    
    if invalid_ids:
        print(f"   ⚠️  Removing {len(invalid_ids)} entries with invalid article_id")
        df = df.drop(invalid_ids)
    else:
        print(f"   ✓ All article IDs are valid")
    
    # 3. Clean all text fields
    print("\n3️⃣  Cleaning text fields...")
    text_fields = ['article_number', 'article_title', 'article_text', 'part_number', 'part_title']
    
    for field in text_fields:
        print(f"   Cleaning {field}...")
        df[field] = df[field].apply(clean_text)
    
    print(f"   ✓ All text fields cleaned")
    
    # 4. Fill null values in part_number and part_title
    print("\n4️⃣  Filling null values...")
    df['part_number'] = df['part_number'].fillna('')
    df['part_title'] = df['part_title'].fillna('')
    print(f"   ✓ Null values replaced with empty strings")
    
    # 5. Validate required fields are not empty
    print("\n5️⃣  Validating required fields...")
    required_fields = ['article_id', 'article_number', 'article_text']
    empty_rows = []
    
    for idx, row in df.iterrows():
        for field in required_fields:
            if pd.isna(row[field]) or str(row[field]).strip() == '':
                empty_rows.append(idx)
                break
    
    if empty_rows:
        print(f"   ⚠️  Removing {len(empty_rows)} entries with empty required fields")
        df = df.drop(empty_rows)
    else:
        print(f"   ✓ All required fields have content")
    
    # 6. Remove entries with very short article_text
    print("\n6️⃣  Removing entries with insufficient content...")
    short_entries = df[df['article_text'].str.len() < 15].index
    if len(short_entries) > 0:
        print(f"   ⚠️  Removing {len(short_entries)} entries with text <15 characters")
        df = df.drop(short_entries)
    else:
        print(f"   ✓ All entries have sufficient content")
    
    # 7. Sort entries properly
    print("\n7️⃣  Sorting entries...")
    df['_sort_key'] = df['article_id'].apply(extract_article_sort_key)
    df = df.sort_values('_sort_key')
    df = df.drop('_sort_key', axis=1)
    print(f"   ✓ Entries sorted: Preamble → Articles (1-395) → Schedules (1-12)")
    
    # 8. Reset index
    df = df.reset_index(drop=True)
    
    # 9. Ensure proper column order
    print("\n8️⃣  Ensuring proper column order...")
    column_order = ['article_id', 'article_number', 'article_title', 'article_text', 'part_number', 'part_title']
    df = df[column_order]
    print(f"   ✓ Columns ordered correctly")
    
    # 10. Save cleaned CSV
    print(f"\n💾 Saving cleaned CSV to {output_file}...")
    df.to_csv(output_file, index=False, encoding='utf-8', quoting=1)
    
    final_count = len(df)
    removed_total = initial_count - final_count
    
    print(f"\n{'='*80}")
    print(f"✅ CLEANING COMPLETE")
    print(f"{'='*80}")
    print(f"\n📊 Summary:")
    print(f"   Initial rows: {initial_count}")
    print(f"   Final rows: {final_count}")
    print(f"   Removed: {removed_total}")
    print(f"\n   Breakdown:")
    
    preamble_count = len(df[df['article_id'] == 'PREAMBLE'])
    articles_count = len(df[df['article_id'].str.startswith('ART_')])
    schedules_count = len(df[df['article_id'].str.startswith('SCHEDULE_')])
    
    print(f"   • Preamble: {preamble_count}")
    print(f"   • Articles: {articles_count}")
    print(f"   • Schedules: {schedules_count}")
    
    # Get unique article numbers
    articles = df[df['article_id'].str.startswith('ART_')]
    article_nums = set()
    for _, row in articles.iterrows():
        num_str = row['article_id'].replace('ART_', '')
        match = re.match(r'(\d+)', num_str)
        if match:
            article_nums.add(int(match.group(1)))
    
    print(f"\n   📈 Article Coverage:")
    print(f"   • Unique articles: {len(article_nums)}/395 ({len(article_nums)/395*100:.1f}%)")
    print(f"   • Range: {min(article_nums)} to {max(article_nums)}")
    
    print(f"\n{'='*80}")
    print(f"✅ Clean CSV ready at: {output_file}")
    print(f"{'='*80}\n")
    
    return df


def verify_cleaned_csv(file_path):
    """Verify the cleaned CSV has no issues."""
    
    print("\n🔍 VERIFICATION CHECK")
    print("="*80)
    
    df = pd.read_csv(file_path)
    
    issues = []
    
    # Check 1: No duplicates
    duplicates = df[df.duplicated(subset=['article_id'], keep=False)]
    if len(duplicates) > 0:
        issues.append(f"Found {len(duplicates)} duplicate article IDs")
    
    # Check 2: No nulls in critical fields
    for col in ['article_id', 'article_number', 'article_text']:
        null_count = df[col].isna().sum()
        if null_count > 0:
            issues.append(f"{col} has {null_count} null values")
    
    # Check 3: No very short content
    short = df[df['article_text'].str.len() < 15]
    if len(short) > 0:
        issues.append(f"Found {len(short)} entries with text <15 characters")
    
    # Check 4: Proper ordering
    is_preamble_first = df.iloc[0]['article_id'] == 'PREAMBLE'
    if not is_preamble_first:
        issues.append("Preamble is not first entry")
    
    # Check 5: All schedules present
    schedules = df[df['article_id'].str.startswith('SCHEDULE_')]
    schedule_nums = set()
    for _, row in schedules.iterrows():
        num = row['article_id'].replace('SCHEDULE_', '')
        if num.isdigit():
            schedule_nums.add(int(num))
    
    missing_schedules = set(range(1, 13)) - schedule_nums
    if missing_schedules:
        issues.append(f"Missing schedules: {sorted(missing_schedules)}")
    
    if issues:
        print("❌ VERIFICATION FAILED - Issues found:")
        for issue in issues:
            print(f"   • {issue}")
        return False
    else:
        print("✅ VERIFICATION PASSED")
        print("   • No duplicates")
        print("   • No null values in critical fields")
        print("   • All content is substantial")
        print("   • Proper ordering")
        print("   • All 12 schedules present")
        print("="*80)
        return True


if __name__ == "__main__":
    input_file = "constitution_articles.csv"
    output_file = "constitution_articles.csv"  # Overwrite original
    
    # Create backup first
    import shutil
    import datetime
    
    backup_file = f"constitution_articles_backup_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    print(f"\n💾 Creating backup: {backup_file}")
    shutil.copy(input_file, backup_file)
    
    # Clean the CSV
    df_cleaned = clean_constitution_csv(input_file, output_file)
    
    # Verify the cleaned CSV
    verify_cleaned_csv(output_file)
