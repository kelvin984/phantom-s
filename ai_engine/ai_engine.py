"""
PhantomGuard AI - AI Security Engine
Machine learning-based anomaly detection and threat assessment
"""

import json
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Tuple
from sklearn.ensemble import IsolationForest
from database.db_manager import DatabaseManager

class AIEngine:
    def __init__(self):
        self.db = None  # Will be set by app context
        self.isolation_forest = IsolationForest(contamination=0.1, random_state=42)
        self.risk_thresholds = {
            'safe': (0, 30),
            'low': (31, 50),
            'medium': (51, 70),
            'high': (71, 85),
            'critical': (86, 100)
        }
    
    def set_db(self, db: DatabaseManager):
        """Set database reference"""
        self.db = db
    
    def extract_features(self, user_id: int, request) -> np.ndarray:
        """Extract behavioral features for anomaly detection"""
        features = []
        
        try:
            # Feature 1: Login hour (0-23)
            hour = datetime.now().hour
            features.append(hour)
            
            # Feature 2: Day of week (0-6)
            day = datetime.now().weekday()
            features.append(day)
            
            # Feature 3: Frequency of logins in past 24h
            recent_logins = self.db.get_user_login_count(user_id) if self.db else 0
            features.append(min(recent_logins, 10))  # Cap at 10
            
            # Feature 4: File activity frequency
            file_count = self.db.get_user_file_count(user_id) if self.db else 0
            features.append(min(file_count, 100))  # Cap at 100
            
            # Feature 5: User tenure (in days)
            user = self.db.get_user(user_id) if self.db else None
            if user:
                created_at = datetime.fromisoformat(user[5])
                tenure_days = (datetime.now() - created_at).days
                features.append(min(tenure_days, 365))  # Cap at 1 year
            else:
                features.append(0)
            
            # Feature 6: Request IP hash (simplified)
            ip = request.remote_addr if request else '0.0.0.0'
            features.append(hash(ip) % 100)
            
            # Feature 7: Browser user agent hash
            user_agent = request.headers.get('User-Agent', '') if request else ''
            features.append(hash(user_agent) % 100)
            
            # Feature 8: Time since last login (hours)
            # Simplified: assume 1 hour
            features.append(1)
            
            return np.array(features).reshape(1, -1)
        
        except Exception as e:
            print(f"[AI ERROR] Feature extraction failed: {str(e)}")
            return np.array([[0] * 8]).reshape(1, -1)
    
    def assess_login_risk(self, user_id: int, request) -> int:
        """Assess risk score for current login"""
        try:
            # Extract features
            features = self.extract_features(user_id, request)
            
            # Base risk score (0-100)
            risk_score = 20  # Default low risk
            
            # Factor 1: Login time (unusual hours = higher risk)
            hour = datetime.now().hour
            if hour < 6 or hour > 23:  # Night logins
                risk_score += 10
            
            # Factor 2: New user (< 7 days old)
            user = self.db.get_user(user_id) if self.db else None
            if user:
                created_at = datetime.fromisoformat(user[5])
                age_days = (datetime.now() - created_at).days
                if age_days < 7:
                    risk_score += 15
            
            # Factor 3: Unusual login frequency
            login_count = self.db.get_user_login_count(user_id) if self.db else 0
            if login_count > 20:  # Many logins
                risk_score += 15
            
            # Factor 4: File access patterns
            activities = self.db.get_user_activities(user_id, 10) if self.db else []
            file_operations = sum(1 for a in activities if 'FILE' in a.get('action', ''))
            if file_operations == 0 and login_count > 10:  # Many logins no file access = suspicious
                risk_score += 10
            
            # Anomaly detection
            try:
                # Train on normal behavior (simplified)
                normal_features = np.array([
                    [9, 2, 2, 10, 30, 50, 50, 8],  # Normal pattern 1
                    [10, 3, 2, 15, 30, 45, 55, 4],  # Normal pattern 2
                    [14, 4, 1, 20, 30, 60, 70, 6],  # Normal pattern 3
                ])
                
                combined = np.vstack([normal_features, features])
                predictions = self.isolation_forest.fit_predict(combined)
                
                if predictions[-1] == -1:  # Anomaly detected
                    risk_score += 20
            
            except Exception as e:
                print(f"[AI] Anomaly detection warning: {str(e)}")
            
            # Ensure score is within range
            risk_score = max(0, min(100, risk_score))
            
            # Log assessment
            threat_level = self._get_threat_level(risk_score)
            if self.db:
                self.db.save_risk_assessment(
                    user_id, 
                    risk_score, 
                    threat_level,
                    json.dumps(self._get_risk_factors(risk_score))
                )
            
            print(f"[AI] Risk assessment: User {user_id} | Score: {risk_score} | Level: {threat_level}")
            return risk_score
        
        except Exception as e:
            print(f"[AI ERROR] Risk assessment failed: {str(e)}")
            return 50  # Default to medium risk on error
    
    def get_current_risk(self, user_id: int) -> int:
        """Get current risk score for user"""
        try:
            assessment = self.db.get_latest_risk_assessment(user_id) if self.db else None
            if assessment:
                return assessment[0]
            return 20  # Default low risk
        except:
            return 20
    
    def _get_threat_level(self, risk_score: int) -> str:
        """Get threat level from risk score"""
        if risk_score <= 30:
            return 'SAFE'
        elif risk_score <= 50:
            return 'LOW'
        elif risk_score <= 70:
            return 'MEDIUM'
        elif risk_score <= 85:
            return 'HIGH'
        else:
            return 'CRITICAL'
    
    def _get_risk_factors(self, risk_score: int) -> List[Dict]:
        """Get risk factors breakdown"""
        factors = []
        
        # Calculate factor contributions (simplified)
        base_score = 20
        behavioral_factor = max(0, risk_score - base_score) * 0.3
        temporal_factor = max(0, risk_score - base_score) * 0.2
        behavioral_factor = min(100, behavioral_factor)
        temporal_factor = min(100, temporal_factor)
        
        anomaly_score = max(0, risk_score - base_score) * 0.5
        anomaly_score = min(100, anomaly_score)
        
        return [
            {'name': 'Behavioral Anomaly', 'value': int(behavioral_factor)},
            {'name': 'Temporal Deviation', 'value': int(temporal_factor)},
            {'name': 'Isolation Forest Score', 'value': int(anomaly_score)}
        ]
    
    def get_risk_factors(self, user_id: int) -> List[Dict]:
        """Get risk factors for user"""
        try:
            risk_score = self.get_current_risk(user_id)
            return self._get_risk_factors(risk_score)
        except:
            return []
    
    def run_comprehensive_analysis(self, user_id: int, request) -> int:
        """Run comprehensive threat analysis"""
        try:
            # Get fresh risk assessment
            new_risk = self.assess_login_risk(user_id, request)
            
            # Analyze file access patterns
            file_count = self.db.get_user_file_count(user_id) if self.db else 0
            if file_count == 0:
                print(f"[AI] No files found - normal for new user")
            
            # Check for rapid activity
            activities = self.db.get_user_activities(user_id, 5) if self.db else []
            if len(activities) > 4:
                time_diff = activities[0]['timestamp'] - activities[-1]['timestamp']
                if time_diff < 300:  # 5 minutes
                    print(f"[AI] Rapid activity detected - possible attack")
                    new_risk = min(100, new_risk + 10)
            
            print(f"[AI] Comprehensive analysis complete: {new_risk}")
            return new_risk
        
        except Exception as e:
            print(f"[AI ERROR] Comprehensive analysis failed: {str(e)}")
            return 50
