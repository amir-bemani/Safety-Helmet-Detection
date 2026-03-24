#!/bin/bash
echo "==================================================="
echo "Real-Time Safety Helmet Detection System Setup"
echo "==================================================="

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] python3 is not installed or not in PATH."
    echo "Please install Python 3.7+ and try again."
    exit 1
fi

# Check if virtual environment already exists
if [ -d "venv" ]; then
    echo "Virtual environment already exists. Skipping installation!"
    source venv/bin/activate
else
    echo "Creating virtual environment for the first time..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "[ERROR] Failed to create virtual environment."
        exit 1
    fi

    echo "Activating virtual environment..."
    source venv/bin/activate

    echo "Installing requirements..."
    pip install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "[ERROR] Failed to install requirements."
        exit 1
    fi
fi

# Run the application
echo "==================================================="
echo "Starting Detection System... (Press 'q' to quit)"
echo "==================================================="
python Helmet_Detection.py

echo
echo "Closing environment..."
deactivate
