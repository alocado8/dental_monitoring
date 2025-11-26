#!/bin/bash

# Test workflow script for AI Oral Twin backend
# This script demonstrates the complete scan workflow

set -e

echo "==========================================="
echo "AI Oral Twin - Test Workflow"
echo "==========================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Wait for services to be ready
echo -e "${BLUE}Waiting for services to start...${NC}"
sleep 5

# Seed the database
echo -e "${BLUE}Seeding database with test data...${NC}"
docker-compose exec -T web python seed_data.py
echo ""

# Step 1: Health check
echo -e "${GREEN}Step 1: Health Check${NC}"
curl -s http://localhost:8000/api/v1/health | python -m json.tool
echo -e "\n"

# Step 2: Initialize scan
echo -e "${GREEN}Step 2: Initialize Scan${NC}"
INIT_RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/scan/init \
  -H "Content-Type: application/json" \
  -d '{"user_id": 1, "t0_model_id": 1}')

echo "$INIT_RESPONSE" | python -m json.tool
SCAN_ID=$(echo "$INIT_RESPONSE" | python -c "import sys, json; print(json.load(sys.stdin)['scan_id'])")
echo -e "\n${BLUE}Created scan with ID: $SCAN_ID${NC}\n"

# Step 3: Trigger processing
echo -e "${GREEN}Step 3: Trigger Scan Processing${NC}"
TRIGGER_RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/scan/trigger \
  -H "Content-Type: application/json" \
  -d "{\"scan_id\": $SCAN_ID}")

echo "$TRIGGER_RESPONSE" | python -m json.tool
TASK_ID=$(echo "$TRIGGER_RESPONSE" | python -c "import sys, json; print(json.load(sys.stdin)['celery_task_id'])")
echo -e "\n${BLUE}Triggered Celery task: $TASK_ID${NC}\n"

# Step 4: Check status (before completion)
echo -e "${GREEN}Step 4a: Check Status (Processing)${NC}"
curl -s http://localhost:8000/api/v1/scan/$SCAN_ID | python -m json.tool
echo -e "\n"

# Wait for processing to complete
echo -e "${BLUE}Waiting for processing to complete (5 seconds)...${NC}"
sleep 6

# Step 5: Check final status
echo -e "${GREEN}Step 4b: Check Status (After Completion)${NC}"
curl -s http://localhost:8000/api/v1/scan/$SCAN_ID | python -m json.tool
echo -e "\n"

echo "==========================================="
echo -e "${GREEN}Test workflow completed successfully!${NC}"
echo "==========================================="
