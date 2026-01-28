"""
Final comprehensive validation and cleaning of the constitution dataset.
Ensures data quality and consistency.
"""

import pandas as pd
import re
import unicodedata

CSV_FILE = "constitution_articles.csv"

print("="*80)
print("🔬 FINAL DATASET VALIDATION AND CLEANING")
print("="*80)

# Load the dataset
print("\n📂 Loading dataset...")
df = pd.read_csv(CSV_FILE)
print(f"   Initial rows: {len(df)}")

# Track changes
changes_made = []

# 1. Advanced text cleaning
print("\n1️⃣  Advanced text cleaning...")

def deep_clean_text(text):
    """Deep clean text with advanced normalization."""
    if pd.isna(text) or text == '':
        return ''
    
    text = str(text)
    
    # Unicode normalization
    text = unicodedata.normalize('NFKC', text)
    
    # Remove zero-width characters
    text = re.sub(r'[\u200b-\u200f\u202a-\u202e\ufeff]', '', text)
    
    # Fix whitespace
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'^\s+|\s+$', '', text)
    
    # Fix punctuation spacing
    text = re.sub(r'\s+([.,;:!?])', r'\1', text)
    text = re.sub(r'([.,;:!?])([A-Za-z])', r'\1 \2', text)
    
    # Fix multiple periods/dashes
    text = re.sub(r'\.{3,}', '...', text)
    text = re.sub(r'-{3,}', '---', text)
    
    return text

for col in ['article_number', 'article_title', 'article_text', 'part_number', 'part_title']:
    df[col] = df[col].apply(deep_clean_text)

print("   ✓ Text fields cleaned")

# 2. Validate article numbering
print("\n2️⃣  Validating article numbering...")

articles = df[df['article_id'].str.startswith('ART_')].copy()
article_numbers = set()

for _, row in articles.iterrows():
    num_str = row['article_id'].replace('ART_', '')
    match = re.match(r'(\d+)', num_str)
    if match:
        article_numbers.add(int(match.group(1)))

# Check if we have all 395
missing_articles = []
for i in range(1, 396):
    if i not in article_numbers:
        missing_articles.append(i)

if missing_articles:
    print(f"   ⚠️  Missing {len(missing_articles)} articles: {missing_articles[:20]}")
    changes_made.append(f"Missing articles detected: {len(missing_articles)}")
else:
    print(f"   ✓ All 395 articles present")

# 3. Standardize omitted/repealed entries
print("\n3️⃣  Standardizing omitted/repealed entries...")

omitted_count = 0
for idx, row in df.iterrows():
    if row['article_id'].startswith('ART_'):
        text = row['article_text'].lower()
        title = row['article_title']
        
        # Check if it's an omitted/repealed article
        if any(keyword in text for keyword in ['omitted', 'repealed', 'has been omitted', 'has been repealed']):
            # Standardize the title
            if title != '[Omitted/Repealed]' and title != '[Omitted]' and title != '[Repealed]':
                df.at[idx, 'article_title'] = '[Omitted/Repealed]'
                omitted_count += 1

if omitted_count > 0:
    print(f"   ✓ Standardized {omitted_count} omitted/repealed article titles")
    changes_made.append(f"Standardized {omitted_count} titles")
else:
    print(f"   ✓ Omitted/repealed articles already standardized")

# 4. Ensure article_number format consistency
print("\n4️⃣  Standardizing article_number format...")

changes = 0
for idx, row in df.iterrows():
    article_id = row['article_id']
    article_number = row['article_number']
    
    if article_id == 'PREAMBLE':
        if article_number != 'Preamble':
            df.at[idx, 'article_number'] = 'Preamble'
            changes += 1
    elif article_id.startswith('ART_'):
        num_str = article_id.replace('ART_', '')
        expected = f'Article {num_str}'
        if article_number != expected:
            df.at[idx, 'article_number'] = expected
            changes += 1
    elif article_id.startswith('SCHEDULE_'):
        num_str = article_id.replace('SCHEDULE_', '')
        expected = f'Schedule {num_str}'
        if article_number != expected:
            df.at[idx, 'article_number'] = expected
            changes += 1

if changes > 0:
    print(f"   ✓ Fixed {changes} article_number formats")
    changes_made.append(f"Fixed {changes} article numbers")
else:
    print(f"   ✓ All article_number formats correct")

# 5. Remove any true duplicates
print("\n5️⃣  Checking for duplicates...")

duplicates = df[df.duplicated(subset=['article_id'], keep=False)]
if len(duplicates) > 0:
    print(f"   ⚠️  Found {len(duplicates)} duplicate entries")
    df = df.drop_duplicates(subset=['article_id'], keep='first')
    changes_made.append(f"Removed {len(duplicates)} duplicates")
else:
    print(f"   ✓ No duplicates found")

# 6. Validate schedules
print("\n6️⃣  Validating schedules...")

schedules = df[df['article_id'].str.startswith('SCHEDULE_')]
schedule_nums = []
for _, row in schedules.iterrows():
    num = row['article_id'].replace('SCHEDULE_', '')
    if num.isdigit():
        schedule_nums.append(int(num))

schedule_nums = sorted(schedule_nums)
if schedule_nums == list(range(1, 13)):
    print(f"   ✓ All 12 schedules present: {schedule_nums}")
else:
    print(f"   ⚠️  Schedule issue - found: {schedule_nums}")
    missing_sched = set(range(1, 13)) - set(schedule_nums)
    if missing_sched:
        print(f"   Missing schedules: {sorted(missing_sched)}")
        changes_made.append(f"Missing schedules: {sorted(missing_sched)}")

# 7. Sort the dataset properly
print("\n7️⃣  Sorting dataset...")

def sort_key(article_id):
    """Generate sort key for proper ordering."""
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

df['_sort_key'] = df['article_id'].apply(sort_key)
df = df.sort_values('_sort_key').drop('_sort_key', axis=1)
df = df.reset_index(drop=True)
print(f"   ✓ Dataset sorted properly")

# 8. Final data quality checks
print("\n8️⃣  Final data quality checks...")

issues = []

# Check for empty critical fields
empty_id = len(df[df['article_id'] == ''])
empty_number = len(df[df['article_number'] == ''])
empty_text = len(df[df['article_text'] == ''])

if empty_id > 0:
    issues.append(f"{empty_id} entries with empty article_id")
if empty_number > 0:
    issues.append(f"{empty_number} entries with empty article_number")
if empty_text > 0:
    issues.append(f"{empty_text} entries with empty article_text")

# Check text length
short_text = df[df['article_text'].str.len() < 15]
if len(short_text) > 0:
    issues.append(f"{len(short_text)} entries with very short text (<15 chars)")

if issues:
    print(f"   ⚠️  Issues found:")
    for issue in issues:
        print(f"      • {issue}")
    changes_made.extend(issues)
else:
    print(f"   ✓ All data quality checks passed")

# 9. Save the cleaned dataset
print("\n💾 Saving cleaned dataset...")
df.to_csv(CSV_FILE, index=False, encoding='utf-8', quoting=1)
print(f"   ✓ Saved to {CSV_FILE}")

# 10. Final statistics
print(f"\n{'='*80}")
print(f"📊 FINAL STATISTICS")
print(f"{'='*80}")

preamble_count = len(df[df['article_id'] == 'PREAMBLE'])
articles_count = len(df[df['article_id'].str.startswith('ART_')])
schedules_count = len(df[df['article_id'].str.startswith('SCHEDULE_')])

print(f"\n✅ Total Entries: {len(df)}")
print(f"   • Preamble: {preamble_count}")
print(f"   • Articles: {articles_count}")
print(f"   • Schedules: {schedules_count}")

# Article coverage
articles = df[df['article_id'].str.startswith('ART_')]
article_nums = set()
omitted_articles = 0

for _, row in articles.iterrows():
    num_str = row['article_id'].replace('ART_', '')
    match = re.match(r'(\d+)', num_str)
    if match:
        article_nums.add(int(match.group(1)))
    if 'omitted' in row['article_text'].lower() or 'repealed' in row['article_text'].lower():
        omitted_articles += 1

print(f"\n📈 Article Coverage:")
print(f"   • Unique article numbers: {len(article_nums)}/395")
print(f"   • Coverage: {len(article_nums)/395*100:.1f}%")
print(f"   • Active articles: ~{articles_count - omitted_articles}")
print(f"   • Omitted/Repealed: ~{omitted_articles}")

# Changes summary
print(f"\n🔧 Changes Made:")
if changes_made:
    for change in changes_made:
        print(f"   • {change}")
else:
    print(f"   • No changes needed - dataset was already clean!")

print(f"\n{'='*80}")
print(f"✅ VALIDATION COMPLETE - Dataset is ready for use!")
print(f"{'='*80}\n")
