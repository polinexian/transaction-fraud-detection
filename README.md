E-commerce Risk Detection System README
Directory Structure
fraud-detect/
├── config/                 # Configuration
│   └── paths.py            # Path configurations
├── data/                   # Datasets
│   └── raw/                # Raw data
│       ├── ceshi-1.csv     # Test dataset 1
│       ├── ceshi-2.csv     # Test dataset 2
│       ├── ceshi-3.csv     # Test dataset 3
│       └── dbip-city-lite-2025-03.mmdb  # GeoIP database
├── features/               # Feature engineering
│   ├── geo_processor.py    # Geo-feature processor
│   └── temporal.py         # Temporal features
├── models/                 # ML models
│   ├── fraud_model_v1.pkl  # Initial transaction model
│   ├── fraud_model_v3_EN.joblib  # Latest review fraud model
│   └── fraud_model.py      # Model pipeline class
├── templates/              # Web templates
│   ├── assess-EN.html      # English assessment form
│   ├── result.html         # Chinese result page
│   └── ...                 # Other templates
├── tests/                  # Testing
│   ├── test_api.py         # API tests
│   └── test_features.py    # Feature logic tests
├── app.py                  # Flask main application
├── retrain.py              # Model retraining
└── train-EN.ipynb          # Model training notebook

# Quick Start
### Environment Setup
### Install dependencies
pip install transformers flask pandas scikit-learn joblib numpy textblob maxminddb nltk

# Download GeoIP database
wget https://download.maxmind.com/geoip/databases/GeoLite2-City/download -O data/raw/geoip.tar.gz
tar -xzf data/raw/geoip.tar.gz -C data/raw/



# Run System
# Start Flask server
python app.py

# Access Interfaces
- Transaction Risk: http://localhost:5000/assess
- Review Fraud Detection: http://localhost:5000/assess/en

Core Features
Module	                  Technical Implementation		      Key Files
Transaction Risk	         RandomForest + Spatio-temporal	   models/fraud_model_v2.pkl
Review Fraud Detection	   GradientBoosting + NLP Features	   models/fraud_model_v3_EN.joblib
Dynamic Explanation	      Weight Adjustment Algorithm	      app.py (generate_risk_factors)
Geo-Feature Processing	   MaxMind DB Real-time Query	         features/geo_processor.py


## System Design Methodology

### 1. Object-Oriented Design (OOD)
- **Classes and Modularization**  
  - The `FraudDetectionModel` class encapsulates model training and prediction logic for high cohesion.  
  - The `GeoFeatureGenerator` class handles geographic features using a factory pattern for IP resolution.  
  - The `TemporalFeatures` class provides temporal feature processing utilities via static methods.  
- **Inheritance and Polymorphism**  
  - `FeatureSelector` inherits `BaseEstimator` to implement Scikit-learn-compatible data transformation interfaces.  

### 2. Feature-Driven Development (FDD)
- **Core Functional Modules**  
  - **Transaction Risk Assessment**: Based on spatio-temporal features and Random Forest models (`fraud_model_v2.pkl`).  
  - **Review Fraud Detection**: Integrates NLP features with Gradient Boosting models (`fraud_model_v3_EN.joblib`).  
  - **Dynamic Risk Explanation**: Weight adjustment algorithm (`generate_risk_factors`).  
 
### 3. Model-View-Controller (MVC) Architecture**
- **Model**  
  - Machine learning models and preprocessing pipelines in `models/`.  
  - Feature engineering modules in `features/`.  
- **View**  
  - HTML templates in `templates/` for frontend-backend separation.  
  - Responsive design for PC/mobile compatibility (implicit Bootstrap 5 integration).  
- **Controller**  
  - Flask route handling in `app.py` for request dispatching and business logic.  

### 4. User Experience (UX) Design**
- **Risk Visualization**  
  - Color-coded results (red/yellow/green) for intuitive risk level display.  
  - Dynamic highlighting of abnormal indicators (e.g., red borders for proxy IPs).  
- **Interaction Optimization**  
  - Real-time form validation (IP format, amount range).  
  - Asynchronous loading indicators during risk calculation.  


## Software Engineering Practices
### 1. Software Configuration Management
- **Environment Isolation**  
  - Virtual environments created using `python -m venv` for development/production isolation.  
- **Path Management**  
  - Unified data/model path management via `config/paths.py` for multi-environment support.  

### 2. Source Code Version Control
  - **Tagging**: Semantic versioning（e.g., `v1 -> v2`）  

### 3. Testing Strategy
- **Unit Tests**  
### Run data risk assessment tests
- python tests/tset.py
### Run review risk assessment test
- pytest tests/tset_2.py
- **Integration Tests**  
  - End-to-end transaction flow testing (form submission → risk scoring → result rendering). 

## Team division of labor and original contribution
| member    | Role                        | Main Contributions|
|-----------|-----------------------------|-----------------------------------------------------------------------------------|
| YAM       | Main Programmer             |Responsible for model training, back-end and front-end writing, data collection, some function writing, file structure improvement and perfection, bug repair, and virtual environment deployment.|
| HIN       | Structural Architect        | Responsible for the design of file structure and data review.|
| Jonas NG  | Secondary Programmer        | Writing of some functions.|
| Darren    | Test Engineer               | Review of program operation to troubleshoot bugs.|

|Code                                  | Person in charge   |
|--------------------------------------|--------------------|
|paths.py                              |HIN, YAM            |
|ceshi-1.csv, ceshi-2.csv, ceshi-3.csv |HIN, YAM            |
|dbip-city-lite-2025-03.mmdb           |YAM                 |
|geo_processor.py                      |Jonas NG, YAM       |
|temporal.py                           |Jonas NG, YAM       |
|fraud_model.py                        |YAM                 |
|test.py                               |Darren, YAM         |
|test_2.py                             |Darren, YAM         |
|app.py                                |YAM                 |
|retrain.py                            |YAM                 |
|train-EN.ipynb                        |YAM                 |
|train.py                              |YAM                 |
|assess-EN.html                        |YAM                 |
|assess.html                           |YAM                 |
|error-EN.html                         |YAM                 |
|error.html                            |YAM                 |
|index.html                            |YAM                 |
|result-EN.html                        |YAM                 |
|result.html                           |YAM                 |