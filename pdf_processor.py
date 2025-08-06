import PyPDF2
import pdfplumber
from typing import List, Dict
import re

class OrdinancePDFProcessor:
    """Enhanced PDF processor specifically designed for ordinance documents."""
    
    def __init__(self, chunk_size: int = 800, overlap: int = 150):
        self.chunk_size = chunk_size
        self.overlap = overlap
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text from PDF using pdfplumber for better table and structure handling."""
        text = ""
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page_num, page in enumerate(pdf.pages):
                    # Extract text
                    page_text = page.extract_text()
                    if page_text:
                        # Clean and format the text
                        page_text = self.clean_text(page_text)
                        text += f"\n--- Page {page_num + 1} ---\n{page_text}\n"
                    
                    # Extract tables if present
                    tables = page.extract_tables()
                    if tables:
                        for table_num, table in enumerate(tables):
                            text += f"\n--- Table {table_num + 1} on Page {page_num + 1} ---\n"
                            text += self.format_table(table)
                            text += "\n"
        
        except Exception as e:
            print(f"Error with pdfplumber, falling back to PyPDF2: {e}")
            # Fallback to PyPDF2
            try:
                with open(pdf_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page_num, page in enumerate(pdf_reader.pages):
                        page_text = page.extract_text()
                        if page_text:
                            page_text = self.clean_text(page_text)
                            text += f"\n--- Page {page_num + 1} ---\n{page_text}\n"
            except Exception as e2:
                print(f"Error with PyPDF2 as well: {e2}")
                return ""
        
        return text
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize text for better processing."""
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Fix common PDF extraction issues
        text = re.sub(r'(\w)-\s+(\w)', r'\1\2', text)  # Fix hyphenated words split across lines
        
        # Normalize section headers and numbering
        text = re.sub(r'(\d+)\.(\d+)\.?', r'\n\1.\2.', text)  # Format section numbers
        text = re.sub(r'Article\s+(\d+)', r'\nArticle \1', text)  # Format articles
        text = re.sub(r'Chapter\s+(\d+)', r'\nChapter \1', text)  # Format chapters
        text = re.sub(r'Section\s+(\d+)', r'\nSection \1', text)  # Format sections
        
        # Clean up extra spaces and normalize
        text = re.sub(r'\n+', '\n', text)  # Remove multiple newlines
        text = text.strip()
        
        return text
    
    def format_table(self, table: List[List[str]]) -> str:
        """Format table data into readable text."""
        if not table:
            return ""
        
        formatted_table = ""
        for row in table:
            if row and any(cell for cell in row if cell):  # Skip empty rows
                row_text = " | ".join(str(cell or "").strip() for cell in row)
                formatted_table += f"{row_text}\n"
        
        return formatted_table
    
    def create_smart_chunks(self, text: str) -> List[Dict[str, any]]:
        """Create intelligent chunks based on document structure."""
        chunks = []
        
        # Split by major sections first
        sections = self.split_by_sections(text)
        
        for section_title, section_content in sections:
            # If section is small enough, keep as one chunk
            if len(section_content) <= self.chunk_size:
                chunks.append({
                    'text': f"{section_title}\n{section_content}",
                    'metadata': {
                        'section': section_title,
                        'type': 'complete_section',
                        'length': len(section_content)
                    }
                })
            else:
                # Split large sections into smaller chunks while preserving context
                section_chunks = self.split_large_section(section_title, section_content)
                chunks.extend(section_chunks)
        
        return chunks
    
    def split_by_sections(self, text: str) -> List[tuple]:
        """Split text by sections, chapters, or articles."""
        sections = []
        
        # Simplified pattern matching for ordinance documents
        lines = text.split('\n')
        current_section = "Introduction"
        current_content = ""
        
        for line in lines:
            line = line.strip()
            
            # Check if this line looks like a section header
            is_section_header = False
            
            # Look for common section patterns
            if (line.startswith('Article ') or 
                line.startswith('Chapter ') or 
                line.startswith('Section ') or
                line.startswith('--- Page ') or
                (len(line.split()) <= 6 and 
                 any(word in line.upper() for word in ['ORDINANCE', 'REGULATION', 'RULE', 'POLICY', 'PROCEDURE']))):
                
                # Save previous section
                if current_content.strip():
                    sections.append((current_section, current_content.strip()))
                
                # Start new section
                current_section = line if line else "Unknown Section"
                current_content = ""
                is_section_header = True
            
            if not is_section_header:
                current_content += line + "\n"
        
        # Add the last section
        if current_content.strip():
            sections.append((current_section, current_content.strip()))
        
        return sections
    
    def split_large_section(self, section_title: str, content: str) -> List[Dict[str, any]]:
        """Split large sections into smaller chunks with overlap."""
        chunks = []
        
        # Split by paragraphs first
        paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
        
        current_chunk = f"{section_title}\n\n"
        current_size = len(current_chunk)
        
        for i, paragraph in enumerate(paragraphs):
            paragraph_size = len(paragraph)
            
            # If adding this paragraph would exceed chunk size, save current chunk
            if current_size + paragraph_size > self.chunk_size and len(current_chunk.strip()) > len(section_title) + 10:
                chunks.append({
                    'text': current_chunk.strip(),
                    'metadata': {
                        'section': section_title,
                        'type': 'section_part',
                        'part': len(chunks) + 1,
                        'length': current_size
                    }
                })
                
                # Start new chunk with overlap
                overlap_text = self.get_overlap_text(current_chunk, self.overlap)
                current_chunk = f"{section_title}\n\n{overlap_text}\n\n{paragraph}"
                current_size = len(current_chunk)
            else:
                current_chunk += f"\n\n{paragraph}"
                current_size += paragraph_size + 2
        
        # Add the last chunk
        if len(current_chunk.strip()) > len(section_title) + 10:
            chunks.append({
                'text': current_chunk.strip(),
                'metadata': {
                    'section': section_title,
                    'type': 'section_part',
                    'part': len(chunks) + 1,
                    'length': current_size
                }
            })
        
        return chunks
    
    def get_overlap_text(self, text: str, overlap_size: int) -> str:
        """Get the last part of text for overlap."""
        if len(text) <= overlap_size:
            return text
        
        # Try to find a good breaking point (end of sentence)
        overlap_text = text[-overlap_size:]
        
        # Find the last sentence boundary
        last_period = overlap_text.rfind('.')
        last_newline = overlap_text.rfind('\n')
        
        break_point = max(last_period, last_newline)
        
        if break_point > overlap_size // 2:  # If we found a good break point
            return overlap_text[break_point + 1:].strip()
        else:
            return overlap_text.strip()
    
    def process_multiple_documents(self, pdf_paths: List[str]) -> List[Dict[str, any]]:
        """Process multiple PDF documents and create a combined chunk set."""
        all_chunks = []
        
        for pdf_path in pdf_paths:
            try:
                print(f"Processing {pdf_path}...")
                
                # Extract text
                text = self.extract_text_from_pdf(pdf_path)
                
                if not text.strip():
                    print(f"Warning: No text extracted from {pdf_path}")
                    continue
                
                # Create chunks
                chunks = self.create_smart_chunks(text)
                
                # Add document source to metadata
                for chunk in chunks:
                    chunk['metadata']['source_document'] = pdf_path
                    chunk['metadata']['document_type'] = 'UG_Ordinance' if 'UG' in pdf_path else 'PG_Ordinance'
                
                all_chunks.extend(chunks)
                print(f"Created {len(chunks)} chunks from {pdf_path}")
                
            except Exception as e:
                print(f"Error processing {pdf_path}: {e}")
                continue
        
        return all_chunks
    
    def process_documents(self, pdf_paths: List[str]) -> List[Dict[str, any]]:
        """Main method to process ordinance documents."""
        return self.process_multiple_documents(pdf_paths)
