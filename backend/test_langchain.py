#!/usr/bin/env python
"""Test LangChain Google GenAI integration."""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.config import settings
from langchain_google_genai import ChatGoogleGenerativeAI

def test_langchain():
    """Test LangChain with Gemini."""
    print("=" * 60)
    print("Testing LangChain Google GenAI")
    print("=" * 60)

    if not settings.GOOGLE_API_KEY:
        print("\n❌ No GOOGLE_API_KEY found in .env")
        return False

    print(f"\n✓ API Key: {settings.GOOGLE_API_KEY[:20]}...")
    print(f"✓ Model: {settings.LLM_MODEL}")

    try:
        # Test with the configured model
        print(f"\n🧪 Testing model: {settings.LLM_MODEL}")
        llm = ChatGoogleGenerativeAI(
            model=settings.LLM_MODEL,
            temperature=0.0,
            google_api_key=settings.GOOGLE_API_KEY,
        )

        response = llm.invoke("Say hello in one word")
        print(f"✅ Response: {response.content}")

        return True

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_langchain()
    sys.exit(0 if success else 1)
