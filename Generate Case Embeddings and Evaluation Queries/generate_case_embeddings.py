#!/usr/bin/env python3
"""
Generate InLegalBERT embeddings for Supreme Court cases.
Creates case_embeddings.csv with pre-computed embeddings for semantic search.
Uses law-ai/InLegalBERT model for Indian legal domain-specific embeddings.
"""

import os
import csv
import torch
import pandas as pd
from datetime import datetime
from transformers import AutoTokenizer, AutoModel
from tqdm import tqdm
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def load_legal_bert_model():
    """
    Load InLegalBERT model and tokenizer from HuggingFace.
    """
    print("Loading InLegalBERT model...")
    model_name = "law-ai/InLegalBERT"
    
    # Get HuggingFace token from environment
    hf_token = os.getenv('HUGGINGFACE_TOKEN')
    
    tokenizer = AutoTokenizer.from_pretrained(model_name, token=hf_token)
    model = AutoModel.from_pretrained(model_name, token=hf_token)
    
    # Set model to evaluation mode
    model.eval()
    
    # Move to GPU if available
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    model = model.to(device)
    
    print(f"Model loaded successfully on {device}")
    return tokenizer, model, device

def generate_embeddings_batch(texts, tokenizer, model, device, max_length=512):
    """
    Generate embeddings for a batch of texts using InLegalBERT.
    
    Args:
        texts: List of text strings
        tokenizer: HuggingFace tokenizer
        model: HuggingFace model
        device: torch device (cpu/cuda)
        max_length: Maximum token length (default 512)
    
    Returns:
        numpy array of embeddings (batch_size, 768)
    """
    # Tokenize texts
    encoded = tokenizer(
        texts,
        padding=True,
        truncation=True,
        max_length=max_length,
        return_tensors='pt'
    )
    
    # Move to device
    encoded = {key: val.to(device) for key, val in encoded.items()}
    
    # Generate embeddings
    with torch.no_grad():
        outputs = model(**encoded)
        # Use [CLS] token embedding (first token)
        embeddings = outputs.last_hidden_state[:, 0, :]
        
        # L2 normalization for cosine similarity
        embeddings = torch.nn.functional.normalize(embeddings, p=2, dim=1)
    
    return embeddings.cpu().numpy()

def serialize_embedding(embedding):
    """
    Convert numpy array to string representation.
    
    Args:
        embedding: numpy array of shape (768,)
    
    Returns:
        String representation like "[0.123, -0.456, ...]"
    """
    values = ','.join([f"{val:.6f}" for val in embedding])
    return f"[{values}]"

def process_cases(input_csv, output_csv, batch_size=8):
    """
    Process all cases and generate embeddings.
    
    Args:
        input_csv: Path to supreme_court_cases.csv
        output_csv: Path to output case_embeddings.csv
        batch_size: Number of cases to process at once
    """
    # Load the model
    tokenizer, model, device = load_legal_bert_model()
    
    # Read input CSV
    print(f"\nReading cases from {input_csv}...")
    df = pd.read_csv(input_csv, encoding='utf-8')
    print(f"Found {len(df)} cases")
    
    # Prepare data
    case_ids = []
    combined_texts = []
    
    for _, row in df.iterrows():
        case_id = row['case_id']
        case_summary = str(row['case_summary']) if pd.notna(row['case_summary']) else ""
        judgment_summary = str(row['judgment_summary']) if pd.notna(row['judgment_summary']) else ""
        
        # Combine summaries
        combined_text = f"{case_summary} {judgment_summary}".strip()
        
        case_ids.append(case_id)
        combined_texts.append(combined_text)
    
    # Process in batches
    print(f"\nGenerating embeddings in batches of {batch_size}...")
    all_embeddings = []
    
    for i in tqdm(range(0, len(combined_texts), batch_size)):
        batch_texts = combined_texts[i:i+batch_size]
        batch_embeddings = generate_embeddings_batch(
            batch_texts, tokenizer, model, device
        )
        all_embeddings.extend(batch_embeddings)
        
        # Clear cache every 50 batches to manage memory
        if (i // batch_size) % 50 == 0 and i > 0:
            torch.cuda.empty_cache() if torch.cuda.is_available() else None
    
    # Create output CSV
    print(f"\nWriting embeddings to {output_csv}...")
    timestamp = datetime.now().isoformat()
    
    with open(output_csv, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['case_id', 'embedding_vector', 'embedding_model', 'created_at'])
        
        for case_id, embedding in zip(case_ids, all_embeddings):
            embedding_str = serialize_embedding(embedding)
            writer.writerow([
                case_id,
                embedding_str,
                'InLegalBERT',
                timestamp
            ])
    
    # Summary statistics
    print(f"\n{'='*60}")
    print("SUMMARY")
    print(f"{'='*60}")
    print(f"Total cases processed: {len(case_ids)}")
    print(f"Embedding dimensions: 768")
    print(f"Model used: InLegalBERT (law-ai/InLegalBERT)")
    print(f"Output file: {output_csv}")
    print(f"Timestamp: {timestamp}")
    print(f"{'='*60}")

def main():
    """
    Main function to generate case embeddings.
    """
    input_csv = '/app/data/supreme_court_cases.csv'
    output_csv = '/app/data/case_embeddings.csv'
    
    print("="*60)
    print("InLegalBERT Case Embeddings Generator")
    print("="*60)
    
    try:
        process_cases(input_csv, output_csv, batch_size=8)
        print("\n✅ Embedding generation completed successfully!")
    except Exception as e:
        print(f"\n❌ Error during processing: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
