class ResumeScorer:
    def __init__(self):
        self.scoring_criteria = {
            "skills_count": {"weight": 30, "max": 30},
            "education": {"weight": 20, "max": 20},
            "experience": {"weight": 20, "max": 20},
            "contact_info": {"weight": 10, "max": 10},
            "resume_length": {"weight": 10, "max": 10},
            "keywords": {"weight": 10, "max": 10}
        }

    def score_skills(self, skills):
        skill_count = len(skills)
        if skill_count >= 15: return 30
        elif skill_count >= 10: return 25
        elif skill_count >= 7: return 20
        elif skill_count >= 5: return 15
        elif skill_count >= 3: return 10
        else: return 5

    def score_education(self, education):
        education_text = ' '.join(education).lower()
        if any(term in education_text for term in ['phd', 'doctorate']):
            return 20
        elif any(term in education_text for term in ['m.tech', 'mtech', 'master']):
            return 18
        elif any(term in education_text for term in ['b.tech', 'btech', 'bachelor']):
            return 15
        elif any(term in education_text for term in ['diploma']):
            return 10
        else:
            return 5

    def score_experience(self, experience_years):
        if experience_years >= 5: return 20
        elif experience_years >= 3: return 17
        elif experience_years >= 1: return 14
        else: return 10

    def score_contact_info(self, email, phone):
        score = 0
        if email != "Not Found": score += 5
        if phone != "Not Found": score += 5
        return score

    def score_resume_length(self, word_count):
        if 300 <= word_count <= 700: return 10
        elif 200 <= word_count < 300: return 7
        elif 700 < word_count <= 1000: return 7
        else: return 4

    def score_keywords(self, raw_text):
        important_keywords = [
            "project", "developed", "implemented", "built",
            "designed", "achieved", "improved", "managed",
            "led", "created", "analyzed", "optimized"
        ]
        text_lower = raw_text.lower()
        found = sum(1 for kw in important_keywords if kw in text_lower)
        if found >= 8: return 10
        elif found >= 5: return 8
        elif found >= 3: return 6
        else: return 4

    def get_grade(self, total_score):
        if total_score >= 85: return "A+", "Excellent Resume! 🌟"
        elif total_score >= 75: return "A", "Very Good Resume! ✅"
        elif total_score >= 65: return "B+", "Good Resume 👍"
        elif total_score >= 55: return "B", "Average Resume 📝"
        else: return "C", "Needs Improvement 💡"

    def get_suggestions(self, resume_data, score_breakdown):
        suggestions = []
        if score_breakdown["skills_count"] < 20:
            suggestions.append("💡 Add more technical skills")
        if score_breakdown["resume_length"] < 7:
            suggestions.append("📝 Optimize resume length (300-700 words)")
        if resume_data["email"] == "Not Found":
            suggestions.append("📧 Add your email address")
        if resume_data["phone"] == "Not Found":
            suggestions.append("📱 Add your phone number")
        if score_breakdown["keywords"] < 8:
            suggestions.append("🔑 Use action words: Developed, Built, Implemented")
        if not suggestions:
            suggestions.append("✅ Your resume looks great!")
        return suggestions

    def calculate_score(self, resume_data):
        score_breakdown = {
            "skills_count": self.score_skills(resume_data["skills"]),
            "education": self.score_education(resume_data["education"]),
            "experience": self.score_experience(resume_data["experience_years"]),
            "contact_info": self.score_contact_info(
                resume_data["email"], resume_data["phone"]),
            "resume_length": self.score_resume_length(resume_data["word_count"]),
            "keywords": self.score_keywords(resume_data["raw_text"])
        }
        total_score = sum(score_breakdown.values())
        grade, message = self.get_grade(total_score)
        suggestions = self.get_suggestions(resume_data, score_breakdown)
        return {
            "total_score": total_score,
            "max_score": 100,
            "percentage": total_score,
            "grade": grade,
            "message": message,
            "breakdown": score_breakdown,
            "suggestions": suggestions
        }