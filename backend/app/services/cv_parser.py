# CV parsing logic
import os
from pathlib import Path
from typing import Dict, Any, Optional, List
import spacy
from pdfminer.high_level import extract_text as extract_pdf_text
try:
    import docx2txt
except ImportError:
    docx2txt = None

class CVParser:
    """
    Parse CV/resume files and extract structured information.
    Uses spaCy for NER and text processing.
    """
    
    def __init__(self, model: str = "en_core_web_lg"):
        """
        Initialize the CV parser with a spaCy model.
        
        Args:
            model: The spaCy model to use for NER and text processing
        """
        try:
            self.nlp = spacy.load(model)
        except OSError:
            # If model isn't available, download a smaller one
            print(f"Model {model} not found. Using en_core_web_sm instead.")
            try:
                self.nlp = spacy.load("en_core_web_sm")
            except OSError:
                print("Please install spaCy models: python -m spacy download en_core_web_sm")
                self.nlp = None
        
        self.upload_dir = Path("data/raw/cv_uploads")
    
    def extract_text(self, file_id: str) -> Optional[str]:
        """
        Extract text from a CV file (PDF or DOCX).
        
        Args:
            file_id: ID of the uploaded file
        
        Returns:
            str: Extracted text content
        """
        # Find the file in the uploads directory
        for file_path in self.upload_dir.glob(f"{file_id}.*"):
            extension = file_path.suffix.lower()
            
            if extension == ".pdf":
                return extract_pdf_text(file_path)
            elif extension == ".docx":
                if docx2txt is None:
                    raise ImportError("docx2txt is required for parsing DOCX files. Install with: pip install docx2txt")
                return docx2txt.process(file_path)
        
        return None
    
    def extract_skills(self, text: str) -> List[str]:
        """
        Extract skills from CV text.
        
        Args:
            text: CV text content
        
        Returns:
            list: Extracted skills
        """
        # TODO: Implement more sophisticated skill extraction
        # This is a simple example that could be enhanced with custom NER models
        skills = []
        skill_keywords = [
            "python", "javascript", "typescript", "react", "node.js",
            "mongodb", "sql", "nosql", "java", "c++", "c#", "ruby",
            "aws", "azure", "gcp", "docker", "kubernetes", "machine learning",
            "data science", "artificial intelligence", "ai", "nlp"
        ]
        
        doc = self.nlp(text.lower())
        for keyword in skill_keywords:
            if keyword in text.lower():
                skills.append(keyword)
        
        return skills
    
    def extract_education(self, text: str) -> List[Dict[str, Any]]:
        """
        Extract education information.
        
        Args:
            text: CV text content
        
        Returns:
            list: Education entries
        """
        # TODO: Implement education extraction
        # This would typically use NER and pattern matching
        return []
    
    def extract_experience(self, text: str) -> List[Dict[str, Any]]:
        """
        Extract work experience information.
        
        Args:
            text: CV text content
        
        Returns:
            list: Experience entries
        """
        # TODO: Implement work experience extraction
        # This would typically use NER and pattern matching
        return []
    
    def parse_cv(self, file_id: str) -> Dict[str, Any]:
        """
        Parse a CV file and extract structured information.
        
        Args:
            file_id: ID of the uploaded file
        
        Returns:
            dict: Structured CV information
        """
        text = self.extract_text(file_id)
        if not text:
            return {"error": "Failed to extract text from CV"}
        
        # Extract information
        skills = self.extract_skills(text)
        education = self.extract_education(text)
        experience = self.extract_experience(text)
        
        # Return structured data
        return {
            "file_id": file_id,
            "skills": skills,
            "education": education,
            "experience": experience,
            "raw_text": text[:1000] + ("..." if len(text) > 1000 else "")  # Truncated raw text
        }
