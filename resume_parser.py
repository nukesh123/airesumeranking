"""
Resume Parser - Extract text from PDF and DOCX files
"""
import pdfplumber
from io import BytesIO
from docx import Document
import re
from typing import Dict, List, Any
import asyncio

class ResumeParser:
    def __init__(self):
        self.section_patterns = {
            "experience": r"(?i)(experience|work history|employment|professional experience)",
            "education": r"(?i)(education|academic|qualifications|degrees)",
            "skills": r"(?i)(skills|technical skills|competencies|technologies)",
            "projects": r"(?i)(projects|portfolio|works)",
            "certifications": r"(?i)(certifications|certificates|credentials)",
            "summary": r"(?i)(summary|objective|profile|about)",
            "achievements": r"(?i)(achievements|accomplishments|awards|honors)"
        }
    
    async def parse_pdf(self, content: bytes) -> str:
        """Extract text from PDF file"""
        def _extract():
            text = ""
            with pdfplumber.open(BytesIO(content)) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            return text.strip()
        
        return await asyncio.get_event_loop().run_in_executor(None, _extract)
    
    async def parse_docx(self, content: bytes) -> str:
        """Extract text from DOCX file"""
        def _extract():
            doc = Document(BytesIO(content))
            return "\n".join([para.text for para in doc.paragraphs if para.text.strip()])
        
        return await asyncio.get_event_loop().run_in_executor(None, _extract)
    
    async def extract_structured_data(self, text: str) -> Dict[str, Any]:
        """Extract structured data from resume text"""
        sections = self._identify_sections(text)
        
        return {
            "sections": sections,
            "contact_info": self._extract_contact_info(text),
            "skills": self._extract_skills(text),
            "experience_years": self._estimate_experience_years(text),
            "education_level": self._detect_education_level(text),
            "word_count": len(text.split()),
            "has_metrics": self._check_for_metrics(text),
            "has_links": self._check_for_links(text)
        }
    
    def _identify_sections(self, text: str) -> Dict[str, bool]:
        """Identify which sections are present in resume"""
        sections = {}
        for section, pattern in self.section_patterns.items():
            sections[section] = bool(re.search(pattern, text))
        return sections
    
    def _extract_contact_info(self, text: str) -> Dict[str, str]:
        """Extract contact information"""
        contact = {}
        
        # Email
        email_pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
        email_match = re.search(email_pattern, text)
        if email_match:
            contact["email"] = email_match.group()
        
        # Phone
        phone_pattern = r"(\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}"
        phone_match = re.search(phone_pattern, text)
        if phone_match:
            contact["phone"] = phone_match.group()
        
        # LinkedIn
        linkedin_pattern = r"linkedin\.com/in/[a-zA-Z0-9-]+"
        linkedin_match = re.search(linkedin_pattern, text, re.IGNORECASE)
        if linkedin_match:
            contact["linkedin"] = linkedin_match.group()
        
        # GitHub
        github_pattern = r"github\.com/[a-zA-Z0-9-]+"
        github_match = re.search(github_pattern, text, re.IGNORECASE)
        if github_match:
            contact["github"] = github_match.group()
        
        return contact
    
    def _extract_skills(self, text: str) -> List[str]:
        """Extract technical skills"""
        common_skills = [
            "python", "javascript", "java", "c++", "react", "angular", "vue", "node.js",
            "sql", "mongodb", "postgresql", "aws", "azure", "docker", "kubernetes",
            "machine learning", "deep learning", "data science", "tensorflow", "pytorch",
            "git", "agile", "scrum", "jira", "figma", "ui/ux", "html", "css",
            "typescript", "golang", "rust", "scala", "spark", "hadoop", "tableau",
            "power bi", "excel", "word", "powerpoint", "photoshop", "illustrator"
        ]
        
        found_skills = []
        text_lower = text.lower()
        
        for skill in common_skills:
            if skill in text_lower:
                found_skills.append(skill.title())
        
        return list(set(found_skills))
    
    def _estimate_experience_years(self, text: str) -> int:
        """Estimate years of experience"""
        year_patterns = [
            r"(\d{4})\s*[-–]\s*(\d{4}|present|current)",
            r"(\d+)\+?\s*years?\s*(?:of\s+)?experience"
        ]
        
        years = []
        for pattern in year_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                if match.group(1) and match.group(2):
                    try:
                        start = int(match.group(1))
                        end_year = match.group(2).lower()
                        if end_year in ["present", "current"]:
                            from datetime import datetime
                            end = datetime.now().year
                        else:
                            end = int(end_year)
                        years.append(end - start)
                    except:
                        pass
        
        return max(years) if years else 0
    
    def _detect_education_level(self, text: str) -> str:
        """Detect highest education level"""
        text_lower = text.lower()
        
        if any(term in text_lower for term in ["phd", "ph.d", "doctorate", "doctoral"]):
            return "PhD"
        elif any(term in text_lower for term in ["master", "ms", "m.s", "mba", "m.b.a"]):
            return "Master's"
        elif any(term in text_lower for term in ["bachelor", "bs", "b.s", "b.tech", "b.e"]):
            return "Bachelor's"
        elif any(term in text_lower for term in ["associate", "diploma"]):
            return "Associate"
        else:
            return "Not specified"
    
    def _check_for_metrics(self, text: str) -> bool:
        """Check if resume has quantifiable metrics"""
        metric_patterns = [
            r"\d+%",  # percentages
            r"\$\d+",  # dollar amounts
            r"\d+\s*(?:million|thousand|k|m)\b",  # large numbers
            r"(?:increased|decreased|improved|reduced|saved|generated)\s+(?:by\s+)?\d+"  # impact statements
        ]
        
        for pattern in metric_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        return False
    
    def _check_for_links(self, text: str) -> bool:
        """Check if resume has professional links"""
        link_patterns = [
            r"https?://",
            r"linkedin\.com",
            r"github\.com",
            r"portfolio",
            r"behance\.net"
        ]
        
        for pattern in link_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        return False