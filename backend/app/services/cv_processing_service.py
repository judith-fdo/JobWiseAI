# CV processing service with in-memory handling and FAISS integration
import os
import io
import uuid
import tempfile
from pathlib import Path
from typing import Dict, Any, Optional, List, Tuple

import spacy
from pdfminer.high_level import extract_text as extract_pdf_text
try:
    import docx2txt
except ImportError:
    docx2txt = None

# For embeddings and FAISS
from sentence_transformers import SentenceTransformer
import numpy as np

class CVProcessingService:
    """
    Service for processing CV files in-memory and generating embeddings.
    No permanent file storage - processes and discards files.
    """
    
    def __init__(self, model_name: str = "en_core_web_lg", embedding_model: str = "all-MiniLM-L6-v2"):
        """
        Initialize the CV processing service.
        
        Args:
            model_name: The spaCy model to use for NER and text processing
            embedding_model: The sentence transformer model for embeddings
        """
        # Store model names for lazy loading
        self.model_name = model_name
        self.embedding_model_name = embedding_model
        self.nlp = None
        self.embedding_model = None
        self._initialized = False
    
    def _ensure_initialized(self):
        """Lazy initialization - only load models when first needed"""
        if not self._initialized:
            # Initialize spaCy
            try:
                self.nlp = spacy.load(self.model_name)
            except OSError:
                print(f"Model {self.model_name} not found. Using en_core_web_sm instead.")
                try:
                    self.nlp = spacy.load("en_core_web_sm")
                except OSError:
                    print("Please install spaCy models: python -m spacy download en_core_web_sm")
                    self.nlp = None
            
            # Initialize sentence transformer for embeddings
            try:
                self.embedding_model = SentenceTransformer(self.embedding_model_name)
            except Exception as e:
                print(f"Failed to load embedding model {self.embedding_model_name}: {e}")
                self.embedding_model = None
            
            self._initialized = True
    
    def extract_text_from_bytes(self, file_content: bytes, filename: str) -> Optional[str]:
        """
        Extract text from CV file bytes (PDF or DOCX).
        
        Args:
            file_content: Binary content of the file
            filename: Name of the file (used to determine file type)
        
        Returns:
            str: Extracted text content or None if extraction failed
        """
        file_extension = Path(filename).suffix.lower()
        
        try:
            if file_extension == ".pdf":
                # Extract text from PDF
                with io.BytesIO(file_content) as pdf_stream:
                    text = extract_pdf_text(pdf_stream)
                    return text
                    
            elif file_extension == ".docx":
                if docx2txt is None:
                    raise ImportError("docx2txt is required for parsing DOCX files")
                
                # Create a temporary file for docx2txt (it requires a file path)
                with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as tmp_file:
                    tmp_file.write(file_content)
                    tmp_file.flush()
                    
                    # Extract text
                    text = docx2txt.process(tmp_file.name)
                    
                    # Clean up temporary file
                    os.unlink(tmp_file.name)
                    
                    return text
            else:
                return None
                
        except Exception as e:
            print(f"Error extracting text from {filename}: {e}")
            return None
    
    def extract_skills(self, text: str) -> Dict[str, List[str]]:
        """
        Extract comprehensive skills from CV text including technical and soft skills.
        
        Args:
            text: CV text content
        
        Returns:
            dict: Categorized skills (technical, soft, languages, etc.)
        """
        if not self.nlp:
            return {"technical": [], "soft": [], "languages": [], "certifications": []}
            
        # Technical skills keywords
        technical_skills = [
            "python", "javascript", "typescript", "react", "node.js", "vue.js", "angular",
            "mongodb", "sql", "postgresql", "mysql", "nosql", "redis", "sqlite",
            "java", "c++", "c#", "ruby", "php", "go", "rust", "kotlin", "swift",
            "aws", "azure", "gcp", "google cloud", "docker", "kubernetes", "jenkins",
            "machine learning", "data science", "artificial intelligence", "ai", "nlp",
            "tensorflow", "pytorch", "scikit-learn", "pandas", "numpy", "matplotlib",
            "git", "github", "gitlab", "agile", "scrum", "devops", "ci/cd",
            "html", "css", "sass", "bootstrap", "tailwind", "webpack", "vite",
            "express.js", "django", "flask", "spring boot", "laravel", "rails",
            "linux", "windows", "macos", "bash", "powershell", "api", "rest", "graphql",
            "microservices", "cloud computing", "serverless", "lambda", "firebase"
        ]
        
        # Soft skills keywords
        soft_skills = [
            "communication", "leadership", "teamwork", "collaboration", "problem solving",
            "critical thinking", "analytical", "creative", "innovation", "adaptability",
            "time management", "project management", "presentation", "public speaking",
            "negotiation", "conflict resolution", "mentoring", "coaching", "training",
            "customer service", "client relations", "stakeholder management", "organization",
            "attention to detail", "multitasking", "decision making", "strategic thinking",
            "emotional intelligence", "empathy", "interpersonal skills", "cross-functional",
            "self-motivated", "proactive", "initiative", "reliability", "accountability",
            "flexibility", "stress management", "cultural awareness", "diversity inclusion"
        ]
        
        # Languages (common ones)
        languages = [
            "english", "spanish", "french", "german", "italian", "portuguese", "russian",
            "chinese", "mandarin", "cantonese", "japanese", "korean", "arabic", "hindi",
            "dutch", "swedish", "norwegian", "danish", "finnish", "polish", "czech",
            "turkish", "greek", "hebrew", "thai", "vietnamese", "indonesian", "malay"
        ]
        
        # Certification keywords
        certifications = [
            "aws certified", "azure certified", "google cloud certified", "pmp", "scrum master",
            "cissp", "comptia", "cisco certified", "microsoft certified", "oracle certified",
            "salesforce certified", "kubernetes certified", "docker certified", "itil",
            "prince2", "six sigma", "lean", "ceh", "oscp", "cisa", "cism", "crisc"
        ]
        
        # Process text with spaCy
        doc = self.nlp(text.lower())
        text_lower = text.lower()
        
        # Extract skills by category
        found_technical = []
        found_soft = []
        found_languages = []
        found_certifications = []
        
        # Find technical skills
        for skill in technical_skills:
            if skill in text_lower:
                found_technical.append(skill.title())
        
        # Find soft skills
        for skill in soft_skills:
            if skill in text_lower:
                found_soft.append(skill.title())
        
        # Find languages
        for lang in languages:
            if lang in text_lower:
                found_languages.append(lang.title())
        
        # Find certifications
        for cert in certifications:
            if cert in text_lower:
                found_certifications.append(cert.title())
        
        return {
            "technical": list(set(found_technical)),
            "soft": list(set(found_soft)),
            "languages": list(set(found_languages)),
            "certifications": list(set(found_certifications))
        }
        # Remove duplicates and sort
        skills = sorted(list(set(skills)))
        
        return skills
    
    def extract_experience_summary(self, text: str) -> Dict[str, Any]:
        """
        Extract a summary of work experience from CV text.
        
        Args:
            text: CV text content
        
        Returns:
            dict: Experience summary
        """
        # Simple experience extraction (can be enhanced with more sophisticated NLP)
        experience_keywords = ["experience", "work", "employment", "position", "role", "job"]
        education_keywords = ["education", "degree", "university", "college", "bachelor", "master", "phd"]
        
        lines = text.split('\n')
        experience_lines = []
        education_lines = []
        
        for line in lines:
            line_lower = line.lower()
            if any(keyword in line_lower for keyword in experience_keywords):
                experience_lines.append(line.strip())
            elif any(keyword in line_lower for keyword in education_keywords):
                education_lines.append(line.strip())
        
        return {
            "experience_mentions": len(experience_lines),
            "education_mentions": len(education_lines),
            "total_lines": len(lines)
        }
    
    def generate_embeddings(self, text: str, skills: Dict[str, List[str]]) -> Optional[np.ndarray]:
        """
        Generate embeddings for the CV text and skills.
        
        Args:
            text: Full CV text
            skills: Extracted skills dictionary with categories
        
        Returns:
            numpy.ndarray: Embeddings vector or None if generation failed
        """
        if not self.embedding_model:
            return None
        
        try:
            # Combine all skills into text
            all_skills = []
            for category, skill_list in skills.items():
                all_skills.extend(skill_list)
            
            skills_text = " ".join(all_skills)
            combined_text = f"{text[:1000]} Skills: {skills_text}"  # Limit text length
            
            # Generate embeddings
            embeddings = self.embedding_model.encode(combined_text)
            return embeddings
            
        except Exception as e:
            print(f"Error generating embeddings: {e}")
            return None
    
    def process_cv(self, file_content: bytes, filename: str, user_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Process a CV file completely in-memory.
        
        Args:
            file_content: Binary content of the CV file
            filename: Name of the CV file
            user_id: Optional user ID
        
        Returns:
            dict: Complete CV analysis including embeddings
        """
        self._ensure_initialized()
        # Generate unique ID for this CV processing session
        cv_id = str(uuid.uuid4())
        
        # Extract text
        text = self.extract_text_from_bytes(file_content, filename)
        if not text:
            return {"error": "Failed to extract text from CV", "cv_id": cv_id}
        
        # Extract skills and experience
        skills = self.extract_skills(text)
        experience_summary = self.extract_experience_summary(text)
        
        # Generate embeddings
        embeddings = self.generate_embeddings(text, skills)
        
        # Return structured data
        result = {
            "cv_id": cv_id,
            "user_id": user_id,
            "filename": filename,
            "text_length": len(text),
            "skills": skills,
            "experience_summary": experience_summary,
            "raw_text_preview": text[:500] + "..." if len(text) > 500 else text,
            "has_embeddings": embeddings is not None,
            "embeddings_shape": embeddings.shape if embeddings is not None else None,
            "processing_status": "success"
        }
        
        # Add embeddings to result (for FAISS storage)
        if embeddings is not None:
            result["embeddings"] = embeddings
        
        return result