# 📚 RGIPT UG/PG Ordinance Chatbot

An intelligent AI-powered chatbot that provides comprehensive information about RGIPT (Rajiv Gandhi Institute of Petroleum Technology) UG and PG ordinances, rules, regulations, and academic policies.

## 🎯 Features

- **Comprehensive Ordinance Coverage**: Covers both UG and PG ordinances
- **Smart Document Understanding**: Advanced RAG (Retrieval-Augmented Generation) for accurate responses
- **Context-Aware Responses**: Distinguishes between UG and PG specific queries
- **Source Attribution**: Shows exactly which parts of the ordinances were used
- **Modern UI**: Beautiful, responsive interface with purple theme
- **Mobile Optimized**: Works perfectly on all devices

## 🚀 Quick Start

### 1. One-Click Setup & Run
```bash
# Complete setup and run in one command
python run_chatbot.py
```

### 2. Step-by-Step Setup

#### Install Dependencies
```bash
pip install -r requirements.txt
```

#### Build Vector Database
```bash
python build_vector_db.py
```

#### Configure API Key
Create `.streamlit/secrets.toml`:
```toml
[general]
GEMINI_API_KEY = "your_gemini_api_key_here"
```

#### Run the Application
```bash
streamlit run app.py
```

## 🧪 Testing

Test your system before use:
```bash
python test_system.py
```

## 📁 Project Structure

```
UG-PG-Chatbot/
├── 🎯 Main Application Files
│   ├── app.py                 # Streamlit web application
│   ├── config.py             # Configuration settings
│   ├── pdf_processor.py      # Enhanced PDF processing
│   └── rag_system.py         # RAG system implementation
│
├── 🛠️ Setup & Utility Scripts  
│   ├── build_vector_db.py    # Vector database builder
│   ├── run_chatbot.py        # Complete setup & run script
│   └── test_system.py        # System testing script
│
├── 📚 Data Files
│   ├── UG_Ordinance.pdf      # UG ordinance document
│   ├── PG Ordinance.pdf      # PG ordinance document
│   └── vector_store/         # Generated embeddings
│       ├── chunks.pkl
│       ├── embeddings.pkl
│       └── faiss_index
│
├── ⚙️ Configuration
│   ├── requirements.txt      # Python dependencies
│   ├── .streamlit/
│   │   └── secrets.toml      # API keys (create this)
│   └── .gitignore           # Git ignore file
│
└── 📖 Documentation
    └── README.md            # This file
```

## 🔧 System Architecture

### PDF Processing Pipeline
1. **Text Extraction**: Uses pdfplumber + PyPDF2 for robust extraction
2. **Smart Chunking**: Section-aware splitting preserves context
3. **Metadata Enhancement**: Adds document type and section information

### Vector Database
- **Embeddings**: all-MiniLM-L6-v2 model for semantic search
- **Storage**: FAISS index for fast similarity search
- **Chunks**: 134 total (39 UG + 95 PG ordinance chunks)

### RAG System
- **LLM**: Google Gemini 2.0 Flash for response generation
- **Retrieval**: Context-aware chunk selection
- **Scope Detection**: Automatically detects UG/PG specific queries

## 💡 Usage Examples

### Sample Questions You Can Ask:

**Academic Policies:**
- "What is the minimum attendance percentage required for students?"
- "What are the eligibility criteria for UG admission?"
- "What is the minimum CGPA requirement for PG programs?"
- "What are the examination rules and regulations?"

**Student Guidelines:**
- "What are the hostel rules and regulations?"
- "What are the disciplinary actions for academic misconduct?"
- "What is the process for academic appeals and grievances?"

**Administrative:**
- "What are the fee structure and refund policies?"
- "What are the graduation requirements?"
- "What is the academic calendar and semester system?"

### Query Types:
- **UG-specific**: Automatically detects and focuses on undergraduate content
- **PG-specific**: Targets postgraduate regulations
- **General**: Covers both UG and PG when applicable

## 🛠️ Advanced Usage

### Command Line Options

```bash
# Force rebuild vector database
python run_chatbot.py --rebuild-db

# Test system without starting app
python run_chatbot.py --test-only

# Use custom port
python run_chatbot.py --port 8502
```

### Configuration Options

Edit `config.py` to customize:

```python
# Chunking parameters
CHUNK_SIZE = 800          # Smaller for precise regulation lookup
CHUNK_OVERLAP = 150       # More overlap for context preservation

# Retrieval settings
DEFAULT_K = 6             # Number of chunks to retrieve
EMBEDDING_MODEL = "all-MiniLM-L6-v2"  # Sentence transformer model

# Model configuration
GEMINI_MODEL = "gemini-2.0-flash-exp"  # Latest Gemini model
```

## 📊 Performance Statistics

- **Processing Time**: ~8.5 seconds for complete vector database creation
- **Document Coverage**: 134 chunks from 2 PDF documents
- **Search Speed**: Sub-second semantic search
- **Response Time**: 3-10 seconds for complete RAG responses
- **Accuracy**: Context-aware responses with source attribution

## 🔍 Technical Details

### Smart Chunking Strategy
- **Section-Aware**: Preserves ordinance structure
- **Overlap Management**: Maintains context between chunks
- **Metadata Enhancement**: Adds document type and section info

### Embedding Strategy
- **Model**: all-MiniLM-L6-v2 (384 dimensions)
- **Normalization**: L2 normalized for cosine similarity
- **Index**: FAISS IndexFlatIP for efficient search

### Response Generation
- **Prompt Engineering**: Specialized for ordinance queries
- **Context Ranking**: Prioritizes most relevant sections
- **Source Attribution**: Links responses to specific documents

## 🚨 Troubleshooting

### Common Issues:

1. **Dependencies Not Found**
   ```bash
   pip install -r requirements.txt
   ```

2. **Vector Database Missing**
   ```bash
   python build_vector_db.py
   ```

3. **API Key Issues**
   - Get key from: https://makersuite.google.com/app/apikey
   - Add to `.streamlit/secrets.toml`

4. **PDF Processing Errors**
   - Ensure PDFs are text-based (not scanned images)
   - Check file permissions

5. **Port Already in Use**
   ```bash
   python run_chatbot.py --port 8502
   ```

### System Requirements:
- **Python**: 3.8 or higher
- **Memory**: 4GB RAM minimum (8GB recommended)
- **Storage**: 500MB free space
- **Network**: Internet connection for API calls

## 🔐 Security & Privacy

- **API Keys**: Stored locally in secrets.toml (not in git)
- **Data Processing**: All PDF processing done locally
- **No Data Logging**: Queries are not stored or logged
- **Secure Communication**: HTTPS used for API calls

## 📈 Performance Optimizations

- **Caching**: Vector store is saved and reused
- **Smart Search**: Filters results by document type when relevant
- **Efficient Chunking**: Preserves ordinance structure for better retrieval
- **Optimized Embeddings**: Uses efficient sentence transformer model

## 🤝 Support & Development

### Getting Help:
1. Run system test: `python test_system.py`
2. Check logs for specific error messages
3. Verify all dependencies are properly installed
4. Confirm PDF files are accessible and readable
5. Validate API key is correct and has sufficient quota

### Development:
- **Framework**: Streamlit for web interface
- **AI Model**: Google Gemini 2.0 Flash
- **Vector Search**: FAISS with sentence-transformers
- **PDF Processing**: PyPDF2 + pdfplumber

## 📄 License

This project is for educational and institutional use. Ensure you have proper rights to use the ordinance documents.

---

## 🎓 Built for RGIPT Community

This chatbot serves the RGIPT community by making ordinance information easily accessible. It's designed to help students, faculty, and staff quickly find accurate information about academic policies and regulations.

**Note**: This is an AI assistant. Always verify important information with official RGIPT ordinance documents for critical decisions.
Create `.streamlit/secrets.toml`:
```toml
[general]
GEMINI_API_KEY = "your_gemini_api_key_here"
```

### 3. Add PDF Files
Place your ordinance PDFs in the root directory:
- `UG_Ordinance.pdf`
- `PG_Ordinance.pdf`

### 4. Run the Application
```bash
streamlit run app.py
```

## 💡 Key Features Explained

### Smart Chunking Strategy
- **Smaller chunks (800 chars)** for precise regulation lookup
- **Section-aware splitting** preserves context of rules
- **Enhanced overlap (150 chars)** maintains regulation continuity

### Intelligent Query Processing
- **Scope Detection**: Automatically detects UG/PG specific queries
- **Document Filtering**: Can focus on specific program types
- **Context Ranking**: Prioritizes most relevant ordinance sections

### Enhanced PDF Processing
- **Dual Processing**: Uses both PyPDF2 and pdfplumber
- **Table Extraction**: Preserves tabular data from ordinances
- **Structure Recognition**: Identifies articles, sections, and chapters
- **Text Cleaning**: Fixes common PDF extraction issues

## 🎨 UI Features

### Visual Indicators
- **Scope Tags**: Shows if response covers UG, PG, or both
- **Source Attribution**: Links responses to specific ordinance sections
- **Purple Theme**: Distinct color scheme for ordinance focus

### User Experience
- **Sample Questions**: Pre-loaded common ordinance queries
- **Sticky Chat Input**: Natural conversation flow
- **Responsive Design**: Works on desktop and mobile
- **Sidebar Toggle**: Always accessible even when collapsed

## 📋 Sample Queries

The chatbot can answer questions like:

**Academic Policies:**
- "What are the eligibility criteria for UG admission?"
- "What is the minimum CGPA requirement for PG programs?"
- "What are the examination rules and regulations?"

**Student Guidelines:**
- "What is the attendance requirement for students?"
- "What are the hostel rules and regulations?"
- "What are the disciplinary actions for academic misconduct?"

**Administrative:**
- "What are the fee structure and refund policies?"
- "What are the graduation requirements?"
- "What is the academic calendar and semester system?"

## 🔧 Configuration Options

### Chunking Parameters
```python
CHUNK_SIZE = 800          # Smaller for precise regulation lookup
CHUNK_OVERLAP = 150       # More overlap for context preservation
```

### Retrieval Settings
```python
DEFAULT_K = 6             # Number of chunks to retrieve
EMBEDDING_MODEL = "all-MiniLM-L6-v2"  # Sentence transformer model
```

### Model Configuration
```python
GEMINI_MODEL = "gemini-2.0-flash-exp"  # Latest Gemini model
```

## 🚨 Important Notes

1. **PDF Quality**: Ensure ordinance PDFs are text-based, not scanned images
2. **API Limits**: Google Gemini has usage limits - monitor your usage
3. **Vector Store**: First run will take time to process and embed documents
4. **Updates**: When ordinances are updated, delete `vector_store/` folder to rebuild

## 📊 Performance Optimizations

- **Caching**: Vector store is saved and reused
- **Smart Search**: Filters results by document type when relevant
- **Efficient Chunking**: Preserves ordinance structure for better retrieval
- **Optimized Embeddings**: Uses efficient sentence transformer model

## 🤝 Support

For technical issues or feature requests:
1. Check the logs for specific error messages
2. Ensure all dependencies are properly installed
3. Verify PDF files are accessible and readable
4. Confirm API key is valid and has sufficient quota

## 📄 License

This project is for educational and institutional use. Ensure you have proper rights to use the ordinance documents.
