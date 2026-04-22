#!/bin/bash
# Create a virtual environment
python3 -m venv .venv
# Activate the virtual environment
source .venv/bin/activate
# Install needed packages
pip install streamlit pandas
# Run the application
streamlit run app.py
