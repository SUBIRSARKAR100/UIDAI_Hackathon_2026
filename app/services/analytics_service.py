"""
Analytics Service
Provides anomaly detection and statistical analysis.
"""

import os
import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from sklearn.ensemble import IsolationForest
from app.services.mock_data import DISTRICTS_BY_STATE


class AnalyticsService:
    """Service for processing and analyzing Aadhaar data."""
    
    def __init__(self, data_dir: Optional[str] = None):
        self.data_dir = data_dir
    
    def get_aggregated_stats_by_state(self, state: Optional[str] = None) -> List[Dict]:
        """Get aggregated statistics grouped by state."""
        return []

    def generate_mock_anomaly_data(self):
        """Generate synthetic dataframes for anomaly detection if CSVs are missing."""
        records = []
        for state, districts in DISTRICTS_BY_STATE.items():
            for district in districts:
                # Generate base population for the district
                base_pop = np.random.randint(10000, 100000)
                
                # Enrollment splits
                age_0_5 = int(base_pop * 0.1)
                age_5_17 = int(base_pop * 0.25)
                age_18_greater = base_pop - age_0_5 - age_5_17
                
                # Biometric data (usually less than enrollment)
                bio_age_5_17 = int(age_5_17 * np.random.uniform(0.8, 1.0))
                bio_age_17_ = int(age_18_greater * np.random.uniform(0.9, 1.0))
                
                # Demographic data (similar to enrollment)
                demo_age_5_17 = int(age_5_17 * np.random.uniform(0.9, 1.0))
                demo_age_17_ = int(age_18_greater * np.random.uniform(0.9, 1.0))
                
                records.append({
                    'state': state,
                    'district': district,
                    'age_0_5': age_0_5,
                    'age_5_17': age_5_17,
                    'age_18_greater': age_18_greater,
                    'bio_age_5_17': bio_age_5_17,
                    'bio_age_17_': bio_age_17_,
                    'demo_age_5_17': demo_age_5_17,
                    'demo_age_17_': demo_age_17_
                })
        
        df = pd.DataFrame(records)
        
        # Split into three mock dfs to match structure
        enrol_df = df[['state', 'district', 'age_0_5', 'age_5_17', 'age_18_greater']].copy()
        bio_df = df[['state', 'district', 'bio_age_5_17', 'bio_age_17_']].copy()
        demo_df = df[['state', 'district', 'demo_age_5_17', 'demo_age_17_']].copy()
        
        return bio_df, demo_df, enrol_df

    def detect_global_anomalies(self, contamination: float = 0.05) -> Dict:
        """
        Run Global Anomaly Detection using Isolation Forest.
        """
        try:
            # 1. Load Data (Mock for now)
            bio_df, demo_df, enrol_df = self.generate_mock_anomaly_data()
            
            # 2. Pre-process / Calculate Totals
            if not enrol_df.empty: 
                enrol_df['total_enrol'] = enrol_df[['age_0_5', 'age_5_17', 'age_18_greater']].sum(axis=1)
            
            if not bio_df.empty:
                bio_df['total_bio'] = bio_df[['bio_age_5_17', 'bio_age_17_']].sum(axis=1)
                
            if not demo_df.empty:
                demo_df['total_demo'] = demo_df[['demo_age_5_17', 'demo_age_17_']].sum(axis=1)

            # 3. Aggregate by State/District (already unique in mock, but good practice)
            e_agg = enrol_df.groupby(['state', 'district'])['total_enrol'].sum().reset_index()
            b_agg = bio_df.groupby(['state', 'district'])['total_bio'].sum().reset_index()
            d_agg = demo_df.groupby(['state', 'district'])['total_demo'].sum().reset_index()
            
            # 4. Merge Datasets
            merged_iso = pd.merge(e_agg, b_agg, on=['state', 'district'], how='outer').fillna(0)
            merged_iso = pd.merge(merged_iso, d_agg, on=['state', 'district'], how='outer').fillna(0)
            
            feature_cols = ['total_enrol', 'total_bio', 'total_demo']
            X = merged_iso[feature_cols]
            
            if len(X) < 5:
                # Not enough data for Isolation Forest
                return {"status": "error", "message": "Not enough data points"}

            # 5. Run Isolation Forest
            model = IsolationForest(contamination=contamination, random_state=42)
            merged_iso['anomaly'] = model.fit_predict(X)
            merged_iso['anomaly_score'] = model.decision_function(X) # Lower is more anomalous
            
            # 6. Extract Results
            anomalies_df = merged_iso[merged_iso['anomaly'] == -1].copy()
            anomalies_df = anomalies_df.sort_values('anomaly_score')
            
            results = []
            for _, row in anomalies_df.iterrows():
                results.append({
                    "state": row['state'],
                    "district": row['district'],
                    "metrics": {
                        "total_enrol": int(row['total_enrol']),
                        "total_bio": int(row['total_bio']),
                        "total_demo": int(row['total_demo'])
                    },
                    "anomaly_score": float(row['anomaly_score'])
                })
                
            return {
                "status": "success",
                "meta": {
                    "total_districts_analyzed": len(merged_iso),
                    "anomalies_detected": len(results),
                    "contamination_rate": contamination
                },
                "data": results
            }
            
        except Exception as e:
            print(f"Error in global anomaly detection: {e}")
            return {"status": "error", "message": str(e)}
    
    def detect_anomalies(self, data) -> Dict:
        """Detect various anomalies in the dataset."""
        anomalies = {
            'duplicate_ids': [],
            'invalid_pincodes': [],
            'missing_dob': [],
            'invalid_phone': [],
            'impossible_age': [],
            'district_mismatch': [],
            'inconsistent_gender': []
        }
        return anomalies
    
    def calculate_correlation_warnings(self, data) -> List[Dict]:
        """Calculate correlation between different anomaly types."""
        return []
    
    def get_distribution_stats(self, data) -> Dict:
        """Get distribution statistics for various fields."""
        return {
            'age_distribution': {},
            'gender_distribution': {},
            'state_distribution': {}
        }


# Singleton instance
analytics_service = AnalyticsService()
