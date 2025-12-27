#!/bin/bash
# Quick Start Guide for Python Chat Monitor

echo "=========================================="
echo "Python Chat Gateway & Health Monitor"
echo "Quick Start Guide"
echo "=========================================="
echo

# Check if we're in the right directory
if [ ! -f "monitor.py" ]; then
    echo "Error: Please run this script from the Python-Chat-Gateway-Health-Monitor directory"
    exit 1
fi

# Check Python installation
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    exit 1
fi

echo "Step 1: Installing dependencies..."
pip3 install -r requirements.txt

echo
echo "Step 2: Checking C++ server..."
if [ ! -f "../Cpp-Multi-client-Chat-Server/server" ]; then
    echo "Building C++ server..."
    cd ../Cpp-Multi-client-Chat-Server
    make rebuild
    cd ../Python-Chat-Gateway-Health-Monitor
fi

echo
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo
echo "Available commands:"
echo
echo "1. Health Check (single):"
echo "   python3 monitor.py health"
echo
echo "2. Continuous Health Monitoring:"
echo "   python3 monitor.py health --continuous"
echo
echo "3. Get Server Status:"
echo "   python3 monitor.py status"
echo
echo "4. Analyze Logs:"
echo "   python3 monitor.py logs"
echo
echo "5. Watch Logs Real-time:"
echo "   python3 monitor.py watch"
echo
echo "6. Search Logs:"
echo "   python3 monitor.py logs --search 'pattern'"
echo
echo "7. Connection Timeline:"
echo "   python3 monitor.py logs --timeline"
echo
echo "=========================================="
echo
echo "To start the C++ server:"
echo "   cd ../Cpp-Multi-client-Chat-Server"
echo "   ./server"
echo
echo "Then run any monitoring command in this directory."
echo
echo "For more information, see README.md"
echo "=========================================="
