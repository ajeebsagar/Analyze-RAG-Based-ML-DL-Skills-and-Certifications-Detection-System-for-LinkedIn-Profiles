#!/usr/bin/env python3
"""
Simple LinkedIn Password Setup for Windows PowerShell
"""

import os
import sys

def set_linkedin_password():
    """Set LinkedIn password using simple input (works in PowerShell)"""
    print("🔐 LinkedIn Password Setup")
    print("=" * 40)
    
    # Set Groq API key
    os.environ['GROQ_API_KEY'] = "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"
    os.environ['LINKEDIN_EMAIL'] = "sriganesh957061@gmail.com"
    
    # Get password using simple input
    print("📧 Email: sriganesh957061@gmail.com")
    print("🔒 Enter your LinkedIn password (it will be visible):")
    password = input("Password: ").strip()
    
    if not password:
        print("❌ Password cannot be empty!")
        return False
    
    # Set environment variable
    os.environ['LINKEDIN_PASSWORD'] = password
    print("✅ Password set successfully!")
    
    return True

def run_demo():
    """Run the demo with sample data"""
    print("\n🧪 Running demo with sample data...")
    os.system("python demo.py")

def run_real_analysis():
    """Run real LinkedIn analysis"""
    print("\n🔍 Running real LinkedIn analysis...")
    try:
        # Import and run main workflow
        from main import run_complete_workflow
        
        # Run with 2 profiles first
        run_complete_workflow("jsr.csv", max_profiles=2)
        return True
        
    except Exception as e:
        print(f"❌ Error running analysis: {str(e)}")
        return False

def main():
    """Main function"""
    print("🚀 LinkedIn ML/DL Skills Analyzer")
    print("=" * 50)
    
    # Set password
    if not set_linkedin_password():
        return
    
    # Ask user what they want to do
    print("\n🎯 What would you like to do?")
    print("1. Run demo with sample data (safe)")
    print("2. Run real LinkedIn analysis (requires password)")
    print("3. Exit")
    
    while True:
        choice = input("\nEnter your choice (1-3): ").strip()
        
        if choice == "1":
            run_demo()
            break
            
        elif choice == "2":
            if run_real_analysis():
                print("✅ Analysis completed successfully!")
            else:
                print("❌ Analysis failed!")
            break
            
        elif choice == "3":
            print("👋 Goodbye!")
            break
            
        else:
            print("❌ Invalid choice! Please enter 1, 2, or 3.")

if __name__ == "__main__":
    main()
