# pip install pandas scikit-learn maxminddb joblib pyarrow
import pandas as pd
from sklearn.model_selection import train_test_split
from config.paths import paths
from features.geo_processor import GeoFeatureGenerator
from features.temporal import TemporalFeatures
from models.fraud_model import FraudDetectionModel

def main():
    # === Data loading ===
    print("Loading raw data...")
    df = pd.read_csv(
        paths.raw_data, 
        parse_dates=['Transaction Date'],
        dtype={'Customer ID': str}
    )
    
    print("Processing front list:", df.columns.tolist())
    df = TemporalFeatures.add_velocity_features(df, 'Customer ID', 'Transaction Date')
    print("Column name after processing:", df.columns.tolist())
    
    # === Feature Engineering ===
    print("\Generate geographic features...")
    geo_processor = GeoFeatureGenerator(paths.geo_db)
    geo_features = geo_processor.generate_features(df['IP Address'])
    df = pd.concat([df, geo_features], axis=1)
    
    print("Generate time features...")
    df = TemporalFeatures.add_basic_time_features(df, 'Transaction Date')
    df = TemporalFeatures.add_cyclical_features(df)
    df = TemporalFeatures.add_velocity_features(df, 'Customer ID', 'Transaction Date')

    print("Generate business features...")
    df['address_mismatch'] = (df['Shipping Address'] != df['Billing Address']).astype(int)
    df['amount_per_item'] = df['Transaction Amount'] / df['Quantity'].clip(lower=1)
    
    # === Feature Selection ===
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
    
    # === Data partitioning ===
    X = df[feature_config['numeric'] + feature_config['categorical']]
    y = df['Is Fraudulent']
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, stratify=y, random_state=42
    )
    
    # === Model Training ===
    print("\n训练随机森林模型...")
    model = FraudDetectionModel(feature_config, model_params={
        'n_estimators': 500,
        'max_depth': 15,
        'class_weight': {0: 1, 1: 5}
    })
    model.train(X_train, y_train)
    
    # === Model Evaluation ===
    print("\n模型评估结果:")
    eval_result = model.evaluate(X_test, y_test)
    print("分类报告:")
    print(eval_result['report'])
    print(f"AUC分数: {eval_result['auc']:.4f}")
    
    # === Model Saving ===
    model_path = paths.model_dir / "fraud_model_v1.pkl"
    model.save(model_path)
    print(f"\nModel has been saved to: {model_path}")

if __name__ == "__main__":
    main()