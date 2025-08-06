#!/usr/bin/env python3
"""
RGIPT UG/PG Ordinance Chatbot - Vector Database Builder

This script creates the vector database from UG and PG PDF documents.
Run this script first before starting the Streamlit app to ensure
the vector database is properly built and ready for queries.

Author: AI Assistant
Date: 2025
"""

import os
import sys
import time
from pathlib import Path
import google.generativeai as genai

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pdf_processor import OrdinancePDFProcessor
from rag_system import OrdinanceVectorStore
import config

def check_dependencies():
    """Check if all required dependencies are installed."""
    required_imports = [
        ('streamlit', 'streamlit'),
        ('google.generativeai', 'google-generativeai'),
        ('pypdf', 'pypdf'),
        ('pdfplumber', 'pdfplumber'),
        ('faiss', 'faiss-cpu'),
        ('sentence_transformers', 'sentence-transformers'),
        ('numpy', 'numpy'),
        ('pandas', 'pandas')
    ]
    
    missing_packages = []
    for import_name, package_name in required_imports:
        try:
            __import__(import_name)
        except ImportError:
            missing_packages.append(package_name)
    
    if missing_packages:
        print("❌ Missing required packages:")
        for pkg in missing_packages:
            print(f"   - {pkg}")
        print("\n💡 Install missing packages with:")
        print(f"pip install {' '.join(missing_packages)}")
        return False
    
    return True

def check_pdf_files():
    """Check if PDF files exist and fix naming if necessary."""
    print("🔍 Checking PDF files...")
    
    # Expected file names from config
    expected_files = [config.UG_PDF_PATH, config.PG_PDF_PATH]
    
    # Check what files actually exist
    workspace_dir = os.path.dirname(os.path.abspath(__file__))
    actual_files = []
    
    for file in os.listdir(workspace_dir):
        if file.endswith('.pdf') and ('UG' in file.upper() or 'PG' in file.upper()):
            actual_files.append(file)
    
    print(f"📁 Found PDF files: {actual_files}")
    print(f"📋 Expected files: {expected_files}")
    
    # Fix file names if necessary
    for expected in expected_files:
        if not os.path.exists(expected):
            # Look for similar file
            for actual in actual_files:
                if 'UG' in expected.upper() and 'UG' in actual.upper():
                    print(f"🔄 Renaming {actual} to {expected}")
                    os.rename(actual, expected)
                    break
                elif 'PG' in expected.upper() and 'PG' in actual.upper():
                    print(f"🔄 Renaming {actual} to {expected}")
                    os.rename(actual, expected)
                    break
    
    # Final check
    missing_files = [f for f in expected_files if not os.path.exists(f)]
    
    if missing_files:
        print("❌ Missing PDF files:")
        for file in missing_files:
            print(f"   - {file}")
        print("\n💡 Please ensure the following files are in the project directory:")
        print("   - UG_Ordinance.pdf (UG ordinance document)")
        print("   - PG Ordinance.pdf (PG ordinance document)")
        return False
    
    print("✅ All PDF files found!")
    return True

def setup_api_key():
    """Setup Gemini API key for testing the system."""
    print("🔑 Setting up API key...")
    
    # Check for API key in environment or secrets file
    api_key = None
    
    # Try to get from environment
    api_key = os.getenv('GEMINI_API_KEY')
    
    # Try to get from streamlit secrets
    if not api_key:
        secrets_file = os.path.join('.streamlit', 'secrets.toml')
        if os.path.exists(secrets_file):
            try:
                import toml
                with open(secrets_file, 'r') as f:
                    secrets = toml.load(f)
                api_key = secrets.get('general', {}).get('GEMINI_API_KEY')
            except Exception as e:
                print(f"⚠️  Could not read secrets file: {e}")
    
    if not api_key:
        print("⚠️  No Gemini API key found!")
        print("💡 To use the full system, you need a Gemini API key.")
        print("   Get one from: https://makersuite.google.com/app/apikey")
        print("   Then create .streamlit/secrets.toml with:")
        print("   [general]")
        print("   GEMINI_API_KEY = \"your_api_key_here\"")
        print("\n📦 Continuing with vector database creation only...")
        return None
    
    try:
        genai.configure(api_key=api_key)
        # Test the API key
        model = genai.GenerativeModel('gemini-pro')
        test_response = model.generate_content("Hello")
        print("✅ API key is valid and working!")
        return api_key
    except Exception as e:
        print(f"❌ API key test failed: {e}")
        return None

def build_vector_database():
    """Build the vector database from PDF documents."""
    print("\n" + "="*60)
    print("🚀 BUILDING VECTOR DATABASE")
    print("="*60)
    
    # Initialize components
    print("🔧 Initializing components...")
    pdf_processor = OrdinancePDFProcessor(
        chunk_size=config.CHUNK_SIZE, 
        overlap=config.CHUNK_OVERLAP
    )
    vector_store = OrdinanceVectorStore(model_name=config.EMBEDDING_MODEL)
    
    # PDF paths
    pdf_paths = [config.UG_PDF_PATH, config.PG_PDF_PATH]
    vector_store_path = config.VECTOR_STORE_PATH
    
    # Check if vector store already exists
    if os.path.exists(vector_store_path) and os.path.exists(os.path.join(vector_store_path, "faiss_index")):
        print("📂 Existing vector store found!")
        response = input("Do you want to rebuild it? (y/N): ").strip().lower()
        if response != 'y' and response != 'yes':
            print("✅ Using existing vector store.")
            return True
        else:
            print("🗑️  Removing existing vector store...")
            import shutil
            shutil.rmtree(vector_store_path)
    
    # Process PDFs
    print(f"\n📚 Processing {len(pdf_paths)} PDF documents...")
    start_time = time.time()
    
    try:
        chunks = pdf_processor.process_documents(pdf_paths)
        
        if not chunks:
            print("❌ No content could be extracted from PDF files!")
            print("💡 Check if PDF files are text-based (not scanned images)")
            return False
        
        processing_time = time.time() - start_time
        print(f"✅ Successfully processed {len(chunks)} chunks in {processing_time:.2f} seconds")
        
        # Display chunk statistics
        ug_chunks = len([c for c in chunks if 'UG' in c.get('metadata', {}).get('document_type', '')])
        pg_chunks = len([c for c in chunks if 'PG' in c.get('metadata', {}).get('document_type', '')])
        
        print(f"   📊 UG Ordinance chunks: {ug_chunks}")
        print(f"   📊 PG Ordinance chunks: {pg_chunks}")
        
    except Exception as e:
        print(f"❌ Error processing PDFs: {e}")
        return False
    
    # Create embeddings
    print(f"\n🧠 Creating embeddings using {config.EMBEDDING_MODEL}...")
    embedding_start_time = time.time()
    
    try:
        vector_store.create_embeddings(chunks)
        embedding_time = time.time() - embedding_start_time
        print(f"✅ Created embeddings in {embedding_time:.2f} seconds")
        
    except Exception as e:
        print(f"❌ Error creating embeddings: {e}")
        return False
    
    # Save vector store
    print(f"\n💾 Saving vector store to {vector_store_path}...")
    try:
        vector_store.save(vector_store_path)
        print("✅ Vector store saved successfully!")
        
    except Exception as e:
        print(f"❌ Error saving vector store: {e}")
        return False
    
    total_time = time.time() - start_time
    print(f"\n🎉 Vector database built successfully in {total_time:.2f} seconds!")
    
    return True

def test_vector_database(api_key=None):
    """Test the vector database with sample queries."""
    if not api_key:
        print("\n⚠️  Skipping database test (no API key)")
        return True
    
    print("\n" + "="*60)
    print("🧪 TESTING VECTOR DATABASE")
    print("="*60)
    
    try:
        # Initialize RAG system
        print("🔧 Initializing RAG system...")
        vector_store = OrdinanceVectorStore(model_name=config.EMBEDDING_MODEL)
        vector_store.load(config.VECTOR_STORE_PATH)
        
        llm_client = genai.GenerativeModel(config.GEMINI_MODEL)
        
        from rag_system import OrdinanceRAGSystem
        rag_system = OrdinanceRAGSystem(vector_store, llm_client)
        
        # Test queries
        test_queries = [
            "What is the minimum attendance requirement?",
            "What are the examination rules for UG students?",
            "What are the fees for PG programs?"
        ]
        
        print("🔍 Running test queries...")
        for i, query in enumerate(test_queries, 1):
            print(f"\n📝 Test {i}: {query}")
            try:
                response = rag_system.query(query, k=3)
                print(f"✅ Response generated ({len(response['answer'])} characters)")
                print(f"📚 Sources: {', '.join(response['sources'])}")
                print(f"🎯 Scope: {response['scope']}")
            except Exception as e:
                print(f"❌ Test {i} failed: {e}")
        
        print("\n✅ Vector database testing completed!")
        return True
        
    except Exception as e:
        print(f"❌ Error testing vector database: {e}")
        return False

def main():
    """Main function to build the vector database."""
    print("🎓 RGIPT UG/PG Ordinance Chatbot - Vector Database Builder")
    print("=" * 70)
    print("This script will create the vector database from your PDF documents.")
    print()
    
    # Step 1: Check dependencies
    print("🔍 Step 1: Checking dependencies...")
    if not check_dependencies():
        print("❌ Please install missing dependencies and run again.")
        return False
    print("✅ All dependencies are installed!\n")
    
    # Step 2: Check PDF files
    print("🔍 Step 2: Checking PDF files...")
    if not check_pdf_files():
        print("❌ Please add the required PDF files and run again.")
        return False
    print()
    
    # Step 3: Setup API key (optional for vector DB creation)
    print("🔍 Step 3: Setting up API key...")
    api_key = setup_api_key()
    print()
    
    # Step 4: Build vector database
    print("🔍 Step 4: Building vector database...")
    if not build_vector_database():
        print("❌ Failed to build vector database.")
        return False
    print()
    
    # Step 5: Test the system (if API key available)
    if api_key:
        print("🔍 Step 5: Testing the system...")
        test_vector_database(api_key)
        print()
    
    # Final instructions
    print("=" * 70)
    print("🎉 SETUP COMPLETE!")
    print("=" * 70)
    print("Your RGIPT UG/PG Ordinance Chatbot is ready to use!")
    print()
    print("📋 Next steps:")
    print("1. Start the Streamlit app: streamlit run app.py")
    print("2. Open your browser to the provided URL")
    print("3. Start asking questions about RGIPT ordinances!")
    print()
    
    if not api_key:
        print("⚠️  Note: Add your Gemini API key to .streamlit/secrets.toml for full functionality")
        print("   Get your API key from: https://makersuite.google.com/app/apikey")
    
    print("📚 Sample questions you can ask:")
    for question in config.SAMPLE_QUESTIONS[:5]:
        print(f"   • {question}")
    
    return True

if __name__ == "__main__":
    success = main()
    if success:
        sys.exit(0)
    else:
        sys.exit(1)
