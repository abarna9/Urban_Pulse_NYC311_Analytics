# Urban Pulse

## Project Overview
NYC 311 Citizen Complaint Intelligence
and Resolution Analytics.

## Dataset
100,000 cleaned NYC 311 service requests.
33 columns.

## Technologies
- Python
- Pandas
- Google Colab
- TiDB Cloud
- Streamlit
- Plotly

## Project Workflow
1. Data extraction using NYC 311 API
2. Data cleaning and feature engineering
3. Exploratory Data Analysis
4. Fifteen Python investigations
5. SQL analysis using TiDB Cloud
6. Interactive Streamlit dashboard

## Dashboard Features
- Five KPI cards
- Borough filter
- Complaint Type filter
- Date Range filter
- Agency filter
- Executive Overview
- Complaint Analytics
- Resolution Analytics
- Geographic Intelligence
- Data Explorer

## How to Run

Dataset Setup:
Extract urban_pulse_final_dataset.zip and place urban_pulse_final_dataset.csv in the same folder as app.py

Install dependencies:
    
    python -m pip install -r requirements.txt 


Start the dashboard:

    python -m streamlit run app.py

Open http://localhost:8501

## Data Source
NYC Open Data - 311 Service Requests

## Limitations
The dataset represents a fixed sample
from December 2026.
