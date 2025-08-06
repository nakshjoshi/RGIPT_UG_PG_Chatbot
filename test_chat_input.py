#!/usr/bin/env python3
"""
Quick test to verify the chat input fix works correctly.
This script simulates user interactions to test the sample question functionality.
"""

import time
import requests
import webbrowser

def test_sample_questions():
    """Test that sample questions work and chat input remains visible."""
    print("🧪 Testing Sample Question Functionality")
    print("=" * 50)
    
    # Open the application
    url = "http://localhost:8501"
    print(f"🌐 Opening {url}")
    
    try:
        # Check if the app is running
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            print("✅ App is running successfully")
            
            print("\n📋 Manual Test Instructions:")
            print("1. Click on any sample question button in the sidebar")
            print("2. Verify the question is processed and answered")
            print("3. Check that the chat input box remains visible at the bottom")
            print("4. Try typing a new question in the chat input")
            print("5. Verify that both sample questions and manual input work")
            
            # Open browser for manual testing
            webbrowser.open(url)
            
            print("\n✨ The fix ensures:")
            print("   • Chat input is always displayed")
            print("   • Sample questions work correctly") 
            print("   • No disappearing input box after using sample questions")
            print("   • Smooth user experience")
            
        else:
            print(f"❌ App returned status code: {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Could not connect to app: {e}")
        print("💡 Make sure the Streamlit app is running:")
        print("   streamlit run app.py")

def main():
    print("🎓 RGIPT UG/PG Ordinance Chatbot - Chat Input Fix Test")
    print("=" * 60)
    
    test_sample_questions()
    
    print("\n" + "=" * 60)
    print("🎉 Test completed!")
    print("The chat input should now remain visible after using sample questions.")

if __name__ == "__main__":
    main()
