#!/usr/bin/env python3
"""
Set Groq API Key for LinkedIn ML/DL Skills Analyzer
"""

import os

# Set your Groq API key
os.environ['GROQ_API_KEY'] = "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"

print("✅ Groq API key set successfully!")
print("🔑 Key:", os.environ.get('GROQ_API_KEY', 'Not set'))
print("\n🚀 You can now run the demo with Groq LLM support!")
print("   python demo.py")
