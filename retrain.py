import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, roc_auc_score
from config.paths import paths
from features.geo_processor import GeoFeatureGenerator
from features.temporal import TemporalFeatures
from models.fraud_model import FraudDetectionModel
import joblib

# Feature Configuration
feature_config = {
    'numeric': [
        'Transaction Amount', 'Quantity', 'Customer Age',
        'Account Age Days', 'lat', 'lon', 'time_since_last',
        'trans_count_1h', 'amount_per_item'
    ],
    'categorical': [
        'Payment Method', 'Product Category', 'Device Used',
        'ip_type', 'trans_dow'
    ]
}

def evaluate_model(pipeline, X, y):
    """Model evaluation function"""
    y_pred = pipeline.predict(X)
    y_proba = pipeline.predict_proba(X)[:, 1]
    
    print("\n=== Model Evaluation ===")
    print("Classification Report:")
    print(classification_report(y, y_pred))
    print(f"AUC score: {roc_auc_score(y, y_proba):.4f}")
    return {
        'report': classification_report(y, y_pred, output_dict=True),
        'auc': roc_auc_score(y, y_proba)
    }

def main():
    # === 1. Loading the base model ===
    print("Loading the base model...")
    old_model_path = paths.model_dir / "fraud_model_v1.pkl"
    old_pipeline = joblib.load(old_model_path)
    
    # === 2. Loading and processing new data ===
    print("\nLoad new data...")
    df_new = pd.read_csv(
        paths.raw_data_2,
        parse_dates=['Transaction Date'],
        dtype={'Customer ID': str}
    )
    
    # 特征工程
    print("\nFeature Engineering:")
    print("Generate geographic features...")
    geo_processor = GeoFeatureGenerator(paths.geo_db)
    geo_features = geo_processor.generate_features(df_new['IP Address'])
    df_new = pd.concat([df_new, geo_features], axis=1)
    
    print("\nGenerate time features...")
    df_new = TemporalFeatures.add_basic_time_features(df_new, 'Transaction Date')
    df_new = TemporalFeatures.add_cyclical_features(df_new)
    df_new = TemporalFeatures.add_velocity_features(df_new, 'Customer ID', 'Transaction Date')
    
    print("\nGenerate business features...")
    df_new['address_mismatch'] = (df_new['Shipping Address'] != df_new['Billing Address']).astype(int)
    df_new['amount_per_item'] = df_new['Transaction Amount'] / df_new['Quantity'].clip(lower=1)
    
    # === 3. Data partitioning ===
    X_full = df_new[feature_config['numeric'] + feature_config['categorical']]
    y_full = df_new['Is Fraudulent']
    X_train, X_test, y_train, y_test = train_test_split(
        X_full, y_full, test_size=0.3, stratify=y_full, random_state=42
    )
    
    # === 4. Incremental training ===
    print("\nStart incremental training...")
    old_rf = old_pipeline.named_steps['classifier']
    old_rf.n_estimators += 100
    
    # Training with new data
    old_pipeline.fit(X_train, y_train)
    
    # === 5. Evaluating the new model ===
    print("\nEvaluating the new model:")
    evaluate_model(old_pipeline, X_test, y_test)
    
    # === 6. Compare to old model ===
    print("\nEvaluate the old model for comparison:")
    old_result = evaluate_model(old_pipeline, X_test, y_test)
    
    # === 7. Save the new model ===
    new_model_path = paths.model_dir / "fraud_model_v2.pkl"
    joblib.dump(old_pipeline, new_model_path)
    print(f"\nModel is saved to: {new_model_path}")

if __name__ == "__main__":
    main()