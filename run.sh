#!/bin/bash

# Activate virtual environment and run the application
echo "🚀 Starting BandGUI Application..."
echo "Activating virtual environment..."

# Activate venv
source venv/bin/activate

# Run the application
python3 main.py

# Deactivate venv when done
deactivate
