#!/usr/bin/env python3
"""
Test Groq API Integration
"""

import os
import sys

# Set environment variables
os.environ['GROQ_API_KEY'] = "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"

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from linkedin_rag_system import LinkedInRAGSystem

def test_groq_integration():
    """Test if Groq API is working"""
    print("🧪 Testing Groq API Integration...")
    
    try:
        # Initialize RAG system
        rag_system = LinkedInRAGSystem()
        print("✅ RAG system initialized successfully")
        
        # Check if LLM is available
        if rag_system.llm:
            print(f"✅ LLM initialized: {type(rag_system.llm).__name__}")
            
            # Test a simple query
            print("🧠 Testing LLM with a simple query...")
            
            from langchain.prompts import PromptTemplate
            from langchain.chains import LLMChain
            
            prompt = PromptTemplate(
                input_variables=["question"],
                template="Answer this question in one sentence: {question}"
            )
            
            chain = LLMChain(llm=rag_system.llm, prompt=prompt)
            
            result = chain.invoke({"question": "What is machine learning?"})
            
            # Extract the text from the result
            if hasattr(result, 'content'):
                answer = result.content
            elif hasattr(result, 'text'):
                answer = result.text
            elif isinstance(result, dict) and 'text' in result:
                answer = result['text']
            else:
                answer = str(result)
            
            print(f"✅ LLM Response: {answer}")
            
        else:
            print("❌ LLM not initialized")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_groq_integration()
