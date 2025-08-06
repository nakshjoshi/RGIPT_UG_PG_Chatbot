import streamlit as st
import google.generativeai as genai
import os
from pdf_processor import OrdinancePDFProcessor
from rag_system import OrdinanceVectorStore, OrdinanceRAGSystem
import time
import config  # Import configuration

# Page configuration
st.set_page_config(
    page_title=config.PAGE_TITLE,
    page_icon=config.PAGE_ICON,
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    /* Hide Streamlit elements but keep sidebar toggle */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Keep sidebar toggle button visible */
    [data-testid="collapsedControl"] {
        visibility: visible !important;
        display: block !important;
        position: fixed !important;
        top: 1rem !important;
        left: 1rem !important;
        z-index: 1000 !important;
        background: linear-gradient(135deg, #6f42c1 0%, #563d7c 100%) !important;
        border-radius: 8px !important;
        padding: 8px !important;
        box-shadow: 0 4px 15px rgba(111, 66, 193, 0.3) !important;
    }
    
    [data-testid="collapsedControl"] button {
        background: transparent !important;
        border: none !important;
        color: white !important;
    }
    
    /* Enhanced sidebar toggle - make it more prominent and always accessible */
    [data-testid="collapsedControl"] {
        transition: all 0.3s ease !important;
    }
    
    [data-testid="collapsedControl"]:hover {
        transform: scale(1.05) !important;
        box-shadow: 0 6px 20px rgba(111, 66, 193, 0.4) !important;
    }
    
    /* Custom sidebar toggle button for better UX */
    .custom-sidebar-toggle {
        position: fixed !important;
        top: 1rem !important;
        left: 1rem !important;
        z-index: 1001 !important;
        background: linear-gradient(135deg, #6f42c1 0%, #563d7c 100%) !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 12px !important;
        color: white !important;
        font-size: 16px !important;
        cursor: pointer !important;
        box-shadow: 0 4px 15px rgba(111, 66, 193, 0.3) !important;
        transition: all 0.3s ease !important;
        display: none !important;
    }
    
    .custom-sidebar-toggle:hover {
        transform: scale(1.05) !important;
        box-shadow: 0 6px 20px rgba(111, 66, 193, 0.4) !important;
    }
    
    /* Show custom toggle when sidebar is collapsed */
    .stApp[data-layout="wide"] .custom-sidebar-toggle {
        display: block !important;
    }
    
    /* Main app background */
    .main {
        background-color: #f8f9fa;
    }
    
    .main > div {
        padding-top: 1rem;
        padding-bottom: 2rem;
        max-width: 1200px;
        margin: 0 auto;
    }
    
    /* Header with modern design - Purple theme for ordinances */
    .main-header {
        background: linear-gradient(135deg, #6f42c1 0%, #563d7c 100%);
        padding: 2.5rem;
        border-radius: 20px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 8px 32px rgba(111, 66, 193, 0.3);
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    .main-header h1 {
        margin: 0;
        font-size: 2.5rem;
        font-weight: 700;
        text-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    }
    
    .main-header p {
        margin: 0.5rem 0 0 0;
        opacity: 0.95;
        font-size: 1.1rem;
    }
    
    /* Chat container */
    .chat-container {
        max-width: 100%;
        margin: 1rem 0;
    }
    
    /* Chat message styling with purple theme */
    .chat-message {
        padding: 1.5rem;
        border-radius: 15px;
        margin: 1.5rem 0;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
        line-height: 1.7;
        font-size: 1rem;
        border: 1px solid rgba(0, 0, 0, 0.05);
    }
    
    .user-message {
        background: linear-gradient(135deg, #f3e8ff 0%, #e9d5ff 100%);
        border-left: 5px solid #6f42c1;
        margin-left: 2rem;
        color: #4c1d95;
    }
    
    .assistant-message {
        background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
        border-left: 5px solid #28a745;
        margin-right: 2rem;
        color: #155724;
    }
    
    .chat-message strong {
        color: #2c3e50;
        font-weight: 600;
        font-size: 1.1rem;
    }
    
    /* Source info with purple theme */
    .source-info {
        background: linear-gradient(135deg, #f3e8ff 0%, #ddd6fe 100%);
        padding: 1rem;
        border-radius: 10px;
        margin-top: 1rem;
        font-size: 0.95rem;
        border-left: 4px solid #6f42c1;
        color: #4c1d95;
        font-weight: 500;
    }
    
    /* Scope indicator */
    .scope-indicator {
        display: inline-block;
        padding: 0.3rem 0.8rem;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }
    
    .scope-ug {
        background: linear-gradient(135deg, #28a745 0%, #20c997 100%);
        color: white;
    }
    
    .scope-pg {
        background: linear-gradient(135deg, #007bff 0%, #6f42c1 100%);
        color: white;
    }
    
    .scope-both {
        background: linear-gradient(135deg, #fd7e14 0%, #e83e8c 100%);
        color: white;
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background: linear-gradient(180deg, #f8f9fa 0%, #e9ecef 100%);
    }
    
    /* Better button styling with purple theme */
    .stButton > button {
        background: linear-gradient(135deg, #6f42c1 0%, #563d7c 100%);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.7rem 1.2rem;
        font-weight: 600;
        font-size: 0.9rem;
        transition: all 0.3s ease;
        box-shadow: 0 2px 10px rgba(111, 66, 193, 0.3);
        width: 100%;
        margin: 0.2rem 0;
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, #563d7c 0%, #452a5b 100%);
        transform: translateY(-2px);
        box-shadow: 0 4px 15px rgba(111, 66, 193, 0.4);
    }
    
    /* Enhanced chat input area - Full width with better styling */
    .stChatInput {
        position: sticky !important;
        bottom: 0 !important;
        background: white !important;
        border-radius: 15px !important;
        box-shadow: 0 -4px 20px rgba(0, 0, 0, 0.1) !important;
        border-top: 3px solid #6f42c1 !important;
        padding: 15px !important;
        margin: 20px 0 !important;
        z-index: 100 !important;
        width: 100% !important;
        max-width: 100% !important;
    }
    
    .stChatInput > div {
        background: white !important;
        border-radius: 12px !important;
        display: flex !important;
        align-items: flex-end !important;
        gap: 10px !important;
        width: 100% !important;
        max-width: 100% !important;
    }
    
    .stChatInput > div > div {
        background: white !important;
        border-radius: 12px !important;
        flex: 1 !important;
        position: relative !important;
        width: 100% !important;
        max-width: calc(100% - 60px) !important;
    }
    
    .stChatInput > div > div > textarea {
        border-radius: 12px !important;
        border: 2px solid #e9ecef !important;
        padding: 15px 60px 15px 15px !important;
        font-size: 1rem !important;
        background: #f8f9fa !important;
        color: #2c3e50 !important;
        min-height: 50px !important;
        resize: none !important;
        transition: all 0.3s ease !important;
        width: 100% !important;
        box-sizing: border-box !important;
    }
    
    .stChatInput > div > div > textarea:focus {
        border-color: #6f42c1 !important;
        background: white !important;
        box-shadow: 0 0 0 3px rgba(111, 66, 193, 0.1) !important;
        outline: none !important;
    }
    
    .stChatInput > div > div > textarea::placeholder {
        color: #6c757d !important;
        font-size: 0.95rem !important;
    }
    
    /* Chat input button - Better positioning */
    .stChatInput button {
        background: linear-gradient(135deg, #6f42c1 0%, #563d7c 100%) !important;
        border: none !important;
        border-radius: 50% !important;
        color: white !important;
        font-weight: 600 !important;
        width: 45px !important;
        height: 45px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        position: absolute !important;
        right: 8px !important;
        bottom: 8px !important;
        z-index: 10 !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 2px 10px rgba(111, 66, 193, 0.3) !important;
    }
    
    .stChatInput button:hover {
        background: linear-gradient(135deg, #563d7c 0%, #452a5b 100%) !important;
        transform: scale(1.05) !important;
        box-shadow: 0 4px 15px rgba(111, 66, 193, 0.4) !important;
    }
    
    .stChatInput button svg {
        width: 18px !important;
        height: 18px !important;
    }
    
    /* Spinner styling */
    .stSpinner > div {
        border-top-color: #6f42c1 !important;
        border-right-color: transparent !important;
        border-bottom-color: transparent !important;
        border-left-color: transparent !important;
    }
    
    /* Alert styling */
    .stAlert {
        border-radius: 12px;
        margin: 1rem 0;
        border: none;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
    }
    
    .stAlert[data-baseweb="notification"] {
        background: linear-gradient(135deg, #f3e8ff 0%, #e9d5ff 100%);
        color: #4c1d95;
    }
    
    /* Footer styling */
    .footer {
        margin-top: 4rem;
        margin-bottom: 2rem;
        padding: 2rem;
        text-align: center;
        color: #6c757d;
        font-size: 0.9rem;
        border-top: 2px solid #e9ecef;
        background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
        border-radius: 15px;
    }
    
    /* Slider styling */
    .stSlider > div > div > div {
        background: linear-gradient(135deg, #6f42c1 0%, #563d7c 100%);
    }
    
    /* Responsive design */
    @media (max-width: 768px) {
        .stChatInput {
            margin: 10px !important;
            padding: 10px !important;
            width: calc(100% - 20px) !important;
        }
        
        .stChatInput > div > div {
            max-width: calc(100% - 50px) !important;
        }
        
        .stChatInput > div > div > textarea {
            padding: 12px 50px 12px 12px !important;
            min-height: 45px !important;
            font-size: 0.95rem !important;
        }
        
        .stChatInput button {
            width: 40px !important;
            height: 40px !important;
            right: 6px !important;
            bottom: 6px !important;
        }
        
        [data-testid="collapsedControl"] {
            top: 0.5rem !important;
            left: 0.5rem !important;
            padding: 6px !important;
        }
        
        .custom-sidebar-toggle {
            top: 0.5rem !important;
            left: 0.5rem !important;
            padding: 8px !important;
            font-size: 14px !important;
        }
        
        .main-header {
            padding: 1.5rem;
            margin: 1rem;
        }
        
        .main-header h1 {
            font-size: 2rem;
        }
        
        .chat-message {
            margin-left: 0.5rem;
            margin-right: 0.5rem;
        }
        
        .user-message {
            margin-left: 0.5rem;
        }
        
        .assistant-message {
            margin-right: 0.5rem;
        }
    }
    
    /* Ensure visibility of all interactive elements */
    .stSelectbox, .stSlider, .stButton {
        margin: 0.5rem 0;
    }
    
    /* Header spacing fix */
    .stMarkdown h2, .stMarkdown h3 {
        color: #2c3e50;
        font-weight: 600;
        margin-top: 1.5rem;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

def initialize_ordinance_rag_system():
    """Initialize the RAG system for ordinance documents with caching."""
    
    # Check if API key is available from Streamlit secrets
    try:
        api_key = st.secrets["general"]["GEMINI_API_KEY"]
    except KeyError:
        st.error("❌ **Gemini API Key Not Found!**")
        st.markdown("""
        **For local development:**
        1. Create a `.streamlit/secrets.toml` file in your project directory
        2. Add your Gemini API key:
        ```toml
        [general]
        GEMINI_API_KEY = "your_api_key_here"
        ```
        
        **For Streamlit Cloud deployment:**
        1. Go to your app settings in Streamlit Cloud
        2. Add the secret in the "Secrets" section
        3. Use the same format as above
        
        **Get your API key from:** [Google AI Studio](https://makersuite.google.com/app/apikey)
        """)
        st.stop()
    
    if not api_key:
        st.error("❌ **Empty Gemini API Key!** Please check your secrets configuration.")
        st.stop()
    
    # Configure Gemini
    genai.configure(api_key=api_key)
    
    # Initialize components with configuration
    pdf_processor = OrdinancePDFProcessor(chunk_size=config.CHUNK_SIZE, overlap=config.CHUNK_OVERLAP)
    vector_store = OrdinanceVectorStore(model_name=config.EMBEDDING_MODEL)
    
    # PDF paths from configuration
    pdf_paths = [config.UG_PDF_PATH, config.PG_PDF_PATH]
    vector_store_path = config.VECTOR_STORE_PATH
    
    # Check if vector store exists
    if os.path.exists(vector_store_path) and os.path.exists(os.path.join(vector_store_path, "faiss_index")):
        st.info("Loading existing vector store...")
        vector_store.load(vector_store_path)
    else:
        # Check if PDF files exist
        missing_pdfs = [pdf for pdf in pdf_paths if not os.path.exists(pdf)]
        if missing_pdfs:
            st.error(f"PDF files not found: {', '.join(missing_pdfs)}. Please ensure the ordinance PDFs are in the same directory.")
            st.stop()
        
        with st.spinner("Processing ordinance documents and creating embeddings... This may take a few minutes."):
            # Process PDFs
            chunks = pdf_processor.process_documents(pdf_paths)
            
            if not chunks:
                st.error("No content could be extracted from the PDF files. Please check the file format.")
                st.stop()
            
            # Create embeddings
            vector_store.create_embeddings(chunks)
            
            # Save vector store
            vector_store.save(vector_store_path)
            
        st.success(f"Processed {len(chunks)} chunks from ordinance documents and vector store created successfully!")
    
    # Initialize Gemini 2.0 Flash client
    llm_client = genai.GenerativeModel(config.GEMINI_MODEL)
    
    # Create RAG system
    rag_system = OrdinanceRAGSystem(vector_store, llm_client)
    
    return rag_system

def display_chat_message(role, content, sources=None, scope=None):
    """Display a chat message with proper styling."""
    # Escape HTML content to prevent rendering issues
    content = content.replace('<', '&lt;').replace('>', '&gt;')
    
    if role == "user":
        st.markdown(f"""
        <div class="chat-container">
            <div class="chat-message user-message">
                <strong>🎓 You:</strong><br>
                {content}
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        # Add scope indicator
        scope_html = ""
        if scope:
            if scope == "UG":
                scope_html = '<span class="scope-indicator scope-ug">UG Focus</span>'
            elif scope == "PG":
                scope_html = '<span class="scope-indicator scope-pg">PG Focus</span>'
            elif scope == "BOTH":
                scope_html = '<span class="scope-indicator scope-both">UG & PG</span>'
        
        st.markdown(f"""
        <div class="chat-container">
            <div class="chat-message assistant-message">
                <strong>📚 RGIPT Ordinance Assistant:</strong><br>
                {scope_html}
                <br>{content}
            </div>
            {f'''<div class="source-info">
                <strong>📋 Sources:</strong> {', '.join(sources)}
            </div>''' if sources else ''}
        </div>
        """, unsafe_allow_html=True)

def main():
    # Add JavaScript for enhanced sidebar toggle functionality
    st.markdown("""
    <script>
    // Enhanced sidebar toggle functionality
    function addCustomSidebarToggle() {
        // Remove existing custom toggle if present
        const existingToggle = document.querySelector('.custom-sidebar-toggle');
        if (existingToggle) {
            existingToggle.remove();
        }
        
        // Create custom toggle button
        const toggleBtn = document.createElement('button');
        toggleBtn.className = 'custom-sidebar-toggle';
        toggleBtn.innerHTML = '☰';
        toggleBtn.title = 'Open Sidebar';
        
        // Add click handler
        toggleBtn.addEventListener('click', function() {
            // Try to find and click the collapsed control button
            const collapsedControl = document.querySelector('[data-testid="collapsedControl"] button');
            if (collapsedControl) {
                collapsedControl.click();
                // Hide the custom toggle temporarily
                toggleBtn.style.display = 'none';
                setTimeout(() => {
                    checkSidebarState();
                }, 100);
            }
        });
        
        document.body.appendChild(toggleBtn);
        
        function checkSidebarState() {
            const sidebar = document.querySelector('[data-testid="stSidebar"]');
            const collapsedControl = document.querySelector('[data-testid="collapsedControl"]');
            
            if (collapsedControl && collapsedControl.style.display !== 'none') {
                // Sidebar is collapsed, show custom toggle
                toggleBtn.style.display = 'block';
            } else {
                // Sidebar is open, hide custom toggle
                toggleBtn.style.display = 'none';
            }
        }
        
        // Monitor sidebar state changes
        const observer = new MutationObserver(function(mutations) {
            checkSidebarState();
        });
        
        observer.observe(document.body, {
            childList: true,
            subtree: true,
            attributes: true,
            attributeFilter: ['style', 'class']
        });
        
        // Initial check
        checkSidebarState();
    }
    
    // Initialize when DOM is ready
    setTimeout(addCustomSidebarToggle, 500);
    setTimeout(addCustomSidebarToggle, 1500);
    </script>
    """, unsafe_allow_html=True)
    
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>📚 RGIPT Ordinance Assistant</h1>
        <p>Your AI-powered guide for RGIPT UG & PG Ordinances, Rules & Regulations</p>
        <p><em>Powered by Google Gemini 2.0 Flash & Advanced RAG Technology</em></p>
    </div>
    """, unsafe_allow_html=True)
    
    # Add a manual sidebar toggle button as backup
    col1, col2, col3 = st.columns([1, 8, 1])
    with col1:
        if st.button("☰ Menu", help="Open/Close Sidebar", type="secondary"):
            # This will be handled by JavaScript
            st.markdown("""
            <script>
            const collapsedControl = document.querySelector('[data-testid="collapsedControl"] button');
            if (collapsedControl) {
                collapsedControl.click();
            }
            </script>
            """, unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("📋 About")
        st.markdown("""
        This chatbot provides accurate information about RGIPT UG and PG ordinances, rules, and academic regulations.
        
        **Features:**
        - 🤖 AI-powered responses using Gemini 2.0 Flash
        - 📚 RAG technology for accurate answers
        - 🔍 Source attribution for transparency
        - 🎯 UG/PG specific and combined queries
        - 📖 Structured ordinance analysis
        """)
        
        st.header("💡 Sample Questions")
        sample_questions = config.SAMPLE_QUESTIONS
        
        for i, question in enumerate(sample_questions):
            if st.button(f"❓ {question[:35]}...", key=f"sample_{i}", help=question):
                st.session_state.current_question = question
        
        st.header("⚙️ Settings")
        num_results = st.slider("Number of context chunks to retrieve", 4, 12, config.DEFAULT_K)
        
        # Document type filter
        doc_filter = st.selectbox(
            "Focus on specific program:",
            ["Both UG & PG", "UG Only", "PG Only"],
            key="doc_filter"
        )
        
        st.markdown("---")
        if st.button("🔄 Reset Chat", type="secondary"):
            st.session_state.messages = []
            st.rerun()
    
    # Initialize RAG system
    if 'ordinance_rag_system' not in st.session_state:
        st.session_state.ordinance_rag_system = initialize_ordinance_rag_system()
    
    # Initialize chat history
    if 'messages' not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": "Hello! 👋 I'm your RGIPT Ordinance Assistant powered by Gemini 2.0 Flash. I can help you with comprehensive information about:\n\n**🎓 Academic Regulations:**\n• Examination rules and grading policies\n• Attendance requirements and academic conduct\n• Academic progression and CGPA requirements\n• Semester registration and course enrollment\n\n**📋 Student Guidelines:**\n• Fee structure and payment deadlines\n• Hostel rules and campus regulations\n• Disciplinary actions and misconduct consequences\n• Academic appeals and grievance procedures\n\n**📚 Administrative Policies:**\n• Thesis submission guidelines for PG students\n• Degree conferment and graduation requirements\n• Withdrawal and rustication procedures\n• Academic calendar and important deadlines\n\nI'm here to help current students understand their rights, responsibilities, and academic policies. What specific ordinance information would you like to know about?",
                "sources": [],
                "scope": None
            }
        ]
    
    # Display chat history
    for message in st.session_state.messages:
        display_chat_message(
            message["role"], 
            message["content"], 
            message.get("sources", []),
            message.get("scope")
        )
    
    # Chat input with enhanced visibility (always show)
    st.markdown("""
    <div style="margin: 2rem 0; padding: 1rem; background: linear-gradient(135deg, #f3e8ff 0%, #e9d5ff 100%); border-radius: 15px; border: 2px solid #6f42c1; text-align: center;">
        <h3 style="color: #4c1d95; margin: 0;">💬 Ask About RGIPT Ordinances</h3>
        <p style="color: #4c1d95; margin: 0.5rem 0 0 0; font-size: 1rem;">Type your question about UG/PG rules, regulations, or academic policies ↓</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Create a container for the chat input to ensure full width
    chat_container = st.container()
    with chat_container:
        # Get user input from chat input or sample question
        user_input = st.chat_input(config.CHAT_INPUT_PLACEHOLDER)
    
    # Handle sample question selection
    if 'current_question' in st.session_state:
        user_input = st.session_state.current_question
        del st.session_state.current_question
    
    if user_input:
        # Add user message to chat
        st.session_state.messages.append({
            "role": "user",
            "content": user_input,
            "sources": [],
            "scope": None
        })
        
        # Display user message
        display_chat_message("user", user_input)
        
        # Generate response
        with st.spinner("Searching through RGIPT ordinances..."):
            try:
                # Query the RAG system
                response = st.session_state.ordinance_rag_system.query(user_input, k=num_results)
                
                # Add assistant response to chat
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": response['answer'],
                    "sources": response['sources'],
                    "scope": response.get('scope')
                })
                
                # Display assistant response
                display_chat_message(
                    "assistant", 
                    response['answer'], 
                    response['sources'],
                    response.get('scope')
                )
                
            except Exception as e:
                error_message = f"I apologize, but I encountered an error: {str(e)}"
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_message,
                    "sources": [],
                    "scope": "ERROR"
                })
                display_chat_message("assistant", error_message)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div class="footer">
        <p>🏛️ <strong>RGIPT Ordinance Assistant</strong> | Built with Streamlit, Google Gemini 2.0 Flash & Advanced RAG Technology</p>
        <p>⚠️ <em>This is an AI assistant. Please verify important information with official RGIPT ordinance documents.</em></p>
        <p>📧 For technical support or feedback, contact the development team.</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
