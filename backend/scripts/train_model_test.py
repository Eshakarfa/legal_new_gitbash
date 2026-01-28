#!/usr/bin/env python3
"""
Test script to verify model training works with a small sample (10 records)
This script uses simplified parameters and no hyperparameter optimization for quick testing
"""
import sys
import os
sys.path.append('/app/backend')

import logging
import pandas as pd
import numpy as np
from pymongo import MongoClient
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import StratifiedKFold, cross_val_score
import joblib
import json
from datetime import datetime
from config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def load_cases_from_db(limit=10):
    """Load limited cases from MongoDB for testing"""
    logger.info("Connecting to MongoDB...")
    client = MongoClient(settings.MONGODB_URI)
    db = client[settings.MONGODB_DATABASE]
    cases_collection = db.cases
    
    cases = list(cases_collection.find({}).limit(limit))
    
    logger.info(f"Loaded {len(cases)} cases from database")
    client.close()
    return cases

def prepare_features(cases):
    """Prepare features and target from cases"""
    logger.info("Preparing features...")
    
    data = []
    for case in cases:
        if not case.get("decision_outcome") or not case.get("category") or not case.get("case_type"):
            continue
        
        data.append({
            "category": case.get("category", ""),
            "case_type": case.get("case_type", ""),
            "bench_size": case.get("bench_size", 2),
            "year": case.get("year", 2020),
            "articles_mentioned": case.get("articles_mentioned", []),
            "sections_mentioned": case.get("sections_mentioned", []),
            "decision_outcome": case.get("decision_outcome", "")
        })
    
    df = pd.DataFrame(data)
    logger.info(f"Prepared {len(df)} valid cases")
    
    return df

def get_top_provisions(df, n=10):
    """Get top N most frequent articles and sections (reduced for test)"""
    article_counts = {}
    for articles in df["articles_mentioned"]:
        for article in articles:
            article_counts[article] = article_counts.get(article, 0) + 1
    
    top_articles = sorted(article_counts.items(), key=lambda x: x[1], reverse=True)[:n]
    top_articles = [a[0] for a in top_articles] if top_articles else []
    
    section_counts = {}
    for sections in df["sections_mentioned"]:
        for section in sections:
            section_counts[section] = section_counts.get(section, 0) + 1
    
    top_sections = sorted(section_counts.items(), key=lambda x: x[1], reverse=True)[:n]
    top_sections = [s[0] for s in top_sections] if top_sections else []
    
    logger.info(f"Top articles: {top_articles}")
    logger.info(f"Top sections: {top_sections}")
    
    return top_articles, top_sections

def engineer_features(df, top_articles, top_sections):
    """Engineer features from raw data"""
    logger.info("Engineering features...")
    
    encoders = {
        "category": LabelEncoder(),
        "case_type": LabelEncoder()
    }
    
    encoders["category"].fit(df["category"])
    encoders["case_type"].fit(df["case_type"])
    
    X = []
    
    for idx, row in df.iterrows():
        features = []
        features.append(encoders["category"].transform([row["category"]])[0])
        features.append(encoders["case_type"].transform([row["case_type"]])[0])
        features.append(row["bench_size"])
        features.append(row["year"])
        
        for article in top_articles:
            features.append(1 if article in row["articles_mentioned"] else 0)
        
        for section in top_sections:
            features.append(1 if section in row["sections_mentioned"] else 0)
        
        X.append(features)
    
    X = np.array(X)
    logger.info(f"Feature matrix shape: {X.shape}")
    
    return X, encoders

def test_train_model(X, y):
    """Train a simple model for testing"""
    logger.info("Training test model...")
    
    # Use simple parameters for quick testing
    model = RandomForestClassifier(
        n_estimators=10,  # Reduced for speed
        max_depth=5,      # Reduced for speed
        min_samples_split=2,
        min_samples_leaf=1,
        random_state=42,
        n_jobs=-1
    )
    
    # Train on the small dataset
    model.fit(X, y)
    
    # Calculate training accuracy
    train_accuracy = model.score(X, y)
    logger.info(f"Training accuracy: {train_accuracy:.4f}")
    
    return model, train_accuracy

def save_test_model(model, encoders, target_encoder, top_articles, top_sections, accuracy):
    """Save test model"""
    logger.info("Saving test model...")
    
    model_dir = "/app/backend/models/ml_test"
    os.makedirs(model_dir, exist_ok=True)
    
    model_data = {
        "model": model,
        "encoders": encoders,
        "target_encoder": target_encoder,
        "top_articles": top_articles,
        "top_sections": top_sections,
        "accuracy": accuracy,
        "best_params": {"note": "Test model - no optimization"},
        "trained_at": datetime.now().isoformat()
    }
    
    model_path = os.path.join(model_dir, "outcome_predictor_test.joblib")
    joblib.dump(model_data, model_path)
    logger.info(f"✓ Test model saved to {model_path}")
    
    feature_config = {
        "top_articles": top_articles,
        "top_sections": top_sections,
        "accuracy": accuracy,
        "trained_at": datetime.now().isoformat(),
        "n_features": 2 + 2 + len(top_articles) + len(top_sections),
        "note": "Test model trained on 10 records"
    }
    
    config_path = os.path.join(model_dir, "feature_config_test.json")
    with open(config_path, "w") as f:
        json.dump(feature_config, f, indent=2)
    logger.info(f"✓ Test config saved to {config_path}")

def main():
    """Main test training pipeline"""
    try:
        logger.info("=" * 60)
        logger.info("TEST MODE: Training on 10 records")
        logger.info("=" * 60)
        
        # Load 10 cases
        cases = load_cases_from_db(limit=10)
        
        if len(cases) == 0:
            logger.error("No cases found in database")
            return
        
        # Prepare features
        df = prepare_features(cases)
        
        if len(df) < 2:
            logger.error(f"Not enough valid cases (found {len(df)}, need at least 2)")
            return
        
        # Get top provisions (reduced number for test)
        top_articles, top_sections = get_top_provisions(df, n=10)
        
        # Engineer features
        X, encoders = engineer_features(df, top_articles, top_sections)
        
        # Encode target
        target_encoder = LabelEncoder()
        y = target_encoder.fit_transform(df["decision_outcome"])
        
        logger.info("=" * 60)
        logger.info("Test Dataset Information")
        logger.info("=" * 60)
        logger.info(f"Total cases: {len(df)}")
        logger.info(f"Features: {X.shape[1]}")
        logger.info(f"Target classes: {target_encoder.classes_}")
        logger.info(f"Target distribution: {dict(zip(target_encoder.classes_, np.bincount(y)))}")
        
        # Train test model
        model, accuracy = test_train_model(X, y)
        
        # Save test model
        save_test_model(model, encoders, target_encoder, top_articles, top_sections, accuracy)
        
        logger.info("=" * 60)
        logger.info("✓ TEST TRAINING COMPLETE!")
        logger.info("=" * 60)
        logger.info(f"Test Model Accuracy: {accuracy:.4f}")
        logger.info(f"Model saved to: /app/backend/models/ml_test/")
        logger.info("=" * 60)
        logger.info("\nThis test confirms the training pipeline works correctly.")
        logger.info("You can now run the full training with hyperparameter optimization")
        logger.info("using: python train_model_with_optimization.py")
        logger.info("=" * 60)
        
    except Exception as e:
        logger.error(f"Error in test training: {e}", exc_info=True)
        raise

if __name__ == "__main__":
    main()
