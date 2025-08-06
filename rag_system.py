import numpy as np
import faiss
import pickle
import os
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any
import google.generativeai as genai

class OrdinanceVectorStore:
    """Vector store optimized for ordinance documents with enhanced search capabilities."""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        try:
            # Initialize with explicit device handling for better compatibility
            import torch
            device = 'cpu'  # Force CPU to avoid device conflicts
            self.model = SentenceTransformer(model_name, device=device)
        except Exception as e:
            print(f"Error initializing sentence transformer: {e}")
            # Fallback to a simpler model if the main one fails
            self.model = SentenceTransformer('all-MiniLM-L6-v2', device='cpu')
        
        self.chunks = []
        self.embeddings = None
        self.index = None
        self.dimension = 384  # Dimension for all-MiniLM-L6-v2
    
    def create_embeddings(self, chunks: List[Dict[str, Any]]):
        """Create embeddings for the document chunks."""
        print(f"Creating embeddings for {len(chunks)} chunks...")
        
        # Store chunks
        self.chunks = chunks
        
        # Extract text for embedding
        texts = []
        for chunk in chunks:
            # Combine text with metadata for better context
            text = chunk['text']
            metadata = chunk.get('metadata', {})
            
            # Add document type and section info to the text for better retrieval
            if 'document_type' in metadata:
                text = f"[{metadata['document_type']}] {text}"
            if 'section' in metadata:
                text = f"Section: {metadata['section']} | {text}"
            
            texts.append(text)
        
        # Create embeddings
        embeddings = self.model.encode(texts, show_progress_bar=True)
        self.embeddings = np.array(embeddings).astype('float32')
        
        # Create FAISS index
        self.index = faiss.IndexFlatIP(self.dimension)  # Using Inner Product for cosine similarity
        
        # Normalize embeddings for cosine similarity
        faiss.normalize_L2(self.embeddings)
        
        # Add embeddings to index
        self.index.add(self.embeddings)
        
        print(f"Created vector store with {len(chunks)} chunks")
    
    def search(self, query: str, k: int = 6, document_type: str = None) -> List[Dict[str, Any]]:
        """Search for relevant chunks with optional document type filtering."""
        if self.index is None:
            return []
        
        # Create query embedding
        query_embedding = self.model.encode([query])
        query_embedding = query_embedding.astype('float32')
        
        # Normalize query embedding
        faiss.normalize_L2(query_embedding)
        
        # Search with more results to allow for filtering
        search_k = min(k * 3, len(self.chunks))  # Get more results for filtering
        scores, indices = self.index.search(query_embedding, search_k)
        
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < len(self.chunks):
                chunk = self.chunks[idx].copy()
                chunk['similarity_score'] = float(score)
                
                # Filter by document type if specified
                if document_type:
                    chunk_doc_type = chunk.get('metadata', {}).get('document_type', '')
                    if document_type.upper() not in chunk_doc_type.upper():
                        continue
                
                results.append(chunk)
        
        # Return top k results after filtering
        return results[:k]
    
    def save(self, path: str):
        """Save the vector store to disk."""
        os.makedirs(path, exist_ok=True)
        
        # Save FAISS index
        if self.index is not None:
            faiss.write_index(self.index, os.path.join(path, "faiss_index"))
        
        # Save chunks and embeddings
        with open(os.path.join(path, "chunks.pkl"), 'wb') as f:
            pickle.dump(self.chunks, f)
        
        if self.embeddings is not None:
            with open(os.path.join(path, "embeddings.pkl"), 'wb') as f:
                pickle.dump(self.embeddings, f)
        
        print(f"Vector store saved to {path}")
    
    def load(self, path: str):
        """Load the vector store from disk."""
        try:
            # Load FAISS index
            index_path = os.path.join(path, "faiss_index")
            if os.path.exists(index_path):
                self.index = faiss.read_index(index_path)
            
            # Load chunks
            chunks_path = os.path.join(path, "chunks.pkl")
            if os.path.exists(chunks_path):
                with open(chunks_path, 'rb') as f:
                    self.chunks = pickle.load(f)
            
            # Load embeddings
            embeddings_path = os.path.join(path, "embeddings.pkl")
            if os.path.exists(embeddings_path):
                with open(embeddings_path, 'rb') as f:
                    self.embeddings = pickle.load(f)
            
            print(f"Vector store loaded from {path}")
            print(f"Loaded {len(self.chunks)} chunks")
            
        except Exception as e:
            print(f"Error loading vector store: {e}")

class OrdinanceRAGSystem:
    """RAG system specifically designed for ordinance documents."""
    
    def __init__(self, vector_store: OrdinanceVectorStore, llm_client):
        self.vector_store = vector_store
        self.llm_client = llm_client
    
    def create_ordinance_prompt(self, query: str, context_chunks: List[Dict[str, Any]]) -> str:
        """Create a specialized prompt for ordinance queries."""
        
        # Organize context by document type
        ug_context = []
        pg_context = []
        general_context = []
        
        for chunk in context_chunks:
            doc_type = chunk.get('metadata', {}).get('document_type', '')
            if 'UG' in doc_type:
                ug_context.append(chunk)
            elif 'PG' in doc_type:
                pg_context.append(chunk)
            else:
                general_context.append(chunk)
        
        # Build context sections
        context_sections = []
        
        if ug_context:
            ug_text = "\n\n".join([f"• {chunk['text']}" for chunk in ug_context])
            context_sections.append(f"=== UG ORDINANCE INFORMATION ===\n{ug_text}")
        
        if pg_context:
            pg_text = "\n\n".join([f"• {chunk['text']}" for chunk in pg_context])
            context_sections.append(f"=== PG ORDINANCE INFORMATION ===\n{pg_text}")
        
        if general_context:
            general_text = "\n\n".join([f"• {chunk['text']}" for chunk in general_context])
            context_sections.append(f"=== ADDITIONAL INFORMATION ===\n{general_text}")
        
        context = "\n\n".join(context_sections)
        
        prompt = f"""You are RGIPT Ordinance Assistant, an expert AI assistant specializing in RGIPT (Rajiv Gandhi Institute of Petroleum Technology) UG and PG ordinances, rules, regulations, and academic policies.

Your role is to provide accurate, comprehensive, and helpful information about:
- Academic regulations and policies
- Admission criteria and procedures  
- Examination rules and grading systems
- Student conduct and disciplinary actions
- Fee structures and financial policies
- Hostel and campus regulations
- Research guidelines and thesis requirements
- Academic calendar and important deadlines

CONTEXT FROM RGIPT ORDINANCES:
{context}

INSTRUCTIONS:
1. Provide accurate answers based ONLY on the ordinance information provided
2. If the query relates to both UG and PG, clearly distinguish between them
3. Quote specific rules, sections, or article numbers when applicable
4. If information is not available in the provided context, clearly state this
5. For policy questions, provide the exact requirements and procedures
6. Use clear formatting with bullet points and sections for complex information
7. Be precise about deadlines, percentages, and specific requirements

STUDENT QUERY: {query}

RESPONSE (provide a comprehensive, accurate answer based on the ordinance information):"""
        
        return prompt
    
    def detect_query_scope(self, query: str) -> str:
        """Detect if query is specific to UG, PG, or both."""
        query_lower = query.lower()
        
        ug_keywords = ['undergraduate', 'ug', 'bachelor', 'b.tech', 'btech', 'graduation']
        pg_keywords = ['postgraduate', 'pg', 'master', 'm.tech', 'mtech', 'phd', 'doctorate', 'research']
        
        has_ug = any(keyword in query_lower for keyword in ug_keywords)
        has_pg = any(keyword in query_lower for keyword in pg_keywords)
        
        if has_ug and not has_pg:
            return "UG"
        elif has_pg and not has_ug:
            return "PG"
        else:
            return "BOTH"
    
    def query(self, question: str, k: int = 6) -> Dict[str, Any]:
        """Process a query and return a response with sources."""
        try:
            # Detect query scope
            scope = self.detect_query_scope(question)
            
            # Search for relevant chunks
            if scope == "UG":
                relevant_chunks = self.vector_store.search(question, k=k, document_type="UG_Ordinance")
                if len(relevant_chunks) < k//2:  # If not enough UG-specific results, add general search
                    additional_chunks = self.vector_store.search(question, k=k-len(relevant_chunks))
                    relevant_chunks.extend(additional_chunks)
            elif scope == "PG":
                relevant_chunks = self.vector_store.search(question, k=k, document_type="PG_Ordinance")
                if len(relevant_chunks) < k//2:  # If not enough PG-specific results, add general search
                    additional_chunks = self.vector_store.search(question, k=k-len(relevant_chunks))
                    relevant_chunks.extend(additional_chunks)
            else:
                relevant_chunks = self.vector_store.search(question, k=k)
            
            if not relevant_chunks:
                return {
                    'answer': "I couldn't find relevant information in the RGIPT ordinances to answer your question. Please try rephrasing your query or ask about specific academic policies, regulations, or procedures.",
                    'sources': [],
                    'scope': scope
                }
            
            # Create prompt
            prompt = self.create_ordinance_prompt(question, relevant_chunks)
            
            # Generate response
            response = self.llm_client.generate_content(prompt)
            answer = response.text
            
            # Extract sources
            sources = []
            for chunk in relevant_chunks[:4]:  # Show top 4 sources
                metadata = chunk.get('metadata', {})
                doc_type = metadata.get('document_type', 'Unknown')
                section = metadata.get('section', 'Unknown Section')
                source = f"{doc_type} - {section}"
                if source not in sources:
                    sources.append(source)
            
            return {
                'answer': answer,
                'sources': sources,
                'scope': scope,
                'num_chunks_used': len(relevant_chunks)
            }
            
        except Exception as e:
            return {
                'answer': f"I apologize, but I encountered an error while processing your question: {str(e)}. Please try again with a different phrasing.",
                'sources': [],
                'scope': 'ERROR'
            }
