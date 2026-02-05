#!/usr/bin/env python
"""Check authentication setup for the SQL Agent."""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.config import settings

def check_auth():
    """Check authentication configuration."""
    print("=" * 60)
    print("SQL Agent Authentication Check")
    print("=" * 60)

    if settings.GOOGLE_API_KEY:
        print("\n✓ Using Google Gemini API Key")
        print(f"  API Key: {settings.GOOGLE_API_KEY[:20]}...")
        return True
    else:
        print("\n✗ No API Key found")
        print("\nYour organization has VPC Service Controls enabled,")
        print("which prevents service account access to Vertex AI.")
        print("\nTo fix this, you need to:")
        print("  1. Get a Gemini API key from: https://aistudio.google.com/apikey")
        print("  2. Add it to your .env file:")
        print("     GOOGLE_API_KEY=your_api_key_here")
        print("\nAlternatively, you can:")
        print("  - Access Vertex AI from within the VPC")
        print("  - Contact your GCP admin to modify VPC Service Controls")
        return False

if __name__ == "__main__":
    success = check_auth()
    sys.exit(0 if success else 1)
