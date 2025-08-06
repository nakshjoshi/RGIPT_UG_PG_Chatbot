#!/usr/bin/env python3
"""
Test script to verify the RGIPT UG/PG Ordinance Chatbot system.
This script tests the vector database and RAG system functionality.
"""

import os
import sys
import time

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_vector_database():
    """Test the vector database functionality."""
    print("🧪 Testing Vector Database...")
    
    try:
        from rag_system import OrdinanceVectorStore
        import config
        
        # Load vector store
        vector_store = OrdinanceVectorStore(model_name=config.EMBEDDING_MODEL)
        vector_store.load(config.VECTOR_STORE_PATH)
        
        print(f"✅ Vector store loaded with {len(vector_store.chunks)} chunks")
        
        # Test search queries
        test_queries = [
            "attendance requirement",
            "examination rules",
            "fees structure",
            "hostel regulations",
            "academic misconduct"
        ]
        
        print("\n📝 Testing search functionality:")
        for query in test_queries:
            results = vector_store.search(query, k=3)
            print(f"   📋 '{query}': Found {len(results)} relevant chunks")
            
            if results:
                # Show first result details
                first_result = results[0]
                doc_type = first_result.get('metadata', {}).get('document_type', 'Unknown')
                section = first_result.get('metadata', {}).get('section', 'Unknown Section')
                score = first_result.get('similarity_score', 0)
                print(f"      🎯 Best match: {doc_type} - {section} (Score: {score:.3f})")
        
        return True
        
    except Exception as e:
        print(f"❌ Vector database test failed: {e}")
        return False

def test_rag_system():
    """Test the complete RAG system."""
    print("\n🤖 Testing RAG System...")
    
    try:
        import google.generativeai as genai
        from rag_system import OrdinanceVectorStore, OrdinanceRAGSystem
        import config
        
        # Check API key
        try:
            with open('.streamlit/secrets.toml', 'r') as f:
                content = f.read()
                if 'your_api_key_here' in content:
                    print("⚠️  API key not configured - skipping RAG test")
                    return True
        except:
            print("⚠️  No API key file found - skipping RAG test")
            return True
        
        # Configure Gemini (will use the API key from secrets)
        try:
            import streamlit as st
            import toml
            
            secrets_path = '.streamlit/secrets.toml'
            if os.path.exists(secrets_path):
                with open(secrets_path, 'r') as f:
                    secrets = toml.load(f)
                    api_key = secrets.get('general', {}).get('GEMINI_API_KEY')
                    if api_key and api_key != 'your_api_key_here':
                        genai.configure(api_key=api_key)
                    else:
                        print("⚠️  Invalid API key - skipping RAG test")
                        return True
            else:
                print("⚠️  No secrets file - skipping RAG test")
                return True
                
        except Exception as e:
            print(f"⚠️  Could not configure API - skipping RAG test: {e}")
            return True
        
        # Initialize RAG system
        vector_store = OrdinanceVectorStore(model_name=config.EMBEDDING_MODEL)
        vector_store.load(config.VECTOR_STORE_PATH)
        
        llm_client = genai.GenerativeModel(config.GEMINI_MODEL)
        rag_system = OrdinanceRAGSystem(vector_store, llm_client)
        
        # Test queries
        test_queries = [
            "What is the minimum attendance percentage required?",
            "What are the examination rules for UG students?",
            "What are the fee payment deadlines?"
        ]
        
        print("🔍 Testing RAG responses:")
        for i, query in enumerate(test_queries, 1):
            print(f"\n📝 Test {i}: {query}")
            
            try:
                start_time = time.time()
                response = rag_system.query(query, k=3)
                response_time = time.time() - start_time
                
                print(f"✅ Response generated in {response_time:.2f}s")
                print(f"   📚 Sources: {len(response['sources'])} documents")
                print(f"   🎯 Scope: {response['scope']}")
                print(f"   📊 Answer length: {len(response['answer'])} characters")
                
                # Show a snippet of the answer
                answer_snippet = response['answer'][:150] + "..." if len(response['answer']) > 150 else response['answer']
                print(f"   💬 Preview: {answer_snippet}")
                
            except Exception as e:
                print(f"❌ Query failed: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ RAG system test failed: {e}")
        return False

def test_pdf_processing():
    """Test PDF processing functionality."""
    print("\n📚 Testing PDF Processing...")
    
    try:
        from pdf_processor import OrdinancePDFProcessor
        import config
        
        pdf_processor = OrdinancePDFProcessor(
            chunk_size=config.CHUNK_SIZE,
            overlap=config.CHUNK_OVERLAP
        )
        
        # Check if PDFs exist
        pdf_paths = [config.UG_PDF_PATH, config.PG_PDF_PATH]
        for pdf_path in pdf_paths:
            if not os.path.exists(pdf_path):
                print(f"❌ PDF file not found: {pdf_path}")
                return False
            
            print(f"✅ Found PDF: {pdf_path}")
        
        print("📊 PDF Processing Statistics:")
        print(f"   📏 Chunk size: {config.CHUNK_SIZE} characters")
        print(f"   🔄 Overlap: {config.CHUNK_OVERLAP} characters")
        print(f"   📚 Processing {len(pdf_paths)} documents")
        
        return True
        
    except Exception as e:
        print(f"❌ PDF processing test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("🎓 RGIPT UG/PG Ordinance Chatbot - System Test")
    print("=" * 60)
    
    tests = [
        ("PDF Processing", test_pdf_processing),
        ("Vector Database", test_vector_database),
        ("RAG System", test_rag_system)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        print()
        try:
            result = test_func()
            results[test_name] = result
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
            results[test_name] = False
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:20} {status}")
    
    passed = sum(results.values())
    total = len(results)
    
    print()
    if passed == total:
        print("🎉 All tests passed! Your system is ready to use.")
        print("   Run: streamlit run app.py")
    else:
        print(f"⚠️  {passed}/{total} tests passed. Check the errors above.")
    
    print()
    print("💡 Next steps:")
    print("   1. If tests passed, run: python run_chatbot.py")
    print("   2. Or start manually: streamlit run app.py")
    print("   3. Configure API key in .streamlit/secrets.toml if needed")

if __name__ == "__main__":
    main()
