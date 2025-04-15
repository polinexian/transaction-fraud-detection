# test_api.py
import requests
from bs4 import BeautifulSoup

# Test Data (保持与之前一致)
test_data = {
    "transaction_id": "TX_123456",
    "amount": "1500.00",
    "date": "2024-03-15",
    "time": "23:45",
    "payment_method": "credit_card",
    "product_category": "electronics",
    "quantity": "3",
    "customer_id": "CUST_789",
    "age": "25",
    "location": "High Risk Zone",
    "device": "mobile",
    "ip": "192.168.1.1",
    "shipping_addr": "123 Main St, Danger City",
    "billing_addr": "456 Safe Ave, Secure Town",
    "account_age": "30"
}

def parse_result_html(html_content):
    """解析您提供的HTML模板结构"""
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # 解析风险评分
    risk_score_div = soup.find('div', class_='risk-score')
    risk_score = risk_score_div.text.strip() if risk_score_div else "N/A"
    
    # 解析风险等级
    risk_level_div = soup.find('div', class_='risk-level')
    risk_level = risk_level_div.text.strip() if risk_level_div else "Unknown"
    
    # 解析风险因素
    risk_factors = []
    for li in soup.select('.factor-list li'):
        factor_text = li.find('span', style="color: var(--danger-color);").next_sibling.strip()
        weight_text = li.find('span', style="color: #6c757d;").text.strip()
        
        # 提取数值
        weight = weight_text.replace('(Impact Weight: ', '').replace('%)', '')
        risk_factors.append({
            'factor': factor_text.split(' (')[0],  # 移除可能存在的额外括号
            'weight': f"{weight}%"
        })
    
    return risk_score, risk_level, risk_factors

def run_test():
    try:
        # 发送请求
        response = requests.post(
            "http://localhost:5000/assess",
            data=test_data,
            timeout=10
        )

        # 验证响应状态
        if response.status_code != 200:
            print(f"❌ Request Failed (Status Code: {response.status_code})")
            with open("error.html", "w", encoding="utf-8") as f:
                f.write(response.text)
            print("Response saved to error.html")
            return

        # 解析结果
        score, level, factors = parse_result_html(response.text)
        
        # 英文输出结果
        print("\n=== Risk Assessment Report ===")
        print(f"Risk Score: {score}")
        print(f"Risk Level: {level}")
        
        if factors:
            print("\nTop Risk Factors:")
            for idx, factor in enumerate(factors[:3], 1):
                print(f"{idx}. {factor['factor']} - Weight: {factor['weight']}")
            
            # 验证关键特征
            expected_features = [
                "Address inconsistency",
                "Night Trading",
                "Large transaction"
            ]
            found = [f['factor'] for f in factors]
            missing = [f for f in expected_features if f not in str(found)]
            if missing:
                print(f"\n⚠️ Missing Expected Factors: {', '.join(missing)}")
        else:
            print("\nNo significant risk factors detected")

    except Exception as e:
        print(f"🔴 Error: {str(e)}")
        if 'response' in locals():
            with open("debug.html", "w", encoding="utf-8") as f:
                f.write(response.text)
            print("Debug HTML saved to debug.html")

if __name__ == "__main__":
    run_test()