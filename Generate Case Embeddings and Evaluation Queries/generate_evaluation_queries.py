#!/usr/bin/env python3
"""
Generate evaluation queries for testing and evaluating retrieval quality.
Creates evaluation_queries.csv with labeled test queries.
"""

import csv
import pandas as pd

# Evaluation queries with their relevant cases
EVALUATION_QUERIES = [
    # Semantic queries (natural language case descriptions)
    {
        'query_id': 1,
        'query_text': 'Appeal challenging conviction under Section 302 IPC where accused claims self-defence and right of private defence',
        'relevant_case_ids': 'SC_1980_0898|SC_2015_0013|SC_2015_0021',
        'query_type': 'semantic'
    },
    {
        'query_id': 2,
        'query_text': 'Constitutional validity of Aadhaar scheme and questions about fundamental right to privacy',
        'relevant_case_ids': 'SC_2017_4161|SC_2018_494',
        'query_type': 'semantic'
    },
    {
        'query_id': 3,
        'query_text': 'Writ petition challenging arbitrary detention and violation of personal liberty under Article 21',
        'relevant_case_ids': 'SC_2017_4161|SC_1978_0597|SC_1996_0416',
        'query_type': 'semantic'
    },
    {
        'query_id': 4,
        'query_text': 'Challenge to laws criminalizing consensual relations between adults on grounds of equality and dignity',
        'relevant_case_ids': 'SC_2018_4321|SC_2013_0001',
        'query_type': 'semantic'
    },
    {
        'query_id': 5,
        'query_text': 'Public interest litigation challenging religious practices that discriminate against women in places of worship',
        'relevant_case_ids': 'SC_2018_0243',
        'query_type': 'semantic'
    },
    {
        'query_id': 6,
        'query_text': 'Cases involving interpretation of fundamental rights in the context of state surveillance and data protection',
        'relevant_case_ids': 'SC_2017_4161|SC_2018_494|SC_1978_0597',
        'query_type': 'semantic'
    },
    {
        'query_id': 7,
        'query_text': 'Constitutional challenge to government schemes requiring biometric identification for access to welfare benefits',
        'relevant_case_ids': 'SC_2018_494|SC_2017_4161',
        'query_type': 'semantic'
    },
    {
        'query_id': 8,
        'query_text': 'Death penalty constitutional validity deterrence effect mitigating circumstances under Section 302 IPC',
        'relevant_case_ids': 'SC_1980_0898|SC_2015_0013|SC_2011_1290',
        'query_type': 'semantic'
    },
    {
        'query_id': 9,
        'query_text': 'Right to die with dignity euthanasia living will end-of-life decisions',
        'relevant_case_ids': 'SC_2011_1290|SC_2018_0909',
        'query_type': 'semantic'
    },
    
    # Keyword queries (specific terms and provisions)
    {
        'query_id': 10,
        'query_text': 'Article 21 right to privacy fundamental right constitutional validity',
        'relevant_case_ids': 'SC_2017_4161|SC_2018_494|SC_1978_0597',
        'query_type': 'keyword'
    },
    {
        'query_id': 11,
        'query_text': 'Section 377 IPC consensual same-sex relations decriminalization',
        'relevant_case_ids': 'SC_2018_4321|SC_2013_0001',
        'query_type': 'keyword'
    },
    {
        'query_id': 12,
        'query_text': 'Article 14 Article 15 gender discrimination equality',
        'relevant_case_ids': 'SC_2018_0243|SC_2017_4161|SC_2018_4321',
        'query_type': 'keyword'
    },
    {
        'query_id': 13,
        'query_text': 'Aadhaar biometric surveillance privacy data protection',
        'relevant_case_ids': 'SC_2018_494|SC_2017_4161',
        'query_type': 'keyword'
    },
    {
        'query_id': 14,
        'query_text': 'Article 25 religious freedom temple entry women',
        'relevant_case_ids': 'SC_2018_0243|SC_2017_4609',
        'query_type': 'keyword'
    },
    {
        'query_id': 15,
        'query_text': 'nine-judge bench constitutional interpretation privacy',
        'relevant_case_ids': 'SC_2017_4161|SC_2007_0001',
        'query_type': 'keyword'
    },
    {
        'query_id': 16,
        'query_text': 'Article 19 Article 21 dignity liberty autonomy',
        'relevant_case_ids': 'SC_2017_4161|SC_2018_4321|SC_1978_0597',
        'query_type': 'keyword'
    },
    {
        'query_id': 17,
        'query_text': 'Section 302 IPC murder circumstantial evidence conviction',
        'relevant_case_ids': 'SC_1980_0898|SC_2015_0013|SC_2015_0021',
        'query_type': 'keyword'
    },
    
    # Provision-based queries (specific legal provisions)
    {
        'query_id': 18,
        'query_text': 'Article 14 equality before law',
        'relevant_case_ids': 'SC_2017_4161|SC_2018_494|SC_2018_4321|SC_2018_0243|SC_1992_0477',
        'query_type': 'provision'
    },
    {
        'query_id': 19,
        'query_text': 'Article 21 right to life and personal liberty',
        'relevant_case_ids': 'SC_2017_4161|SC_2018_494|SC_2018_4321|SC_1978_0597|SC_1996_0416',
        'query_type': 'provision'
    },
    {
        'query_id': 20,
        'query_text': 'Article 19 freedom of speech and expression',
        'relevant_case_ids': 'SC_2017_4161|SC_2015_167|SC_1978_0597',
        'query_type': 'provision'
    },
    {
        'query_id': 21,
        'query_text': 'Section 377 Indian Penal Code',
        'relevant_case_ids': 'SC_2018_4321|SC_2013_0001',
        'query_type': 'provision'
    },
    {
        'query_id': 22,
        'query_text': 'Article 15 prohibition of discrimination',
        'relevant_case_ids': 'SC_2018_4321|SC_2018_0243|SC_1992_0477',
        'query_type': 'provision'
    },
    {
        'query_id': 23,
        'query_text': 'Article 25 freedom of conscience and religion',
        'relevant_case_ids': 'SC_2018_0243|SC_2017_4609|SC_2019_0009',
        'query_type': 'provision'
    },
    {
        'query_id': 24,
        'query_text': 'Section 302 Indian Penal Code murder',
        'relevant_case_ids': 'SC_1980_0898|SC_2015_0013|SC_2015_0021|SC_2015_0025',
        'query_type': 'provision'
    },
    {
        'query_id': 25,
        'query_text': 'Article 32 writ jurisdiction Supreme Court',
        'relevant_case_ids': 'SC_1973_1461|SC_2017_4161|SC_1978_0597',
        'query_type': 'provision'
    },
]

def validate_case_ids(queries, cases_df):
    """
    Validate that all case IDs in queries exist in the dataset.
    
    Args:
        queries: List of query dictionaries
        cases_df: DataFrame with supreme court cases
    
    Returns:
        List of validated queries (with corrected case IDs if needed)
    """
    valid_case_ids = set(cases_df['case_id'].tolist())
    validated_queries = []
    
    print("\nValidating case IDs...")
    
    for query in queries:
        case_ids = query['relevant_case_ids'].split('|')
        valid_ids = [cid for cid in case_ids if cid in valid_case_ids]
        
        if len(valid_ids) < len(case_ids):
            invalid_ids = [cid for cid in case_ids if cid not in valid_case_ids]
            print(f"  ⚠️  Query {query['query_id']}: Invalid case IDs: {invalid_ids}")
            
            # Try to find similar cases from the dataset
            if not valid_ids:
                # If no valid IDs, assign some relevant ones based on query content
                print(f"     Attempting to find relevant cases...")
                valid_ids = find_relevant_cases(query, cases_df)
        
        if valid_ids:
            query['relevant_case_ids'] = '|'.join(valid_ids)
            validated_queries.append(query)
            print(f"  ✅ Query {query['query_id']}: {len(valid_ids)} relevant cases")
        else:
            print(f"  ❌ Query {query['query_id']}: No valid cases found, skipping")
    
    return validated_queries

def find_relevant_cases(query, cases_df, max_cases=3):
    """
    Find relevant cases for a query by searching summaries.
    
    Args:
        query: Query dictionary
        cases_df: DataFrame with cases
        max_cases: Maximum number of cases to return
    
    Returns:
        List of case IDs
    """
    query_text = query['query_text'].lower()
    query_type = query['query_type']
    
    # Extract key terms from query
    key_terms = []
    
    if 'privacy' in query_text:
        key_terms.append('privacy')
    if 'aadhaar' in query_text:
        key_terms.append('aadhaar')
    if '377' in query_text or 'section 377' in query_text:
        key_terms.append('377')
    if 'sabarimala' in query_text or 'temple' in query_text and 'women' in query_text:
        key_terms.append('sabarimala')
    if 'article 14' in query_text:
        key_terms.append('article 14')
    if 'article 21' in query_text:
        key_terms.append('article 21')
    if 'article 19' in query_text:
        key_terms.append('article 19')
    
    # Search for matching cases
    relevant_cases = []
    
    for _, row in cases_df.iterrows():
        case_text = f"{row['case_title']} {row['case_summary']} {row['judgment_summary']} {row['articles_mentioned']}".lower()
        
        matches = sum(1 for term in key_terms if term in case_text)
        
        if matches > 0:
            relevant_cases.append((row['case_id'], matches))
    
    # Sort by number of matches and return top cases
    relevant_cases.sort(key=lambda x: x[1], reverse=True)
    return [case_id for case_id, _ in relevant_cases[:max_cases]]

def generate_evaluation_csv(output_csv):
    """
    Generate evaluation queries CSV file.
    
    Args:
        output_csv: Path to output file
    """
    print("="*60)
    print("Evaluation Queries Generator")
    print("="*60)
    
    # Read cases dataset
    cases_csv = '/app/data/supreme_court_cases.csv'
    print(f"\nReading cases from {cases_csv}...")
    cases_df = pd.read_csv(cases_csv, encoding='utf-8')
    print(f"Found {len(cases_df)} cases")
    
    # Validate and process queries
    validated_queries = validate_case_ids(EVALUATION_QUERIES, cases_df)
    
    # Write to CSV
    print(f"\nWriting queries to {output_csv}...")
    with open(output_csv, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['query_id', 'query_text', 'relevant_case_ids', 'query_type'])
        
        for query in validated_queries:
            writer.writerow([
                query['query_id'],
                query['query_text'],
                query['relevant_case_ids'],
                query['query_type']
            ])
    
    # Summary statistics
    print(f"\n{'='*60}")
    print("SUMMARY")
    print(f"{'='*60}")
    print(f"Total queries created: {len(validated_queries)}")
    
    # Count by type
    type_counts = {}
    for query in validated_queries:
        qtype = query['query_type']
        type_counts[qtype] = type_counts.get(qtype, 0) + 1
    
    for qtype, count in type_counts.items():
        print(f"  {qtype.capitalize()} queries: {count}")
    
    print(f"Output file: {output_csv}")
    print(f"{'='*60}")

def main():
    """
    Main function to generate evaluation queries.
    """
    output_csv = '/app/data/evaluation_queries.csv'
    
    try:
        generate_evaluation_csv(output_csv)
        print("\n✅ Evaluation queries generated successfully!")
    except Exception as e:
        print(f"\n❌ Error during generation: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
