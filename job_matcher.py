from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class JobMatcher:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            stop_words='english',
            ngram_range=(1, 2),
            max_features=5000
        )
        self.job_database = [
            {
                "id": 1,
                "title": "Python Developer",
                "company": "TechCorp Solutions",
                "location": "Hyderabad, India",
                "experience": "0-2 years",
                "description": """
                    Python Developer with knowledge of Python programming,
                    data structures, algorithms, and OOPs concepts.
                    Flask or Django framework experience is a plus.
                    SQL, Git, and basic web development required.
                    Skills: Python, SQL, Git, Flask, Django, HTML, CSS
                """,
                "skills_required": ["Python", "SQL", "Git", "Flask", "Problem Solving"]
            },
            {
                "id": 2,
                "title": "AI/ML Engineer",
                "company": "AI Innovations Ltd",
                "location": "Bangalore, India",
                "experience": "0-3 years",
                "description": """
                    AI/ML Engineer with strong Python skills.
                    Machine learning, deep learning, NLP required.
                    TensorFlow, PyTorch, scikit-learn, pandas, numpy.
                    Generative AI and prompt engineering is a plus.
                    Skills: Python, Machine Learning, NLP, Pandas, Generative AI
                """,
                "skills_required": ["Python", "Machine Learning", "NLP", "Pandas", "Generative AI"]
            },
            {
                "id": 3,
                "title": "Full Stack Developer",
                "company": "WebTech India",
                "location": "Chennai, India",
                "experience": "0-2 years",
                "description": """
                    Full Stack Developer with JavaScript, HTML, CSS expertise.
                    Backend development with Python or Node.js required.
                    Database knowledge SQL, MongoDB essential.
                    RESTful API development experience needed.
                    Skills: JavaScript, HTML, CSS, Python, SQL, React
                """,
                "skills_required": ["JavaScript", "HTML", "CSS", "Python", "SQL", "React"]
            },
            {
                "id": 4,
                "title": "Data Analyst",
                "company": "DataInsights Corp",
                "location": "Pune, India",
                "experience": "0-2 years",
                "description": """
                    Data Analyst with strong analytical skills.
                    Python and SQL for data processing and analysis.
                    Pandas, NumPy, data visualization tools required.
                    Dashboard creation and reporting skills needed.
                    Skills: Python, SQL, Pandas, NumPy, Data Analysis
                """,
                "skills_required": ["Python", "SQL", "Pandas", "Numpy", "Data Analysis"]
            },
            {
                "id": 5,
                "title": "Cybersecurity Analyst",
                "company": "SecureNet Systems",
                "location": "Hyderabad, India",
                "experience": "0-2 years",
                "description": """
                    Cybersecurity Analyst for network security and threat analysis.
                    Penetration testing, vulnerability assessment required.
                    Wireshark, Nmap, Kali Linux tools essential.
                    Network security and threat identification skills needed.
                    Skills: Cybersecurity, Penetration Testing, Wireshark, Nmap, Linux
                """,
                "skills_required": ["Cybersecurity", "Penetration Testing", "Wireshark", "Nmap", "Linux"]
            },
            {
                "id": 6,
                "title": "Software Development Engineer",
                "company": "Global Tech Solutions",
                "location": "Mumbai, India",
                "experience": "0-2 years",
                "description": """
                    SDE role for fresh graduates with strong coding skills.
                    Data structures and algorithms knowledge essential.
                    OOPs concepts, problem solving, coding skills required.
                    Git, GitHub version control knowledge needed.
                    Skills: Python, DSA, OOPs, Git, Problem Solving, SQL
                """,
                "skills_required": ["Python", "DSA", "OOPs", "Git", "Problem Solving", "SQL"]
            }
        ]

    def calculate_similarity(self, resume_text, job_description):
        try:
            documents = [resume_text, job_description]
            tfidf_matrix = self.vectorizer.fit_transform(documents)
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])
            return float(similarity[0][0])
        except:
            return 0.0

    def calculate_skill_match(self, resume_skills, job_skills):
        if not job_skills:
            return {"percentage": 0, "matched": [], "missing": []}
        resume_skills_lower = [s.lower() for s in resume_skills]
        matched_skills = []
        missing_skills = []
        for skill in job_skills:
            if skill.lower() in resume_skills_lower:
                matched_skills.append(skill)
            else:
                missing_skills.append(skill)
        match_percentage = (len(matched_skills) / len(job_skills)) * 100
        return {
            "percentage": round(match_percentage, 2),
            "matched": matched_skills,
            "missing": missing_skills
        }

    def match_jobs(self, resume_data):
        results = []
        resume_text = resume_data.get("raw_text", "")
        resume_skills = resume_data.get("skills", [])
        for job in self.job_database:
            text_similarity = self.calculate_similarity(
                resume_text, job["description"]) * 100
            skill_match = self.calculate_skill_match(
                resume_skills, job["skills_required"])
            overall_score = (text_similarity * 0.4 + 
                           skill_match["percentage"] * 0.6)
            results.append({
                "job_id": job["id"],
                "title": job["title"],
                "company": job["company"],
                "location": job["location"],
                "experience": job["experience"],
                "text_similarity": round(text_similarity, 2),
                "skill_match_percentage": skill_match["percentage"],
                "matched_skills": skill_match["matched"],
                "missing_skills": skill_match["missing"],
                "overall_score": round(overall_score, 2)
            })
        results.sort(key=lambda x: x["overall_score"], reverse=True)
        return results