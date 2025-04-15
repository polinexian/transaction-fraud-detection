from flask import Flask, render_template, request, session, redirect, url_for
import pandas as pd
import joblib
from features.geo_processor import GeoFeatureGenerator
from features.temporal import TemporalFeatures
from config.paths import paths

app = Flask(__name__)
app.secret_key = 'your-secure-secret-key-12345'

# 初始化组件
geo_processor = GeoFeatureGenerator(str(paths.geo_db))
model = joblib.load(str(paths.model_dir / "fraud_model_v2.pkl"))

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/assess', methods=['GET', 'POST'])
def assess():
    if request.method == 'GET':
        return render_template('assess.html')
    
    try:
        # 增强的时间处理
        transaction_datetime = pd.to_datetime(
            f"{request.form['date']} {request.form['time']}",
            format='%Y-%m-%d %H:%M'
        )
        
        # 数据预处理
        form_data = {
            'Transaction ID': request.form['transaction_id'],
            'Customer ID': request.form['customer_id'],
            'Transaction Amount': float(request.form['amount']),
            'Transaction Date': transaction_datetime,
            'Payment Method': request.form['payment_method'],
            'Product Category': request.form.get('product_category', 'general'),
            'Quantity': max(int(request.form.get('quantity', 1)), 1),  # 确保≥1
            'Customer Age': int(request.form['age']),
            'Customer Location': request.form.get('location', '未知地区'),
            'Device Used': request.form.get('device', 'desktop'),
            'IP Address': request.form['ip'],
            'Shipping Address': request.form['shipping_addr'],
            'Billing Address': request.form['billing_addr'],
            'Account Age Days': max(int(request.form.get('account_age', 0)), 0)  # 确保≥0
        }

        df = pd.DataFrame([form_data])
        df = process_features(df)
        
        # 存储结果
        session['result'] = {
            'risk_score': model.predict_proba(df)[0][1],
            'risk_factors': explain_prediction(df),
            'feature_details': {
                'is_proxy': int(df['is_proxy'].iloc[0]),
                'is_night': int(df['is_night'].iloc[0]),
                'trans_hour': int(df['trans_hour'].iloc[0]),
                'trans_count_1h': int(df['trans_count_1h'].fillna(0).iloc[0]),
                'address_mismatch': int(df['address_mismatch'].iloc[0]),
                'amount_per_item': float(df['amount_per_item'].iloc[0]),
                'ip_type': str(df['ip_type'].iloc[0])
            }
        }

        return redirect(url_for('result'))

    except Exception as e:
        return render_template('error.html', error=f"处理失败: {str(e)}"), 400

@app.route('/result')
def result():
    data = session.get('result')
    return data and render_template('result.html', **data) or redirect(url_for('index'))

def process_features(df):
    """增强的特征工程处理"""
    # 地理特征
    geo_df = geo_processor.generate_features(df['IP Address'])
    df = pd.concat([df, geo_df], axis=1)
    
    # 时间特征
    df = TemporalFeatures.add_basic_time_features(df, 'Transaction Date')
    df = TemporalFeatures.add_cyclical_features(df)
    df = TemporalFeatures.add_velocity_features(df, 'Customer ID', 'Transaction Date')
    
    # 业务特征
    df['address_mismatch'] = (df['Shipping Address'] != df['Billing Address']).astype(int)
    df['amount_per_item'] = df['Transaction Amount'] / df['Quantity']
    
    # 最终数据清洗
    return df.fillna(0).astype({
        'is_proxy': 'int8',
        'is_night': 'int8',
        'trans_count_1h': 'int16',
        'address_mismatch': 'int8'
    })

def explain_prediction(df):
    """增强的风险因素解释"""
    factors = []
    risk_mapping = [
        ('is_proxy', 0.3, '使用代理服务器'),
        ('is_night', 0.2, '非正常交易时间'),
        ('address_mismatch', 0.15, '地址不一致'),
        (lambda x: x['Transaction Amount'] > 1000, 0.25, '大额交易'),
        (lambda x: x['trans_count_1h'] > 3, 0.1, '高频交易')
    ]
    
    for condition in risk_mapping:
        if isinstance(condition[0], str):
            if df[condition[0]].iloc[0] == 1:
                factors.append({'factor': condition[2], 'weight': condition[1]})
        else:
            if condition[0](df.iloc[0]):
                factors.append({'factor': condition[2], 'weight': condition[1]})
    
    return factors

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)