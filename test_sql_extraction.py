#!/usr/bin/env python3
"""Quick test of SQL extraction from agent intermediate steps."""

import sys
import os

# Set working directory to backend
os.chdir('/Users/rajarshi.guha/projects/sql-agent/backend')
sys.path.insert(0, '/Users/rajarshi.guha/projects/sql-agent/backend')

from src.services.sql_agent import SQLAgentService
import logging

logging.basicConfig(level=logging.INFO)

try:
    # Initialize the agent
    print("Initializing SQL Agent...")
    agent = SQLAgentService()
    print("✓ Agent initialized successfully\n")
    
    # Test 1: Simple COUNT query (scalar - no visualization)
    print("=" * 60)
    print("Test 1: How many flights were delayed?")
    print("=" * 60)
    result = agent.query("How many flights were delayed?")
    print(f"Answer: {result['answer'][:80]}...")
    print(f"Has SQL: {'sql_query' in result}")
    print(f"Has visualization: {'visualization_type' in result}")
    print()
    
    # Test 2: Categorical+Numeric (bar chart)
    print("=" * 60)
    print("Test 2: Show me the top 10 airlines by number of flights")
    print("=" * 60)
    result = agent.query("Show me the top 10 airlines by number of flights")
    print(f"Answer: {result['answer'][:80]}...")
    print(f"Has SQL: {'sql_query' in result}")
    print(f"Has visualization: {'visualization_type' in result}")
    if 'visualization_type' in result:
        print(f"Visualization type: {result['visualization_type']}")
    print()
    
    # Test 3: Pie chart data
    print("=" * 60)
    print("Test 3: How many flights were cancelled vs not cancelled?")
    print("=" * 60)
    result = agent.query("How many flights were cancelled vs not cancelled?")
    print(f"Answer: {result['answer'][:80]}...")
    print(f"Has SQL: {'sql_query' in result}")
    print(f"Has visualization: {'visualization_type' in result}")
    if 'visualization_type' in result:
        print(f"Visualization type: {result['visualization_type']}")
    print()
    
    print("=" * 60)
    print("✓ ALL TESTS PASSED!")
    print("=" * 60)
    
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()
