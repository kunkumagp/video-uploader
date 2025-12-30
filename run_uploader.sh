#!/bin/bash

# Video Upload Manager - Quick Start Script

echo "🎬 Video Upload Manager"
echo "======================="
echo ""

# Check if we're in the right directory
if [ ! -f "video_uploader.py" ]; then
    echo "❌ Error: Please run this script from the Videos directory"
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

# Run the uploader
python video_uploader.py
