#!/bin/bash
# Demo script - Python Chat Gateway & Health Monitor
# Demonstrates the complete workflow

clear
echo "=========================================="
echo "DEMO: Python Chat Gateway & Health Monitor"
echo "=========================================="
echo

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Step 1: Check if server is running
echo -e "${BLUE}[Step 1]${NC} Checking if C++ server is running..."
if pgrep -f "./server" > /dev/null; then
    echo -e "${GREEN}Server is already running!${NC}"
else
    echo -e "${YELLOW}Server not running. Please start it first:${NC}"
    echo "  cd ../Cpp-Multi-client-Chat-Server"
    echo "  ./server"
    echo
    exit 1
fi

echo
sleep 1

# Step 2: Health Check
echo -e "${BLUE}[Step 2]${NC} Performing Health Check..."
echo "Command: python3 monitor.py health"
echo "---"
python3 monitor.py health
echo

sleep 2

# Step 3: Get Server Status
echo -e "${BLUE}[Step 3]${NC} Getting Server Status..."
echo "Command: python3 monitor.py status"
echo "---"
python3 monitor.py status
echo

sleep 2

# Step 4: Start a client in background (for demo)
echo -e "${BLUE}[Step 4]${NC} Simulating client connection..."
echo "Starting test client with username 'DemoUser'..."
(sleep 1 && echo "DemoUser" && sleep 2) | ../Cpp-Multi-client-Chat-Server/client > /dev/null 2>&1 &
CLIENT_PID=$!

sleep 3

# Step 5: Check status again
echo -e "${BLUE}[Step 5]${NC} Checking status with active client..."
echo "Command: python3 monitor.py status"
echo "---"
python3 monitor.py status
echo

sleep 2

# Step 6: Analyze logs
echo -e "${BLUE}[Step 6]${NC} Analyzing Server Logs..."
echo "Command: python3 monitor.py logs --lines 20"
echo "---"
python3 monitor.py logs --lines 20
echo

# Cleanup
if [ ! -z "$CLIENT_PID" ]; then
    kill $CLIENT_PID 2>/dev/null
fi

echo
echo "=========================================="
echo -e "${GREEN}Demo Complete!${NC}"
echo "=========================================="
echo
echo "Try these commands yourself:"
echo "  python3 monitor.py health --continuous    # Continuous monitoring"
echo "  python3 monitor.py logs --search 'error'  # Search logs"
echo "  python3 monitor.py logs --timeline        # Connection timeline"
echo "  python3 monitor.py watch                  # Watch logs real-time"
echo
