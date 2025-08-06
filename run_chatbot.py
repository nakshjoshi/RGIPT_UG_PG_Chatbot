#!/usr/bin/env python3
"""
RGIPT UG/PG Ordinance Chatbot - Complete Setup & Run Script

This script provides a complete setup and run solution for the RGIPT UG/PG 
Ordinance Chatbot. It handles vector database creation, dependency checking,
and running the Streamlit application.

Usage:
    python run_chatbot.py [options]

Options:
    --rebuild-db     Force rebuild the vector database
    --test-only      Only test the system without starting the app
    --port PORT      Specify the port for Streamlit (default: 8501)

Author: AI Assistant
Date: 2025
"""

import os
import sys
import argparse
import subprocess
import time
from pathlib import Path

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def print_banner():
    """Print the application banner."""
    print("=" * 80)
    print("🎓 RGIPT UG/PG ORDINANCE CHATBOT")
    print("📚 AI-Powered Assistant for Academic Regulations & Policies")
    print("=" * 80)
    print()

def check_system_requirements():
    """Check if the system meets all requirements."""
    print("🔍 Checking system requirements...")
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        return False
    
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    
    # Check if required files exist
    required_files = [
        "app.py",
        "config.py", 
        "pdf_processor.py",
        "rag_system.py",
        "build_vector_db.py",
        "requirements.txt"
    ]
    
    missing_files = [f for f in required_files if not os.path.exists(f)]
    if missing_files:
        print("❌ Missing required files:")
        for file in missing_files:
            print(f"   - {file}")
        return False
    
    print("✅ All required files found")
    return True

def install_dependencies():
    """Install required dependencies."""
    print("📦 Installing dependencies...")
    
    try:
        result = subprocess.run([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ], capture_output=True, text=True, check=True)
        
        print("✅ Dependencies installed successfully")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        print("Error output:", e.stderr)
        return False

def setup_vector_database(force_rebuild=False):
    """Setup the vector database."""
    vector_store_path = "vector_store"
    
    # Check if vector store exists and is not forced to rebuild
    if not force_rebuild and os.path.exists(vector_store_path):
        if os.path.exists(os.path.join(vector_store_path, "faiss_index")):
            print("✅ Vector database already exists")
            return True
    
    print("🔨 Building vector database...")
    
    try:
        # Run the vector database builder
        result = subprocess.run([
            sys.executable, "build_vector_db.py"
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Vector database created successfully")
            return True
        else:
            print("❌ Failed to create vector database")
            print("Error output:", result.stderr)
            return False
            
    except Exception as e:
        print(f"❌ Error creating vector database: {e}")
        return False

def check_api_configuration():
    """Check if API key is configured."""
    secrets_file = os.path.join(".streamlit", "secrets.toml")
    
    if not os.path.exists(secrets_file):
        print("⚠️  API key not configured")
        print("💡 Create .streamlit/secrets.toml with your Gemini API key")
        print("   Get your API key from: https://makersuite.google.com/app/apikey")
        return False
    
    try:
        with open(secrets_file, 'r') as f:
            content = f.read()
            if 'GEMINI_API_KEY' in content and 'your_api_key_here' not in content:
                print("✅ API key configured")
                return True
            else:
                print("⚠️  Please update your API key in .streamlit/secrets.toml")
                return False
    except Exception as e:
        print(f"❌ Error reading API configuration: {e}")
        return False

def test_system():
    """Test the system functionality."""
    print("🧪 Testing system functionality...")
    
    try:
        # Import required modules
        from pdf_processor import OrdinancePDFProcessor
        from rag_system import OrdinanceVectorStore, OrdinanceRAGSystem
        import config
        
        # Check vector store
        vector_store = OrdinanceVectorStore(model_name=config.EMBEDDING_MODEL)
        vector_store.load(config.VECTOR_STORE_PATH)
        
        if len(vector_store.chunks) == 0:
            print("❌ Vector store is empty")
            return False
        
        print(f"✅ Vector store loaded with {len(vector_store.chunks)} chunks")
        
        # Test basic search functionality
        results = vector_store.search("attendance", k=3)
        if len(results) > 0:
            print("✅ Search functionality working")
        else:
            print("⚠️  Search returned no results")
        
        return True
        
    except Exception as e:
        print(f"❌ System test failed: {e}")
        return False

def start_streamlit_app(port=8501):
    """Start the Streamlit application."""
    print(f"🚀 Starting Streamlit application on port {port}...")
    
    try:
        # Start Streamlit
        cmd = [sys.executable, "-m", "streamlit", "run", "app.py", "--server.port", str(port)]
        
        print("📱 The application will open in your web browser")
        print(f"🌐 URL: http://localhost:{port}")
        print("🛑 Press Ctrl+C to stop the application")
        print()
        
        subprocess.run(cmd)
        
    except KeyboardInterrupt:
        print("\n🛑 Application stopped by user")
    except Exception as e:
        print(f"❌ Failed to start application: {e}")

def main():
    """Main function."""
    parser = argparse.ArgumentParser(description="RGIPT UG/PG Ordinance Chatbot")
    parser.add_argument("--rebuild-db", action="store_true", help="Force rebuild vector database")
    parser.add_argument("--test-only", action="store_true", help="Test system without starting app")
    parser.add_argument("--port", type=int, default=8501, help="Streamlit port (default: 8501)")
    
    args = parser.parse_args()
    
    print_banner()
    
    # Step 1: Check system requirements
    if not check_system_requirements():
        sys.exit(1)
    
    # Step 2: Install dependencies
    print()
    if not install_dependencies():
        sys.exit(1)
    
    # Step 3: Setup vector database
    print()
    if not setup_vector_database(force_rebuild=args.rebuild_db):
        sys.exit(1)
    
    # Step 4: Check API configuration
    print()
    api_configured = check_api_configuration()
    
    # Step 5: Test system
    print()
    if not test_system():
        print("⚠️  System test failed, but you can still try running the app")
    
    if args.test_only:
        print()
        print("🎉 System test completed!")
        return
    
    # Step 6: Start the application
    print()
    print("=" * 80)
    print("🎉 SYSTEM READY!")
    print("=" * 80)
    
    if not api_configured:
        print("⚠️  Note: Configure your API key for full functionality")
    
    print("📚 Your RGIPT UG/PG Ordinance Chatbot includes:")
    print("   • 📖 Comprehensive UG & PG ordinance coverage")
    print("   • 🤖 AI-powered responses using Google Gemini")
    print("   • 🔍 Advanced RAG technology for accurate answers")
    print("   • 📋 Source attribution for transparency")
    print("   • 🎯 UG/PG specific and combined queries")
    print()
    
    start_streamlit_app(args.port)

if __name__ == "__main__":
    main()
