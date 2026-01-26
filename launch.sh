#!/bin/bash
# Navigate to the directory
cd "$(dirname "$0")"

# Use the specific python that has dependencies installed
PYTHON_EXEC="/home/javier/anaconda3/bin/python3"

echo "Launching Local AI Dungeon Master..."
"$PYTHON_EXEC" -m streamlit run app.py

# Keep window open if it crashes
echo ""
echo "Application closed. Press Enter to exit..."
read
