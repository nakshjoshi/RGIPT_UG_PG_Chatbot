#!/usr/bin/env python3
"""
Test script to verify the UI improvements:
1. Sidebar toggle functionality
2. Full-width chat input
"""

import webbrowser
import requests
import time

def test_ui_improvements():
    """Test the UI improvements."""
    print("🧪 Testing UI Improvements")
    print("=" * 50)
    
    url = "http://localhost:8501"
    
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            print("✅ App is running successfully")
            
            print("\n📋 Manual Test Checklist:")
            print("\n🔧 Sidebar Toggle Test:")
            print("1. ✓ Close the sidebar using the X button")
            print("2. ✓ Look for the ☰ button in the top-left corner")
            print("3. ✓ Click the ☰ button to reopen sidebar")
            print("4. ✓ Alternatively, use the '☰ Menu' button in the main area")
            print("5. ✓ Verify sidebar opens and closes smoothly")
            
            print("\n📐 Chat Input Width Test:")
            print("1. ✓ Check that chat input uses full width of container")
            print("2. ✓ Type a long message to see text wrapping")
            print("3. ✓ Verify input box is properly sized on different screen sizes")
            print("4. ✓ Test that send button is positioned correctly")
            print("5. ✓ Confirm input remains visible after using sample questions")
            
            print("\n🎯 Expected Improvements:")
            print("   • ☰ Toggle button appears when sidebar is closed")
            print("   • Chat input uses full available width")
            print("   • Better responsive design on mobile")
            print("   • Smooth animations and transitions")
            
            # Open browser for testing
            webbrowser.open(url)
            
        else:
            print(f"❌ App returned status code: {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Could not connect to app: {e}")
        print("💡 Make sure the Streamlit app is running:")
        print("   streamlit run app.py")

def main():
    print("🎓 RGIPT UG/PG Ordinance Chatbot - UI Improvements Test")
    print("=" * 65)
    
    test_ui_improvements()
    
    print("\n" + "=" * 65)
    print("🎉 UI Test Ready!")
    print("Please manually verify the improvements in your browser.")
    print("\n💡 Key Features Added:")
    print("   1. 🔄 Sidebar toggle button (multiple methods)")
    print("   2. 📏 Full-width chat input with better responsiveness")
    print("   3. 🎨 Enhanced visual feedback and animations")

if __name__ == "__main__":
    main()
