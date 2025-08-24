#!/bin/bash
VENV_DIR="venv"

# Check if python3 is available
if ! command -v python3 &> /dev/null
then
    echo "python3 could not be found. Please install Python 3."
    exit
fi

# Create virtual environment if it doesn't exist
if [ ! -d "$VENV_DIR" ]; then
    echo "Creating virtual environment..."
    python3 -m venv $VENV_DIR
fi

# Install requirements
echo "Installing requirements..."
source $VENV_DIR/bin/activate
pip install -r requirements.txt

# Run the application
echo "Starting Fallout Dice Roller..."
python3 fallout_gui.py
