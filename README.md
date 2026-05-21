# Agentic Campaign Optimization Engine (Workshop)

This Streamlit workshop demo shows how an "agent" can autonomously analyze marketing data, identify underperformers, propose new ad creative, and recommend budget reallocations.

Getting started

1. Create a virtual environment and install requirements:

```bash
python -m venv .venv
source .venv/bin/activate   # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
```

2. Run the Streamlit app:

```bash
streamlit run app.py
```

What we added so far

- `data/generate_data.py`: Generates a realistic dummy marketing dataset (500 rows) and exports to `data/marketing_data.xlsx`.
- `app.py`: Streamlit app with four pages: Dashboard, Anomaly Detection, Agentic Creative Optimization, Budget Reallocation.
    - Cohesive Plotly palette and polished visual layout
    - Configurable anomaly threshold sliders and highlighted underperformer tables
    - Simulated AI agent with progress animation and downloadable creative variant export
    - Budget reallocation modeling with diminishing returns and exportable recommendation workbook
- `.streamlit/config.toml`: Custom Streamlit theme for a modern workshop look.
- `requirements.txt`: Python package requirements.

Next steps

This version is ready for workshop demonstration. You can refine copy styling, add more agent explanation panels, or connect the app to real campaign data.
