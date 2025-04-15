# User Acceptance Testing Document

### 1. Test Objectives
Validate core functionalities of the fraud detection system:
- **Transaction Risk Assessment**: Detect high-risk transactions using local CSV data.
- **Review Fraud Detection**: Identify fake reviews based on text and ratings.
- **Model Retraining**: Verify incremental training process and performance improvement.

### 2. Test Scope
| Module         | Test Items                            | Acceptance Criteria               |
|----------------|---------------------------------------|-----------------------------------|
| Transaction    | Address mismatch, night transactions  | 100% feature coverage for high-risk triggers |
| Review Analysis| Keyword matching, rating consistency  | AUC >0.75, clear feature explanations |
| Model Retraining| New model generation                 | AUC improvement ≥3%              |

### 3. Test Cases
#### Case 1: Transaction Risk Assessment (`/assess`)
```python
# High-risk transaction test
# User Acceptance Test Documentation
# pip install beautifulsoup4 requests
import requests
from bs4 import BeautifulSoup

# Test Data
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

def parse_risk_results(html_content):
    """Parse English result page with BeautifulSoup"""
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # Extract risk score
    score_div = soup.find('div', class_='risk-score')
    risk_score = score_div.text.strip() if score_div else "N/A"
    
    # Extract risk factors
    factors = []
    for item in soup.select('.factor-item'):
        spans = item.find_all('span')
        if len(spans) >= 2:
            factor = spans[0].get_text(strip=True)
            weight = spans[1].get_text(strip=True)
            factors.append(f"{factor} ({weight})")
    
    return risk_score, factors

def run_test():
    try:
        # Send request
        response = requests.post(
            "http://localhost:5000/assess",
            data=test_data
        )

        # Verify response
        if response.status_code != 200:
            print(f"❌ Request Failed (Status: {response.status_code})")
            print("Response Preview:")
            print(response.text[:300])  # Show first 300 characters
            return

        # Parse and display results
        risk_score, risk_factors = parse_risk_results(response.text)
        
        print("\n=== Risk Assessment Report ===")
        print(f"Risk Score: {risk_score}")
    except Exception as e:
        print(f"Critical Error: {str(e)}")

if __name__ == "__main__":
    run_test()
```
#### Case 2: Review Fraud Detection (/assess/en)
```python
# Fraudulent review test
# test_review.py
import requests
from bs4 import BeautifulSoup

# Test Data - Fraudulent Review Example
test_review = {
    "category": "electronics",
    "rating": "1",  # Low rating increases risk
    "text": "Fake product! Scam! This is a counterfeit item with defective parts. Terrible quality and fake packaging."
}

def parse_review_results(html_content):
    """Parse English review result page"""
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # Risk Score
    score_div = soup.find('div', class_='risk-score')
    risk_score = score_div.text.strip() if score_div else "N/A"
    
    # Risk Factors
    factors = []
    for item in soup.select('.factor-item'):
        spans = item.find_all('span')
        if len(spans) >= 2:
            factor = spans[0].get_text(strip=True)
            weight = spans[1].get_text(strip=True)
            factors.append(f"{factor} ({weight})")
    
    return risk_score, factors

def test_review_detection():
    try:
        # Send to review assessment endpoint
        response = requests.post(
            "http://localhost:5000/assess/en",
            data=test_review
        )
        
        # Validate response
        if response.status_code != 200:
            print(f"❌ Request Failed (Status: {response.status_code})")
            print("Response Preview:")
            print(response.text[:300])
            return

        # Parse and display
        score, factors = parse_review_results(response.text)
        
        print("\n=== Review Risk Report ===")
        print(f"Fraud Probability: {score}")
        
        if factors:
            print("\nKey Risk Indicators:")
            for idx, factor in enumerate(factors[:3], 1):
                print(f"{idx}. {factor}")
        else:
            print("\nNo fraud indicators detected")

    except Exception as e:
        print(f"🔴 Critical Error: {str(e)}")

if __name__ == "__main__":
    test_review_detection()
```

### 4. Test Data
Transactions: data/raw/ceshi-1.csv, ceshi-2.csv fields include:
Transaction ID, Is Fraudulent, Shipping Address, Billing Address

Reviews: data/raw/ceshi-3.csv, fields include:
category, rating, text, label (0=legit, 1=fraud)

### 5. Test Results

Test Item	         
=== Risk Assessment Report ===
Risk Score: 67.8%
Risk Level: Medium risk

Top Risk Factors:
1. Address inconsistency - Weight: 15.0%
2. Large transaction - Weight: 25.0%
⚠️ Missing Expected Factors: Night Trading

Review Accuracy
=== Review Risk Report ===
Fraud Probability: 54.5%

Key Risk Indicators:
1. Risk keywords detected: fake, scam, counterfeit (58%)
2. High-risk category (electronics) (42%)
