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
    "What is the minimum attendance percentage required for students?",
    "What are the rules for semester examination and re-examination?", 
    "What are the consequences of academic dishonesty or cheating?",
    "What is the process for academic appeals and grievances?",
    "What are the fee payment deadlines and late fee penalties?",
    "What are the hostel allocation and disciplinary rules?",
    "What is the procedure for withdrawal or rustication from the institute?",
    "What are the academic progression and CGPA requirements?",
    "What are the thesis submission guidelines for PG students?",
    "What are the rules for semester registration and course enrollment?"
]

# UI Configuration
CHAT_INPUT_PLACEHOLDER = "📚 Ask me about RGIPT UG/PG ordinances, rules, regulations, academic policies..."
