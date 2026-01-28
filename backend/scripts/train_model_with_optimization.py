#!/usr/bin/env python3
"""
Script to train the Random Forest outcome prediction model with hyperparameter optimization
This script includes GridSearchCV for finding optimal hyperparameters.
Use this for full training on all 500 records.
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
from sklearn.model_selection import StratifiedKFold, cross_val_score, GridSearchCV
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import joblib
import json
from datetime import datetime
from config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def load_cases_from_db(limit=None):
    """Load cases from MongoDB"""
    logger.info("Connecting to MongoDB...")
    client = MongoClient(settings.MONGODB_URI)
    db = client[settings.MONGODB_DATABASE]
    cases_collection = db.cases
    
    query = {}
    if limit:
        cases = list(cases_collection.find(query).limit(limit))
    else:
        cases = list(cases_collection.find(query))
    
    logger.info(f"Loaded {len(cases)} cases from database")
    client.close()
    return cases

def prepare_features(cases):
    """Prepare features and target from cases"""
    logger.info("Preparing features...")
    
    # Extract features
    data = []
    for case in cases:
        # Skip cases without required fields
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
    logger.info(f"Prepared {len(df)} valid cases with complete data")
    
    return df

def get_top_provisions(df, n=20):
    """Get top N most frequent articles and sections"""
    # Count article frequencies
    article_counts = {}
    for articles in df["articles_mentioned"]:
        for article in articles:
            article_counts[article] = article_counts.get(article, 0) + 1
    
    top_articles = sorted(article_counts.items(), key=lambda x: x[1], reverse=True)[:n]
    top_articles = [a[0] for a in top_articles]
    
    # Count section frequencies
    section_counts = {}
    for sections in df["sections_mentioned"]:
        for section in sections:
            section_counts[section] = section_counts.get(section, 0) + 1
    
    top_sections = sorted(section_counts.items(), key=lambda x: x[1], reverse=True)[:n]
    top_sections = [s[0] for s in top_sections]
    
    logger.info(f"Top {n} articles: {top_articles[:5]}...")
    logger.info(f"Top {n} sections: {top_sections[:5]}...")
    
    return top_articles, top_sections

def engineer_features(df, top_articles, top_sections, encoders=None):
    """Engineer features from raw data"""
    logger.info("Engineering features...")
    
    # Initialize encoders if not provided
    if encoders is None:
        encoders = {
            "category": LabelEncoder(),
            "case_type": LabelEncoder()
        }
        
        # Fit encoders
        encoders["category"].fit(df["category"])
        encoders["case_type"].fit(df["case_type"])
    
    # Encode categorical features
    X = []
    
    for idx, row in df.iterrows():
        features = []
        
        # Encode category
        features.append(encoders["category"].transform([row["category"]])[0])
        
        # Encode case_type
        features.append(encoders["case_type"].transform([row["case_type"]])[0])
        
        # Numeric features
        features.append(row["bench_size"])
        features.append(row["year"])
        
        # Binary features for top articles
        for article in top_articles:
            features.append(1 if article in row["articles_mentioned"] else 0)
        
        # Binary features for top sections
        for section in top_sections:
            features.append(1 if section in row["sections_mentioned"] else 0)
        
        X.append(features)
    
    X = np.array(X)
    logger.info(f"Feature matrix shape: {X.shape}")
    
    return X, encoders

def optimize_hyperparameters(X, y, n_folds=5):
    """Perform hyperparameter optimization using GridSearchCV"""
    logger.info("=" * 60)
    logger.info("Starting Hyperparameter Optimization with GridSearchCV")
    logger.info("=" * 60)
    
    # Define parameter grid for optimization
    param_grid = {
        'n_estimators': [50, 100, 150, 200],
        'max_depth': [5, 10, 15, 20, None],
        'min_samples_split': [2, 5, 10],
        'min_samples_leaf': [1, 2, 4],
        'max_features': ['sqrt', 'log2', None],
        'class_weight': ['balanced', 'balanced_subsample']
    }
    
    logger.info(f"Parameter grid: {param_grid}")
    logger.info(f"Total combinations to test: {np.prod([len(v) for v in param_grid.values()])}")
    
    # Initialize base model
    base_model = RandomForestClassifier(random_state=42, n_jobs=-1)
    
    # Setup GridSearchCV
    skf = StratifiedKFold(n_splits=n_folds, shuffle=True, random_state=42)
    grid_search = GridSearchCV(
        estimator=base_model,
        param_grid=param_grid,
        cv=skf,
        scoring='accuracy',
        n_jobs=-1,
        verbose=2,
        return_train_score=True
    )
    
    # Perform grid search
    logger.info(f"Starting grid search with {n_folds}-fold cross-validation...")
    logger.info("This may take several minutes...")
    
    grid_search.fit(X, y)
    
    # Log results
    logger.info("=" * 60)
    logger.info("Hyperparameter Optimization Results")
    logger.info("=" * 60)
    logger.info(f"Best parameters: {grid_search.best_params_}")
    logger.info(f"Best cross-validation accuracy: {grid_search.best_score_:.4f}")
    logger.info(f"Best model training accuracy: {grid_search.best_estimator_.score(X, y):.4f}")
    
    # Get top 5 parameter combinations
    results_df = pd.DataFrame(grid_search.cv_results_)
    results_df = results_df.sort_values('rank_test_score')
    
    logger.info("\nTop 5 parameter combinations:")
    for idx, row in results_df.head(5).iterrows():
        logger.info(f"  Rank {int(row['rank_test_score'])}: "
                   f"Accuracy={row['mean_test_score']:.4f} (+/- {row['std_test_score']:.4f}), "
                   f"Params={row['params']}")
    
    return grid_search.best_estimator_, grid_search.best_params_, grid_search.best_score_

def train_model_with_cv(model, X, y, n_folds=5):
    """Perform additional cross-validation on the best model"""
    logger.info("=" * 60)
    logger.info("Performing Final Cross-Validation on Best Model")
    logger.info("=" * 60)
    
    skf = StratifiedKFold(n_splits=n_folds, shuffle=True, random_state=42)
    cv_scores = cross_val_score(model, X, y, cv=skf, scoring='accuracy')
    
    logger.info(f"Cross-validation scores: {cv_scores}")
    logger.info(f"Mean CV accuracy: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})")
    
    # Train on full dataset
    logger.info("Training final model on full dataset...")
    model.fit(X, y)
    
    # Get feature importances
    feature_importance = model.feature_importances_
    top_5_indices = np.argsort(feature_importance)[-5:][::-1]
    logger.info("Top 5 feature importances:")
    for i, idx in enumerate(top_5_indices, 1):
        logger.info(f"  {i}. Feature {idx}: {feature_importance[idx]:.4f}")
    
    return model, cv_scores.mean()

def save_model(model, encoders, target_encoder, top_articles, top_sections, accuracy, best_params):
    """Save trained model and metadata"""
    logger.info("=" * 60)
    logger.info("Saving Model and Metadata")
    logger.info("=" * 60)
    
    model_dir = "/app/backend/models/ml"
    os.makedirs(model_dir, exist_ok=True)
    
    # Save model with metadata
    model_data = {
        "model": model,
        "encoders": encoders,
        "target_encoder": target_encoder,
        "top_articles": top_articles,
        "top_sections": top_sections,
        "accuracy": accuracy,
        "best_params": best_params,
        "trained_at": datetime.now().isoformat()
    }
    
    model_path = os.path.join(model_dir, "outcome_predictor.joblib")
    joblib.dump(model_data, model_path)
    logger.info(f"✓ Model saved to {model_path}")
    
    # Save feature config
    feature_config = {
        "top_articles": top_articles,
        "top_sections": top_sections,
        "accuracy": accuracy,
        "best_params": best_params,
        "trained_at": datetime.now().isoformat(),
        "n_features": 2 + 2 + len(top_articles) + len(top_sections)  # category, case_type, bench_size, year + provisions
    }
    
    config_path = os.path.join(model_dir, "feature_config.json")
    with open(config_path, "w") as f:
        json.dump(feature_config, f, indent=2)
    logger.info(f"✓ Feature config saved to {config_path}")
    
    logger.info("Model and configuration saved successfully")

def main(limit=None, optimize=True):
    """Main training pipeline"""
    try:
        logger.info("=" * 60)
        logger.info("Legal Research Assistant - Model Training Pipeline")
        logger.info("=" * 60)
        
        # Load data
        cases = load_cases_from_db(limit=limit)
        
        if len(cases) == 0:
            logger.error("No cases found in database")
            return
        
        # Prepare features
        df = prepare_features(cases)
        
        if len(df) == 0:
            logger.error("No valid cases after filtering")
            return
        
        # Get top provisions
        top_articles, top_sections = get_top_provisions(df, n=20)
        
        # Engineer features
        X, encoders = engineer_features(df, top_articles, top_sections)
        
        # Encode target
        target_encoder = LabelEncoder()
        y = target_encoder.fit_transform(df["decision_outcome"])
        
        logger.info("=" * 60)
        logger.info("Dataset Information")
        logger.info("=" * 60)
        logger.info(f"Total cases: {len(df)}")
        logger.info(f"Features: {X.shape[1]}")
        logger.info(f"Target classes: {target_encoder.classes_}")
        logger.info(f"Target distribution: {dict(zip(target_encoder.classes_, np.bincount(y)))}")
        
        # Train model with or without optimization
        if optimize:
            model, best_params, accuracy = optimize_hyperparameters(X, y)
        else:
            logger.info("Skipping hyperparameter optimization (using default params)")
            model = RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                min_samples_split=5,
                min_samples_leaf=2,
                class_weight='balanced',
                random_state=42,
                n_jobs=-1
            )
            best_params = None
            model, accuracy = train_model_with_cv(model, X, y)
        
        # Save model
        save_model(model, encoders, target_encoder, top_articles, top_sections, accuracy, best_params)
        
        logger.info("=" * 60)
        logger.info("Training Complete!")
        logger.info("=" * 60)
        logger.info(f"Final Model Accuracy: {accuracy:.4f}")
        if best_params:
            logger.info(f"Best Hyperparameters: {best_params}")
        logger.info(f"Model saved to: /app/backend/models/ml/")
        logger.info("=" * 60)
        
    except Exception as e:
        logger.error(f"Error in training: {e}", exc_info=True)
        raise

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Train outcome prediction model with hyperparameter optimization")
    parser.add_argument("--limit", type=int, default=None, help="Limit number of cases for testing")
    parser.add_argument("--no-optimize", action="store_true", help="Skip hyperparameter optimization")
    
    args = parser.parse_args()
    
    if args.limit:
        logger.info(f"Training with {args.limit} cases")
    else:
        logger.info("Training with all cases")
    
    main(limit=args.limit, optimize=not args.no_optimize)
