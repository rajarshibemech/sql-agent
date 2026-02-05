#!/usr/bin/env python
"""Test Gemini API and list available models."""

import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.config import settings
import google.generativeai as genai

def list_models():
    """List available Gemini models."""
    print("=" * 60)
    print("Testing Gemini API Connection")
    print("=" * 60)

    if not settings.GOOGLE_API_KEY:
        print("\n❌ No GOOGLE_API_KEY found in .env")
        return False

    print(f"\n✓ API Key found: {settings.GOOGLE_API_KEY[:20]}...")

    try:
        # Configure the API
        genai.configure(api_key=settings.GOOGLE_API_KEY)

        print("\n📋 Available models:")
        print("-" * 60)

        for model in genai.list_models():
            if 'generateContent' in model.supported_generation_methods:
                print(f"  • {model.name}")
                print(f"    Display name: {model.display_name}")
                print()

        print("\n✅ Trying a simple test with gemini-pro...")
        model = genai.GenerativeModel('gemini-pro')
        response = model.generate_content("Say hello")
        print(f"Response: {response.text[:100]}")

        return True

    except Exception as e:
        print(f"\n❌ Error: {e}")
        return False

if __name__ == "__main__":
    success = list_models()
    sys.exit(0 if success else 1)
