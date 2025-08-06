#!/usr/bin/env python3
"""
RGIPT UG/PG Ordinance Chatbot - Status Summary

This script provides a comprehensive status summary of your chatbot system.
"""

import os
import sys
from datetime import datetime

def print_header():
    """Print the status header."""
    print("=" * 80)
    print("🎓 RGIPT UG/PG ORDINANCE CHATBOT - SYSTEM STATUS")
    print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 80)

def check_files():
    """Check if all required files exist."""
    print("\n📂 FILE STATUS:")
    
    required_files = {
        "📱 Application Files": [
            "app.py",
            "config.py", 
            "pdf_processor.py",
            "rag_system.py"
        ],
        "🛠️ Utility Scripts": [
            "build_vector_db.py",
            "run_chatbot.py",
            "test_system.py"
        ],
        "📚 Data Files": [
            "UG_Ordinance.pdf",
            "PG Ordinance.pdf"
        ],
        "⚙️ Configuration": [
            "requirements.txt",
            ".streamlit/secrets.toml"
        ]
    }
    
    for category, files in required_files.items():
        print(f"\n{category}:")
        for file in files:
            status = "✅" if os.path.exists(file) else "❌"
            print(f"   {status} {file}")

def check_vector_store():
    """Check vector store status."""
    print("\n🗄️ VECTOR DATABASE STATUS:")
    
    vector_store_path = "vector_store"
    if not os.path.exists(vector_store_path):
        print("   ❌ Vector store directory not found")
        return False
    
    required_files = ["chunks.pkl", "embeddings.pkl", "faiss_index"]
    all_exist = True
    
    for file in required_files:
        path = os.path.join(vector_store_path, file)
        if os.path.exists(path):
            size = os.path.getsize(path)
            if size > 1024:
                size_str = f"{size / 1024:.1f} KB" if size < 1024*1024 else f"{size / (1024*1024):.1f} MB"
            else:
                size_str = f"{size} bytes"
            print(f"   ✅ {file} ({size_str})")
        else:
            print(f"   ❌ {file}")
            all_exist = False
    
    return all_exist

def check_dependencies():
    """Check if key dependencies are available."""
    print("\n📦 DEPENDENCY STATUS:")
    
    dependencies = [
        ("streamlit", "Streamlit"),
        ("google.generativeai", "Google Generative AI"),
        ("faiss", "FAISS"),
        ("sentence_transformers", "Sentence Transformers"),
        ("pdfplumber", "PDF Plumber"),
        ("numpy", "NumPy"),
        ("pandas", "Pandas")
    ]
    
    all_available = True
    for import_name, display_name in dependencies:
        try:
            __import__(import_name)
            print(f"   ✅ {display_name}")
        except ImportError:
            print(f"   ❌ {display_name}")
            all_available = False
    
    return all_available

def check_api_config():
    """Check API configuration."""
    print("\n🔑 API CONFIGURATION:")
    
    secrets_file = ".streamlit/secrets.toml"
    if not os.path.exists(secrets_file):
        print("   ❌ No secrets.toml file found")
        return False
    
    try:
        with open(secrets_file, 'r') as f:
            content = f.read()
            if 'GEMINI_API_KEY' in content:
                if 'your_api_key_here' in content:
                    print("   ⚠️  API key placeholder found - needs to be replaced")
                    return False
                else:
                    print("   ✅ API key configured")
                    return True
            else:
                print("   ❌ No GEMINI_API_KEY found in secrets")
                return False
    except Exception as e:
        print(f"   ❌ Error reading secrets file: {e}")
        return False

def get_system_stats():
    """Get system statistics."""
    print("\n📊 SYSTEM STATISTICS:")
    
    # Vector store stats
    try:
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        from rag_system import OrdinanceVectorStore
        import config
        
        vector_store = OrdinanceVectorStore()
        vector_store.load(config.VECTOR_STORE_PATH)
        
        ug_chunks = len([c for c in vector_store.chunks if 'UG' in c.get('metadata', {}).get('document_type', '')])
        pg_chunks = len([c for c in vector_store.chunks if 'PG' in c.get('metadata', {}).get('document_type', '')])
        
        print(f"   📚 Total chunks: {len(vector_store.chunks)}")
        print(f"   📖 UG chunks: {ug_chunks}")
        print(f"   📗 PG chunks: {pg_chunks}")
        print(f"   🧠 Embedding model: {config.EMBEDDING_MODEL}")
        print(f"   🤖 LLM model: {config.GEMINI_MODEL}")
        print(f"   📏 Chunk size: {config.CHUNK_SIZE}")
        print(f"   🔄 Overlap: {config.CHUNK_OVERLAP}")
        
    except Exception as e:
        print(f"   ❌ Could not load vector store: {e}")

def show_usage_instructions():
    """Show usage instructions."""
    print("\n💡 USAGE INSTRUCTIONS:")
    print("   🚀 Quick Start:     python run_chatbot.py")
    print("   🧪 Test System:     python test_system.py")
    print("   🔨 Rebuild DB:      python build_vector_db.py")
    print("   📱 Manual Start:    streamlit run app.py")
    print("   🌐 URL:             http://localhost:8501")

def main():
    """Main function."""
    print_header()
    
    # Check components
    check_files()
    
    deps_ok = check_dependencies()
    vector_ok = check_vector_store()
    api_ok = check_api_config()
    
    get_system_stats()
    show_usage_instructions()
    
    # Overall status
    print("\n" + "=" * 80)
    print("🎯 OVERALL STATUS:")
    
    if deps_ok and vector_ok and api_ok:
        print("   🎉 System is READY! All components are working.")
        print("   ▶️  Run: python run_chatbot.py")
    elif deps_ok and vector_ok:
        print("   ⚠️  System is PARTIALLY READY (no API key configured)")
        print("   🔑 Configure API key in .streamlit/secrets.toml")
        print("   ▶️  Run: python run_chatbot.py")
    elif deps_ok:
        print("   🔧 Dependencies OK, but vector database needs setup")
        print("   ▶️  Run: python build_vector_db.py")
    else:
        print("   ❌ System needs setup")
        print("   ▶️  Run: pip install -r requirements.txt")
    
    print("\n📚 Your RGIPT UG/PG Ordinance Chatbot helps with:")
    print("   • Academic regulations and policies")
    print("   • Examination rules and grading")
    print("   • Student conduct guidelines")
    print("   • Fee structures and deadlines")
    print("   • Hostel and campus regulations")
    
    print("\n📖 Documentation: README.md")
    print("🆘 Support: Run test_system.py for detailed diagnostics")
    print("=" * 80)

if __name__ == "__main__":
    main()
