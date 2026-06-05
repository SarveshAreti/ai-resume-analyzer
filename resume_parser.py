import re
import nltk
import PyPDF2
import docx
import streamlit as st

# Download required NLTK data
try:
    nltk.download('stopwords', quiet=True)
    nltk.download('punkt', quiet=True)
    nltk.download('averaged_perceptron_tagger', quiet=True)
except:
    pass

from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize

class ResumeParser:
    def __init__(self):
        self.stop_words = set(stopwords.words('english'))
        
        # Common skills database
        self.skills_database = [
            # Programming Languages
            "python", "java", "javascript", "c++", "c#", "sql",
            "html", "css", "typescript", "php", "ruby", "swift",
            "kotlin", "r", "matlab", "scala", "go", "rust",
            
            # AI & Data
            "machine learning", "deep learning", "nlp",
            "natural language processing", "tensorflow", "pytorch",
            "keras", "scikit-learn", "pandas", "numpy", "matplotlib",
            "data analysis", "data science", "computer vision",
            "generative ai", "prompt engineering", "langchain",
            
            # Web & Frameworks
            "react", "angular", "vue", "node.js", "flask",
            "django", "fastapi", "spring", "express",
            
            # Databases
            "mysql", "postgresql", "mongodb", "sqlite",
            "redis", "firebase", "oracle",
            
            # Tools & Platforms
            "git", "github", "docker", "kubernetes", "aws",
            "azure", "gcp", "linux", "jenkins", "ci/cd",
            
            # Cybersecurity
            "penetration testing", "vulnerability assessment",
            "network security", "wireshark", "nmap",
            "threat analysis", "cybersecurity",
            
            # Other
            "restful api", "api", "agile", "scrum",
            "problem solving", "communication", "teamwork"
        ]

    def extract_text_from_pdf(self, pdf_file):
        try:
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return text
        except Exception as e:
            st.error(f"Error reading PDF: {e}")
            return ""

    def extract_text_from_docx(self, docx_file):
        try:
            doc = docx.Document(docx_file)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        except Exception as e:
            st.error(f"Error reading DOCX: {e}")
            return ""

    def extract_email(self, text):
        pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(pattern, text)
        return emails[0] if emails else "Not Found"

    def extract_phone(self, text):
        pattern = r'[\+\(]?[1-9][0-9 .\-\(\)]{8,}[0-9]'
        phones = re.findall(pattern, text)
        return phones[0] if phones else "Not Found"

    def extract_skills(self, text):
        text_lower = text.lower()
        found_skills = []
        for skill in self.skills_database:
            if skill.lower() in text_lower:
                found_skills.append(skill.title())
        return list(set(found_skills))

    def extract_education(self, text):
        education_keywords = [
            "b.tech", "btech", "b.e", "be", "m.tech", "mtech",
            "mba", "bca", "mca", "b.sc", "m.sc", "phd",
            "bachelor", "master", "doctorate", "degree",
            "university", "college", "institute", "school"
        ]
        lines = text.split('\n')
        education_lines = []
        for line in lines:
            line_lower = line.lower()
            if any(keyword in line_lower for keyword in education_keywords):
                if line.strip():
                    education_lines.append(line.strip())
        return education_lines[:5]

    def extract_experience(self, text):
        patterns = [
            r'(\d+)\+?\s*years?\s*of\s*experience',
            r'experience\s*of\s*(\d+)\+?\s*years?',
            r'(\d+)\+?\s*years?\s*experience'
        ]
        for pattern in patterns:
            match = re.search(pattern, text.lower())
            if match:
                return int(match.group(1))
        return 0

    def parse_resume(self, uploaded_file):
        result = {
            "raw_text": "",
            "email": "",
            "phone": "",
            "skills": [],
            "education": [],
            "experience_years": 0,
            "word_count": 0
        }
        if uploaded_file.name.endswith('.pdf'):
            result["raw_text"] = self.extract_text_from_pdf(uploaded_file)
        elif uploaded_file.name.endswith('.docx'):
            result["raw_text"] = self.extract_text_from_docx(uploaded_file)
        else:
            result["raw_text"] = str(uploaded_file.read(), 'utf-8')
        
        text = result["raw_text"]
        result["email"] = self.extract_email(text)
        result["phone"] = self.extract_phone(text)
        result["skills"] = self.extract_skills(text)
        result["education"] = self.extract_education(text)
        result["experience_years"] = self.extract_experience(text)
        result["word_count"] = len(text.split())
        return result