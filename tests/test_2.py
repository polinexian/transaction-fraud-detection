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