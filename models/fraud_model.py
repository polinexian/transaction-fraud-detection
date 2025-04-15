from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.base import BaseEstimator, TransformerMixin
import joblib

class FeatureSelector(BaseEstimator, TransformerMixin):
    """Feature Selector"""
    def __init__(self, features):
        self.features = features
        
    def fit(self, X, y=None):
        return self
    
    def transform(self, X):
        return X[self.features]

class FraudDetectionModel:
    """Fraud Detection Model Pipeline"""
    
    def __init__(self, features, model_params=None):
        # Feature Configuration
        self.numeric_features = features['numeric']
        self.categorical_features = features['categorical']
        
        # Model parameters
        default_params = {
            'n_estimators': 300,
            'max_depth': 12,
            'class_weight': 'balanced',
            'n_jobs': -1,
            'random_state': 42,
            'warm_start': True
        }
        self.model_params = {**default_params, **(model_params or {})}
        
        # Build pipeline
        self.pipeline = self._build_pipeline()
    
    def _build_pipeline(self):
        # Preprocessing
        preprocessor = ColumnTransformer([
            ('num', Pipeline([
                ('imputer', SimpleImputer(strategy='median')),
                ('scaler', StandardScaler())
            ]), self.numeric_features),
            ('cat', Pipeline([
                ('imputer', SimpleImputer(strategy='constant', fill_value='missing')),
                ('encoder', OneHotEncoder(handle_unknown='ignore'))
            ]), self.categorical_features)
        ])
        
        # Complete pipeline
        return Pipeline([
            ('feature_selector', FeatureSelector(self.numeric_features + self.categorical_features)),
            ('preprocessor', preprocessor),
            ('classifier', RandomForestClassifier(**self.model_params))
        ])
    
    def train(self, X, y):
        self.pipeline.fit(X, y)
    
    def evaluate(self, X, y):
        from sklearn.metrics import classification_report, roc_auc_score
        y_pred = self.pipeline.predict(X)
        y_proba = self.pipeline.predict_proba(X)[:, 1]
        return {
            'report': classification_report(y, y_pred),
            'auc': roc_auc_score(y, y_proba)
        }
    
    def save(self, path):
        joblib.dump(self.pipeline, path)