import logging
from typing import Optional, Dict, List
from datetime import datetime
import numpy as np
import joblib
import os
import json
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import cross_val_score
import pandas as pd

logger = logging.getLogger(__name__)

class AnalyticsService:
    """Service for analytics and predictions on Supreme Court cases"""
    
    def __init__(self, mongo_repository):
        self.mongo_repo = mongo_repository
        self.db = mongo_repository.db
        self.cases_collection = self.db.cases
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.model_dir = os.path.join(base_dir, "models", "ml")
        self.model_path = os.path.join(self.model_dir, "outcome_predictor.joblib")
        self.encoders_path = os.path.join(self.model_dir, "label_encoders.joblib")
        self.feature_config_path = os.path.join(self.model_dir, "feature_config.json")
        os.makedirs(self.model_dir, exist_ok=True)
    
    def _build_filter_query(self, filters: Optional[dict] = None) -> dict:
        """Build MongoDB filter query from analytics filters"""
        query = {}
        
        if not filters:
            return query
        
        if filters.get("category"):
            query["category"] = filters["category"]
        
        if filters.get("case_type"):
            query["case_type"] = filters["case_type"]
        
        if filters.get("decision_outcome"):
            query["decision_outcome"] = filters["decision_outcome"]
        
        # Year range filter
        if filters.get("year_from") or filters.get("year_to"):
            year_filter = {}
            if filters.get("year_from"):
                year_filter["$gte"] = filters["year_from"]
            if filters.get("year_to"):
                year_filter["$lte"] = filters["year_to"]
            query["year"] = year_filter
        
        # Provision filters
        if filters.get("article"):
            query["articles_mentioned"] = filters["article"]
        
        if filters.get("section"):
            query["sections_mentioned"] = filters["section"]
        
        return query
    
    def get_outcome_distribution(self, filters: Optional[dict] = None) -> dict:
        """Get distribution of decision outcomes"""
        try:
            query = self._build_filter_query(filters)
            
            pipeline = [
                {"$match": query},
                {
                    "$group": {
                        "_id": "$decision_outcome",
                        "count": {"$sum": 1}
                    }
                }
            ]
            
            results = list(self.cases_collection.aggregate(pipeline))
            
            # Calculate total and percentages
            total_cases = sum(r["count"] for r in results)
            
            distribution = {}
            for r in results:
                outcome = r["_id"]
                count = r["count"]
                percentage = (count / total_cases * 100) if total_cases > 0 else 0
                distribution[outcome] = {
                    "count": count,
                    "percentage": round(percentage, 1)
                }
            
            return {
                "total_cases": total_cases,
                "filters_applied": filters or {},
                "distribution": distribution
            }
        
        except Exception as e:
            logger.error(f"Error in get_outcome_distribution: {e}")
            raise
    
    def get_cases_by_year(self, filters: Optional[dict] = None) -> dict:
        """Get time series data of cases per year"""
        try:
            query = self._build_filter_query(filters)
            
            pipeline = [
                {"$match": query},
                {
                    "$group": {
                        "_id": {
                            "year": "$year",
                            "outcome": "$decision_outcome"
                        },
                        "count": {"$sum": 1}
                    }
                },
                {"$sort": {"_id.year": 1}}
            ]
            
            results = list(self.cases_collection.aggregate(pipeline))
            
            # Organize data by year
            yearly_data = {}
            for r in results:
                year = r["_id"]["year"]
                outcome = r["_id"]["outcome"]
                count = r["count"]
                
                if year not in yearly_data:
                    yearly_data[year] = {
                        "year": year,
                        "total_cases": 0,
                        "outcome_breakdown": {}
                    }
                
                yearly_data[year]["total_cases"] += count
                yearly_data[year]["outcome_breakdown"][outcome] = count
            
            # Convert to list and sort by year
            yearly_list = sorted(yearly_data.values(), key=lambda x: x["year"])
            
            return {
                "filters_applied": filters or {},
                "yearly_data": yearly_list
            }
        
        except Exception as e:
            logger.error(f"Error in get_cases_by_year: {e}")
            raise
    
    def get_category_statistics(self, filters: Optional[dict] = None) -> dict:
        """Get statistics by case category"""
        try:
            query = self._build_filter_query(filters)
            
            pipeline = [
                {"$match": query},
                {
                    "$group": {
                        "_id": {
                            "category": "$category",
                            "outcome": "$decision_outcome"
                        },
                        "count": {"$sum": 1},
                        "avg_bench_size": {"$avg": "$bench_size"}
                    }
                }
            ]
            
            results = list(self.cases_collection.aggregate(pipeline))
            
            # Organize by category
            category_data = {}
            for r in results:
                category = r["_id"]["category"]
                outcome = r["_id"]["outcome"]
                count = r["count"]
                avg_bench = r["avg_bench_size"]
                
                if category not in category_data:
                    category_data[category] = {
                        "category": category,
                        "total_cases": 0,
                        "outcome_distribution": {},
                        "avg_bench_size": avg_bench,
                        "allowed_count": 0
                    }
                
                category_data[category]["total_cases"] += count
                category_data[category]["outcome_distribution"][outcome] = count
                
                # Track allowed cases for success rate
                if "allowed" in outcome.lower() and "dismissed" not in outcome.lower():
                    category_data[category]["allowed_count"] += count
            
            # Calculate success rates
            category_stats = []
            for cat_data in category_data.values():
                success_rate = 0
                if cat_data["total_cases"] > 0:
                    success_rate = (cat_data["allowed_count"] / cat_data["total_cases"]) * 100
                
                category_stats.append({
                    "category": cat_data["category"],
                    "total_cases": cat_data["total_cases"],
                    "outcome_distribution": cat_data["outcome_distribution"],
                    "avg_bench_size": round(cat_data["avg_bench_size"], 1),
                    "success_rate": round(success_rate, 1)
                })
            
            # Sort by total cases descending
            category_stats.sort(key=lambda x: x["total_cases"], reverse=True)
            
            return {
                "filters_applied": filters or {},
                "category_stats": category_stats
            }
        
        except Exception as e:
            logger.error(f"Error in get_category_statistics: {e}")
            raise
    
    def get_provision_statistics(self, provision_type: str, provision_value: Optional[str] = None) -> dict:
        """Get statistics for specific provisions (Articles or Sections)"""
        try:
            field_name = "articles_mentioned" if provision_type == "article" else "sections_mentioned"
            
            if provision_value:
                # Get statistics for specific provision
                query = {field_name: provision_value}
                
                # Get outcome distribution
                pipeline = [
                    {"$match": query},
                    {
                        "$group": {
                            "_id": "$decision_outcome",
                            "count": {"$sum": 1}
                        }
                    }
                ]
                
                results = list(self.cases_collection.aggregate(pipeline))
                total_cases = sum(r["count"] for r in results)
                outcome_distribution = {r["_id"]: r["count"] for r in results}
                
                # Get yearly trend
                pipeline = [
                    {"$match": query},
                    {
                        "$group": {
                            "_id": "$year",
                            "count": {"$sum": 1}
                        }
                    },
                    {"$sort": {"_id": 1}}
                ]
                
                yearly_results = list(self.cases_collection.aggregate(pipeline))
                yearly_trend = [{"year": r["_id"], "count": r["count"]} for r in yearly_results]
                
                return {
                    "provision": provision_value,
                    "provision_type": provision_type,
                    "total_cases": total_cases,
                    "outcome_distribution": outcome_distribution,
                    "yearly_trend": yearly_trend
                }
            else:
                # Get top provisions
                pipeline = [
                    {"$unwind": f"${field_name}"},
                    {
                        "$group": {
                            "_id": {
                                "provision": f"${field_name}",
                                "outcome": "$decision_outcome"
                            },
                            "count": {"$sum": 1}
                        }
                    }
                ]
                
                results = list(self.cases_collection.aggregate(pipeline))
                
                # Organize by provision
                provision_data = {}
                for r in results:
                    provision = r["_id"]["provision"]
                    outcome = r["_id"]["outcome"]
                    count = r["count"]
                    
                    if provision not in provision_data:
                        provision_data[provision] = {
                            "provision": provision,
                            "cases_count": 0,
                            "allowed_count": 0
                        }
                    
                    provision_data[provision]["cases_count"] += count
                    
                    if "allowed" in outcome.lower() and "dismissed" not in outcome.lower():
                        provision_data[provision]["allowed_count"] += count
                
                # Calculate success rates and sort
                top_provisions = []
                for prov_data in provision_data.values():
                    success_rate = 0
                    if prov_data["cases_count"] > 0:
                        success_rate = (prov_data["allowed_count"] / prov_data["cases_count"]) * 100
                    
                    top_provisions.append({
                        "provision": prov_data["provision"],
                        "cases_count": prov_data["cases_count"],
                        "success_rate": round(success_rate, 1)
                    })
                
                # Sort by count and take top 10
                top_provisions.sort(key=lambda x: x["cases_count"], reverse=True)
                top_provisions = top_provisions[:10]
                
                return {
                    "provision_type": provision_type,
                    "top_provisions": top_provisions
                }
        
        except Exception as e:
            logger.error(f"Error in get_provision_statistics: {e}")
            raise
    
    def get_bench_statistics(self) -> dict:
        """Get statistics about bench sizes and judges"""
        try:
            # Get bench size distribution
            pipeline = [
                {
                    "$group": {
                        "_id": "$bench_size",
                        "count": {"$sum": 1}
                    }
                },
                {"$sort": {"_id": 1}}
            ]
            
            bench_results = list(self.cases_collection.aggregate(pipeline))
            bench_size_distribution = {str(r["_id"]): r["count"] for r in bench_results}
            
            # Calculate average bench size
            total_cases = sum(r["count"] for r in bench_results)
            avg_bench_size = sum(r["_id"] * r["count"] for r in bench_results) / total_cases if total_cases > 0 else 0
            
            # Get most frequent judges
            pipeline = [
                {"$unwind": "$bench_judges"},
                {
                    "$group": {
                        "_id": "$bench_judges",
                        "cases_count": {"$sum": 1}
                    }
                },
                {"$sort": {"cases_count": -1}},
                {"$limit": 10}
            ]
            
            judge_results = list(self.cases_collection.aggregate(pipeline))
            most_frequent_judges = [
                {"judge_name": r["_id"], "cases_count": r["cases_count"]}
                for r in judge_results
            ]
            
            # Get bench size by category
            pipeline = [
                {
                    "$group": {
                        "_id": "$category",
                        "avg_bench_size": {"$avg": "$bench_size"}
                    }
                }
            ]
            
            category_results = list(self.cases_collection.aggregate(pipeline))
            bench_size_by_category = {
                r["_id"]: round(r["avg_bench_size"], 1)
                for r in category_results
            }
            
            return {
                "bench_size_distribution": bench_size_distribution,
                "avg_bench_size": round(avg_bench_size, 1),
                "most_frequent_judges": most_frequent_judges,
                "bench_size_by_category": bench_size_by_category
            }
        
        except Exception as e:
            logger.error(f"Error in get_bench_statistics: {e}")
            raise
    
    def get_dashboard_summary(self) -> dict:
        """Get overview statistics for dashboard homepage"""
        try:
            # Get total cases
            total_cases = self.cases_collection.count_documents({})
            
            # Get date range
            dates_pipeline = [
                {
                    "$group": {
                        "_id": None,
                        "earliest": {"$min": "$date_of_judgment"},
                        "latest": {"$max": "$date_of_judgment"}
                    }
                }
            ]
            date_result = list(self.cases_collection.aggregate(dates_pipeline))
            date_range = {
                "earliest": date_result[0]["earliest"].strftime("%Y-%m-%d") if date_result and date_result[0]["earliest"] else "",
                "latest": date_result[0]["latest"].strftime("%Y-%m-%d") if date_result and date_result[0]["latest"] else ""
            }
            
            # Get overall outcome distribution
            outcome_dist = self.get_outcome_distribution()
            
            # Get most active year
            pipeline = [
                {
                    "$group": {
                        "_id": "$year",
                        "count": {"$sum": 1}
                    }
                },
                {"$sort": {"count": -1}},
                {"$limit": 1}
            ]
            year_result = list(self.cases_collection.aggregate(pipeline))
            most_active_year = year_result[0]["_id"] if year_result else 0
            
            # Get most cited article
            article_pipeline = [
                {"$unwind": "$articles_mentioned"},
                {
                    "$group": {
                        "_id": "$articles_mentioned",
                        "count": {"$sum": 1}
                    }
                },
                {"$sort": {"count": -1}},
                {"$limit": 1}
            ]
            article_result = list(self.cases_collection.aggregate(article_pipeline))
            most_cited_article = article_result[0]["_id"] if article_result else ""
            
            # Get total unique articles
            total_articles = len(list(self.cases_collection.aggregate([
                {"$unwind": "$articles_mentioned"},
                {"$group": {"_id": "$articles_mentioned"}}
            ])))
            
            # Get most cited section
            section_pipeline = [
                {"$unwind": "$sections_mentioned"},
                {
                    "$group": {
                        "_id": "$sections_mentioned",
                        "count": {"$sum": 1}
                    }
                },
                {"$sort": {"count": -1}},
                {"$limit": 1}
            ]
            section_result = list(self.cases_collection.aggregate(section_pipeline))
            most_cited_section = section_result[0]["_id"] if section_result else ""
            
            # Get total unique sections
            total_sections = len(list(self.cases_collection.aggregate([
                {"$unwind": "$sections_mentioned"},
                {"$group": {"_id": "$sections_mentioned"}}
            ])))
            
            # Get average bench size
            bench_pipeline = [
                {
                    "$group": {
                        "_id": None,
                        "avg_bench_size": {"$avg": "$bench_size"}
                    }
                }
            ]
            bench_result = list(self.cases_collection.aggregate(bench_pipeline))
            avg_bench_size = round(bench_result[0]["avg_bench_size"], 1) if bench_result else 0
            
            return {
                "total_cases": total_cases,
                "total_articles_cited": total_articles,
                "total_sections_cited": total_sections,
                "date_range": date_range,
                "overall_outcome_distribution": outcome_dist["distribution"],
                "most_active_year": most_active_year,
                "most_cited_article": most_cited_article,
                "most_cited_section": most_cited_section,
                "avg_bench_size": avg_bench_size
            }
        
        except Exception as e:
            logger.error(f"Error in get_dashboard_summary: {e}")
            raise
    
    def predict_outcome(self, case_features: dict) -> dict:
        """Predict outcome probability based on historical patterns"""
        try:
            # Check if model exists, if not return a message
            if not os.path.exists(self.model_path):
                logger.warning("Prediction model not trained yet")
                return {
                    "prediction": {},
                    "confidence": "low",
                    "similar_cases_count": 0,
                    "model_accuracy": 0.0,
                    "disclaimer": "⚠️ EXPERIMENTAL FEATURE - FOR RESEARCH PURPOSES ONLY. This prediction tool uses machine learning on historical data to identify patterns. Predictions are statistical patterns, NOT legal advice. Actual case outcomes depend on facts, arguments, and judicial discretion. Do not rely on this for making legal decisions. Consult qualified legal professionals for real cases. MODEL NOT TRAINED YET."
                }
            
            # Load model and encoders
            model_data = joblib.load(self.model_path)
            model = model_data["model"]
            encoders = model_data["encoders"]
            top_articles = model_data["top_articles"]
            top_sections = model_data["top_sections"]
            target_encoder = model_data["target_encoder"]
            model_accuracy = model_data["accuracy"]
            
            # Extract features
            category = case_features.get("category", "")
            case_type = case_features.get("case_type", "")
            bench_size = case_features.get("bench_size", 2)
            year = case_features.get("year", datetime.now().year)
            articles_mentioned = case_features.get("articles_mentioned", [])
            sections_mentioned = case_features.get("sections_mentioned", [])
            
            # Encode features
            features = []
            
            # Encode category
            if category in encoders["category"].classes_:
                features.append(encoders["category"].transform([category])[0])
            else:
                features.append(-1)  # Unknown category
            
            # Encode case_type
            if case_type in encoders["case_type"].classes_:
                features.append(encoders["case_type"].transform([case_type])[0])
            else:
                features.append(-1)  # Unknown case type
            
            # Add numeric features
            features.append(bench_size)
            features.append(year)
            
            # Add article binary features
            for article in top_articles:
                features.append(1 if article in articles_mentioned else 0)
            
            # Add section binary features
            for section in top_sections:
                features.append(1 if section in sections_mentioned else 0)
            
            # Predict
            features_array = np.array(features).reshape(1, -1)
            probabilities = model.predict_proba(features_array)[0]
            
            # Map probabilities to outcomes
            prediction = {}
            for idx, outcome in enumerate(target_encoder.classes_):
                prediction[outcome] = round(float(probabilities[idx]), 2)
            
            # Count similar cases
            similar_query = {
                "category": category,
                "case_type": case_type
            }
            similar_cases_count = self.cases_collection.count_documents(similar_query)
            
            # Determine confidence
            max_prob = max(probabilities)
            if max_prob > 0.7 and similar_cases_count >= 50:
                confidence = "high"
            elif max_prob > 0.5 and similar_cases_count >= 20:
                confidence = "medium"
            else:
                confidence = "low"
            
            return {
                "prediction": prediction,
                "confidence": confidence,
                "similar_cases_count": similar_cases_count,
                "model_accuracy": round(model_accuracy, 2),
                "disclaimer": "⚠️ EXPERIMENTAL FEATURE - FOR RESEARCH PURPOSES ONLY. This prediction tool uses machine learning on historical data to identify patterns. Predictions are statistical patterns, NOT legal advice. Actual case outcomes depend on facts, arguments, and judicial discretion. Do not rely on this for making legal decisions. Consult qualified legal professionals for real cases."
            }
        
        except Exception as e:
            logger.error(f"Error in predict_outcome: {e}")
            raise
