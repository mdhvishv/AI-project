#!/bin/bash
set -e

# Define colors for output
GREEN='\033[0;32m'
NC='\033[0m' # No Color

echo -e "${GREEN}Setting up environment...${NC}"
if [ ! -d ".venv" ]; then
    python3 -m venv .venv
fi

source .venv/bin/activate

echo -e "${GREEN}Installing dependencies...${NC}"
# Attempt to install full dependencies, but fallback if it fails or takes too long
if pip install -r requirements.txt; then
    echo -e "${GREEN}Dependencies installed successfully.${NC}"
else
    echo -e "${GREEN}Full installation failed (likely network timeout). Installing minimal dependencies...${NC}"
    pip install numpy networkx pytest
fi

echo -e "${GREEN}Running AI Research Assistant Pipeline...${NC}"
python -m src.ai_project.pipeline

echo -e "${GREEN}Done! Check pipeline_report.md for results.${NC}"
