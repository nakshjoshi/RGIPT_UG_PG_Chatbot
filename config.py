# Configuration file for RGIPT UG/PG Ordinance Chatbot

# Page Configuration
PAGE_TITLE = "RGIPT UG/PG Ordinance Assistant"
PAGE_ICON = "📚"

# PDF Configuration
UG_PDF_PATH = "UG_Ordinance.pdf"
PG_PDF_PATH = "PG Ordinance.pdf"
VECTOR_STORE_PATH = "vector_store"

# Document Processing Configuration
# Using smaller chunks for ordinance documents as they contain structured rules and regulations
CHUNK_SIZE = 800  # Smaller chunks for better precision with regulations
CHUNK_OVERLAP = 150  # More overlap to maintain context between rules

# Model Configuration
GEMINI_MODEL = "gemini-2.0-flash-exp"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# RAG Configuration
DEFAULT_K = 6  # Retrieve more chunks for comprehensive ordinance information

# Sample Questions for the Ordinance Chatbot
SAMPLE_QUESTIONS = [
    "What are the eligibility criteria for UG admission?",
    "What is the minimum CGPA requirement for PG programs?", 
    "What are the examination rules and regulations?",
    "What is the attendance requirement for students?",
    "What are the disciplinary actions for academic misconduct?",
    "What are the fee structure and refund policies?",
    "What are the hostel rules and regulations?",
    "What is the academic calendar and semester system?",
    "What are the graduation requirements?",
    "What are the research guidelines for PG students?"
]

# UI Configuration
CHAT_INPUT_PLACEHOLDER = "📚 Ask me about RGIPT UG/PG ordinances, rules, regulations, academic policies..."
