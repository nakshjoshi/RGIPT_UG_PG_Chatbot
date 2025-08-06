# 📚 RGIPT UG/PG Ordinance Chatbot

An intelligent AI-powered chatbot that provides comprehensive information about RGIPT (Rajiv Gandhi Institute of Petroleum Technology) UG and PG ordinances, rules, regulations, and academic policies.

## 🎯 Features

- **Comprehensive Ordinance Coverage**: Covers both UG and PG ordinances
- **Smart Document Understanding**: Advanced RAG (Retrieval-Augmented Generation) for accurate responses
- **Context-Aware Responses**: Distinguishes between UG and PG specific queries
- **Source Attribution**: Shows exactly which parts of the ordinances were used
- **Modern UI**: Beautiful, responsive interface with purple theme
- **Mobile Optimized**: Works perfectly on all devices

## 🚀 Technologies Used

- **Frontend**: Streamlit with custom CSS
- **AI Model**: Google Gemini 2.0 Flash
- **Vector Search**: FAISS with sentence-transformers
- **PDF Processing**: PyPDF2 + pdfplumber for enhanced text extraction
- **Embeddings**: all-MiniLM-L6-v2 model

## 📁 Project Structure

```
UG-PG-Chatbot/
├── app.py                 # Main Streamlit application
├── config.py             # Configuration settings
├── pdf_processor.py      # Enhanced PDF processing for ordinances
├── rag_system.py         # RAG system for ordinance queries
├── requirements.txt      # Python dependencies
├── .gitignore           # Git ignore file
├── UG_Ordinance.pdf     # UG ordinance document
├── PG_Ordinance.pdf     # PG ordinance document
├── .streamlit/
│   └── secrets.toml     # API keys (not in git)
└── vector_store/        # Generated embeddings (not in git)
    ├── chunks.pkl
    ├── embeddings.pkl
    └── faiss_index
```

## 🛠️ Setup Instructions

### 1. Clone and Setup
```bash
cd UG-PG-Chatbot
pip install -r requirements.txt
```

### 2. Configure API Key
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
