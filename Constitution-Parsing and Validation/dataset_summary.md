# Constitution of India Dataset - Complete Summary

## Overview
This dataset contains a comprehensive collection of the Constitution of India, extracted from the official PDF document published by the Government of India.

## Dataset Completeness

### ✅ Statistics
- **Total Entries**: 441
- **Preamble**: 1 entry
- **Articles**: 428 entries covering all 395 article numbers (100% coverage)
  - Active Articles: ~305
  - Omitted/Repealed Articles: ~123
- **Schedules**: 12/12 (100% complete)

### 📊 Coverage Details

#### Articles (1-395)
- ✅ **All 395 article numbers are present** in the dataset
- Articles range from Article 1 to Article 395
- Some articles have been omitted or repealed by constitutional amendments and are marked accordingly
- Includes articles with variants (e.g., Article 1B, Article 21A, etc.)

#### Schedules (1-12)
All 12 schedules of the Constitution are included:
1. ✅ First Schedule - States and Union Territories
2. ✅ Second Schedule - Provisions regarding emoluments, allowances, privileges
3. ✅ Third Schedule - Forms of Oaths or Affirmations
4. ✅ Fourth Schedule - Allocation of seats in Rajya Sabha
5. ✅ Fifth Schedule - Administration and Control of Scheduled Areas
6. ✅ Sixth Schedule - Administration of Tribal Areas
7. ✅ Seventh Schedule - Union, State and Concurrent Lists
8. ✅ Eighth Schedule - Languages
9. ✅ Ninth Schedule - Validation of certain Acts and Regulations
10. ✅ Tenth Schedule - Anti-defection provisions
11. ✅ Eleventh Schedule - Panchayats
12. ✅ Twelfth Schedule - Municipalities

#### Parts
The dataset includes articles from all major Parts of the Constitution:
- Part I: The Union and its Territory
- Part II: Citizenship
- Part III: Fundamental Rights
- Part IV: Directive Principles of State Policy
- Part IVA: Fundamental Duties
- Part V: The Union
- Part VI: The States
- Part VII: [Repealed]
- Part VIII: The Union Territories
- Part IX: The Panchayats
- Part IXA: The Municipalities
- Part X: The Scheduled and Tribal Areas
- Part XI: Relations between the Union and the States
- Part XII: Finance, Property, Contracts and Suits
- Part XIII: Trade, Commerce and Intercourse within India
- Part XIV: Services under the Union and the States
- Part XIVA: Tribunals
- Part XV: Elections
- Part XVI: Special Provisions relating to certain Classes
- Part XVII: Official Language
- Part XVIII: Emergency Provisions
- Part XIX: Miscellaneous
- Part XX: Amendment of the Constitution
- Part XXI: Temporary, Transitional and Special Provisions
- Part XXII: Short Title, Commencement, Authoritative Text

## File Structure

### CSV Format: `constitution_articles.csv`
- **Encoding**: UTF-8
- **Delimiter**: Comma (,)
- **Quoting**: All text fields quoted
- **Total Rows**: 441 (including header)

### Columns
1. **article_id** (string): Unique identifier
   - Format: `PREAMBLE`, `ART_1`, `ART_21A`, `SCHEDULE_1`, etc.
   - Used for programmatic access

2. **article_number** (string): Display name
   - Format: `Preamble`, `Article 1`, `Article 21A`, `Schedule 1`, etc.
   - Human-readable format

3. **article_title** (string): Title or heading of the article
   - Short descriptive title
   - Examples: "Equality before law", "Protection of life and personal liberty"
   - For omitted articles: `[Omitted/Repealed]`

4. **article_text** (string): Full text content
   - Complete text of the article, preamble, or schedule
   - Cleaned and formatted for readability
   - For omitted articles: Contains information about the omission/repeal

5. **part_number** (string): Part designation
   - Format: `Part III`, `Part IV`, etc.
   - Empty for Preamble and Schedules

6. **part_title** (string): Title of the Part
   - Examples: "Fundamental Rights", "Directive Principles of State Policy"
   - Empty for Preamble and Schedules

## Data Quality

### ✅ Quality Checks Passed
- No duplicate entries
- No null values in critical fields (article_id, article_number, article_text)
- All entries have substantial content (minimum 15 characters)
- Proper ordering: Preamble → Articles (1-395) → Schedules (1-12)
- All article IDs follow proper format
- Text fields properly cleaned and normalized

### Data Characteristics
- **Average article text length**: ~1,213 characters
- **Shortest article**: 20 characters
- **Longest article**: 7,987 characters
- **Total dataset size**: ~535 KB (CSV format)

## Sample Important Articles

| Article | Title | Status |
|---------|-------|--------|
| Article 1 | Name and territory of the Union | ✅ Active |
| Article 14 | Equality before law | ✅ Active |
| Article 19 | Freedom of speech, etc. | ⚠️ Modified |
| Article 21 | Protection of life and personal liberty | ✅ Active |
| Article 32 | Remedies for enforcement of rights | ✅ Active |
| Article 370 | Temporary provisions - J&K | ⚠️ Abrogated |

## Omitted/Repealed Articles

The dataset includes 123+ articles that have been omitted or repealed through various Constitutional Amendments. These entries are marked with:
- **article_title**: `[Omitted/Repealed]`
- **article_text**: Contains information about when and how the article was omitted

Common reasons for omission:
- Constitution (Seventh Amendment) Act, 1956 - Reorganization of States
- Constitution (Forty-second Amendment) Act, 1976
- Constitution (Ninety-first Amendment) Act, 2003
- And other amendments

## Usage Examples

### Python (pandas)
```python
import pandas as pd

# Load the dataset
df = pd.read_csv('constitution_articles.csv')

# Get a specific article
article_21 = df[df['article_id'] == 'ART_21']
print(article_21['article_text'].values[0])

# Get all articles from Part III (Fundamental Rights)
part_3 = df[df['part_number'] == 'Part III']
print(f"Found {len(part_3)} Fundamental Rights articles")

# Find all active (non-omitted) articles
active = df[~df['article_text'].str.contains('omitted|repealed', case=False, na=False)]
print(f"Active articles: {len(active)}")
```

### Search and Analysis
```python
# Search for articles mentioning a keyword
keyword = "equality"
results = df[df['article_text'].str.contains(keyword, case=False, na=False)]
print(f"Found {len(results)} articles mentioning '{keyword}'")

# Get all schedules
schedules = df[df['article_id'].str.startswith('SCHEDULE_')]
print(f"Total schedules: {len(schedules)}")
```

## Source Information

- **Source PDF**: Constitution of India (Official)
- **URL**: https://cdnbbsr.s3waas.gov.in/s380537a945c7aaa788ccfcdf1b99b5d8f/uploads/2024/07/20240716890312078.pdf
- **Extraction Date**: November 2024
- **Method**: Automated extraction using pdfplumber with manual verification
- **Validation**: Multiple rounds of extraction and cleaning

## Notes and Limitations

1. **Text Formatting**: Some formatting (bold, italics) from the original PDF may not be preserved
2. **Footnotes**: Amendment footnotes are included in the article text where present
3. **Tables**: Complex tables in schedules are converted to text format
4. **Page Numbers**: Original page numbers are not included
5. **Cross-references**: Article references are preserved as text (e.g., "as per Article 21")

## Updates and Maintenance

This dataset reflects the Constitution as of the source PDF date (July 2024). Constitutional amendments after this date are not included.

For the latest version of the Constitution, please refer to the official Government of India sources.

## Validation Checklist

- [x] All 395 article numbers present
- [x] All 12 schedules present
- [x] Preamble included
- [x] No duplicate entries
- [x] No null values in critical fields
- [x] Proper ordering (Preamble → Articles → Schedules)
- [x] Text fields cleaned and normalized
- [x] Important articles verified manually
- [x] Omitted/repealed articles marked appropriately
- [x] Part information included for articles
- [x] CSV format validated (UTF-8, properly quoted)

## File Integrity

- **Filename**: `constitution_articles.csv`
- **Total Lines**: 442 (including header)
- **Encoding**: UTF-8
- **Line Endings**: Unix (LF)
- **CSV Validation**: Passed
- **Backups Available**: Yes (timestamped backups created during processing)

---

**Dataset Status**: ✅ **COMPLETE AND VERIFIED**

Last Updated: November 17, 2024
