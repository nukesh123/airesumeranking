"""
ATS Scoring Engine - Strict, Differentiated Resume Analysis
"""
import re
import math
from typing import Dict, List, Any, Tuple
from collections import Counter
import asyncio
import os

class ATSEngine:
    def __init__(self):
        self.openai_api_key = os.getenv("OPENAI_API_KEY", "")
        
        # Industry-standard ATS keywords by category
        self.industry_keywords = {
            "action_verbs": [
                "achieved", "developed", "implemented", "managed", "created", "led",
                "increased", "decreased", "improved", "designed", "built", "launched",
                "optimized", "streamlined", "coordinated", "established", "generated",
                "delivered", "executed", "spearheaded", "orchestrated", "transformed"
            ],
            "technical_indicators": [
                "api", "framework", "architecture", "database", "cloud", "microservices",
                "agile", "scrum", "ci/cd", "testing", "deployment", "security", "scalability"
            ],
            "impact_words": [
                "revenue", "growth", "efficiency", "productivity", "cost", "savings",
                "users", "customers", "conversion", "retention", "performance", "roi"
            ]
        }
        
        # Strict scoring weights
        self.weights = {
            "keyword_match": 0.30,
            "skills_match": 0.20,
            "experience_relevance": 0.15,
            "structure_ats": 0.10,
            "achievements_impact": 0.15,
            "language_quality": 0.10
        }
    
    async def analyze(self, resume_text: str, job_description: str) -> Dict[str, Any]:
        """
        Perform comprehensive ATS analysis with strict, differentiated scoring
        """
        # Extract job keywords
        job_keywords = self._extract_keywords(job_description)
        resume_keywords = self._extract_keywords(resume_text)
        
        # Calculate individual scores
        keyword_score = self._calculate_keyword_score(resume_text, job_keywords)
        skills_score = self._calculate_skills_score(resume_text, job_description)
        experience_score = self._calculate_experience_score(resume_text, job_description)
        structure_score = self._calculate_structure_score(resume_text)
        achievements_score = self._calculate_achievements_score(resume_text)
        language_score = self._calculate_language_score(resume_text)
        
        # Calculate weighted ATS score
        ats_score = (
            keyword_score * self.weights["keyword_match"] +
            skills_score * self.weights["skills_match"] +
            experience_score * self.weights["experience_relevance"] +
            structure_score * self.weights["structure_ats"] +
            achievements_score * self.weights["achievements_impact"] +
            language_score * self.weights["language_quality"]
        )
        
        # Apply strict adjustments for differentiation
        ats_score = self._apply_strict_adjustments(
            ats_score, resume_text, job_description,
            keyword_score, skills_score, achievements_score
        )
        
        # Ensure score is between 0-100
        ats_score = max(0, min(100, round(ats_score)))
        
        # Determine verdict
        verdict = self._determine_verdict(ats_score)
        
        # Generate detailed breakdown
        breakdown = {
            "keyword_match": round(keyword_score),
            "skills_match": round(skills_score),
            "experience_relevance": round(experience_score),
            "structure_ats_compatibility": round(structure_score),
            "achievements_impact": round(achievements_score),
            "language_quality": round(language_score)
        }
        
        # Get missing keywords
        missing_keywords = self._get_missing_keywords(resume_text, job_keywords)
        
        # Generate suggestions
        suggestions = self._generate_suggestions(
            breakdown, missing_keywords, resume_text, job_description
        )
        
        return {
            "ats_score": ats_score,
            "verdict": verdict,
            "breakdown": breakdown,
            "missing_keywords": missing_keywords[:15],
            "weak_areas": self._identify_weak_areas(breakdown),
            "suggestions": suggestions,
            "strengths": self._identify_strengths(breakdown, resume_text),
            "quick_wins": self._get_quick_wins(resume_text, job_keywords)
        }
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Extract important keywords from text"""
        # Remove common words
        stop_words = {
            "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
            "of", "with", "by", "from", "as", "is", "was", "are", "were", "been",
            "be", "have", "has", "had", "do", "does", "did", "will", "would", "could",
            "should", "may", "might", "must", "shall", "can", "need", "dare", "ought",
            "used", "we", "you", "your", "our", "their", "this", "that", "these", "those"
        }
        
        # Extract words
        words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
        
        # Filter and count
        word_freq = Counter(word for word in words if word not in stop_words)
        
        # Return top keywords
        return [word for word, _ in word_freq.most_common(50)]
    
    def _calculate_keyword_score(self, resume_text: str, job_keywords: List[str]) -> float:
        """Calculate keyword matching score with strict logic"""
        resume_lower = resume_text.lower()
        matched = 0
        
        for keyword in job_keywords:
            if keyword in resume_lower:
                matched += 1
        
        if len(job_keywords) == 0:
            return 50  # Neutral score if no keywords to match
        
        raw_score = (matched / len(job_keywords)) * 100
        
        # Apply strict curve - differentiate more
        if raw_score >= 80:
            return raw_score * 1.0
        elif raw_score >= 60:
            return raw_score * 0.9
        elif raw_score >= 40:
            return raw_score * 0.8
        else:
            return raw_score * 0.7
    
    def _calculate_skills_score(self, resume_text: str, job_description: str) -> float:
        """Calculate skills matching score"""
        # Extract skills from job description
        job_skills = self._extract_technical_skills(job_description)
        resume_skills = self._extract_technical_skills(resume_text)
        
        if not job_skills:
            return 60  # Neutral if no specific skills required
        
        matched_skills = [s for s in resume_skills if s in job_skills]
        
        # Calculate base match
        match_ratio = len(matched_skills) / len(job_skills) if job_skills else 0
        
        # Strict scoring
        base_score = match_ratio * 100
        
        # Bonus for having additional relevant skills
        extra_skills_bonus = min(10, (len(resume_skills) - len(matched_skills)) * 2)
        
        return min(100, base_score + extra_skills_bonus)
    
    def _extract_technical_skills(self, text: str) -> List[str]:
        """Extract technical skills from text"""
        tech_skills = [
            "python", "javascript", "java", "c++", "c#", "ruby", "php", "swift",
            "kotlin", "golang", "rust", "scala", "r", "matlab", "sql", "nosql",
            "react", "angular", "vue", "node.js", "django", "flask", "spring",
            "express", "fastapi", "tensorflow", "pytorch", "keras", "scikit-learn",
            "pandas", "numpy", "aws", "azure", "gcp", "docker", "kubernetes",
            "jenkins", "git", "mongodb", "postgresql", "mysql", "redis", "graphql",
            "rest", "html", "css", "sass", "tailwind", "bootstrap", "typescript",
            "redux", "webpack", "jira", "confluence", "figma", "tableau", "power bi",
            "excel", "powerpoint", "photoshop", "illustrator", "linux", "windows",
            "macos", "android", "ios", "react native", "flutter", "machine learning",
            "deep learning", "nlp", "computer vision", "data science", "analytics",
            "devops", "agile", "scrum", "ci/cd", "api", "microservices", "saas",
            "elasticsearch", "kafka", "rabbitmq", "nginx", "apache", "hadoop", "spark"
        ]
        
        text_lower = text.lower()
        found_skills = [skill for skill in tech_skills if skill in text_lower]
        
        return list(set(found_skills))
    
    def _calculate_experience_score(self, resume_text: str, job_description: str) -> float:
        """Calculate experience relevance score"""
        # Extract years from both
        resume_years = self._estimate_experience_years(resume_text)
        required_years = self._extract_required_experience(job_description)
        
        # Base score on experience match
        if required_years == 0:
            # No specific requirement, score based on having experience
            if resume_years >= 3:
                return 85
            elif resume_years >= 1:
                return 70
            else:
                return 50
        else:
            # Compare with required years
            ratio = resume_years / required_years
            
            if ratio >= 1.5:
                return 95  # Overqualified
            elif ratio >= 1.0:
                return 85  # Perfect match
            elif ratio >= 0.7:
                return 70  # Close match
            elif ratio >= 0.5:
                return 55  # Below requirement
            else:
                return 35  # Significantly below
    
    def _estimate_experience_years(self, text: str) -> int:
        """Estimate total years of experience"""
        # Look for explicit year mentions
        year_patterns = [
            r"(\d{4})\s*[-–]\s*(\d{4}|present|current|now)",
            r"(\d+)\+?\s*years?\s*(?:of\s+)?experience"
        ]
        
        total_years = 0
        seen_ranges = []
        
        for pattern in year_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                try:
                    if "year" in match.group(0).lower():
                        years = int(match.group(1))
                        total_years = max(total_years, years)
                    elif match.group(1) and match.group(2):
                        start = int(match.group(1))
                        end_str = match.group(2).lower()
                        
                        if end_str in ["present", "current", "now"]:
                            from datetime import datetime
                            end = datetime.now().year
                        else:
                            end = int(end_str)
                        
                        years = end - start
                        if 0 < years < 30:  # Sanity check
                            seen_ranges.append(years)
                except:
                    pass
        
        return max(total_years, sum(seen_ranges))
    
    def _extract_required_experience(self, job_description: str) -> int:
        """Extract required years of experience from job description"""
        patterns = [
            r"(\d+)\+?\s*years?\s*(?:of\s+)?experience",
            r"minimum\s+(\d+)\s*years?",
            r"at least\s+(\d+)\s*years?"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, job_description, re.IGNORECASE)
            if match:
                return int(match.group(1))
        
        return 0
    
    def _calculate_structure_score(self, resume_text: str) -> float:
        """Calculate ATS compatibility score based on structure"""
        score = 100
        
        # Check for important sections
        required_sections = ["experience", "education", "skills"]
        text_lower = resume_text.lower()
        
        for section in required_sections:
            if section not in text_lower:
                score -= 15
        
        # Check for contact information
        if not re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", resume_text):
            score -= 20
        
        # Check for reasonable length
        word_count = len(resume_text.split())
        if word_count < 200:
            score -= 20  # Too short
        elif word_count > 1000:
            score -= 10  # Potentially too long
        
        # Check for proper formatting indicators
        if not re.search(r"\n", resume_text):
            score -= 15  # No line breaks - formatting issue
        
        return max(0, score)
    
    def _calculate_achievements_score(self, resume_text: str) -> float:
        """Calculate achievements and impact score"""
        score = 0
        
        # Check for quantifiable achievements
        metric_patterns = [
            r"\d+%",  # Percentages
            r"\$\d+",  # Dollar amounts
            r"\d+\s*(?:million|thousand|k|m|b)\b",  # Large numbers
        ]
        
        metrics_found = 0
        for pattern in metric_patterns:
            metrics_found += len(re.findall(pattern, resume_text, re.IGNORECASE))
        
        score += min(40, metrics_found * 8)
        
        # Check for action verbs
        action_verbs = self.industry_keywords["action_verbs"]
        verbs_found = sum(1 for verb in action_verbs if verb in resume_text.lower())
        score += min(30, verbs_found * 5)
        
        # Check for impact words
        impact_words = self.industry_keywords["impact_words"]
        impacts_found = sum(1 for word in impact_words if word in resume_text.lower())
        score += min(30, impacts_found * 5)
        
        return min(100, score)
    
    def _calculate_language_score(self, resume_text: str) -> float:
        """Calculate language quality score"""
        score = 70  # Base score
        
        # Check for first-person pronouns (should be avoided in resumes)
        first_person = re.findall(r"\b(i|me|my)\b", resume_text.lower())
        if first_person:
            score -= min(20, len(first_person) * 5)
        
        # Check for passive voice indicators
        passive_indicators = ["was responsible for", "were involved in", "was tasked with"]
        for indicator in passive_indicators:
            if indicator in resume_text.lower():
                score -= 10
        
        # Check for spelling of common resume terms
        common_misspellings = {
            "acheived": "achieved",
            "managment": "management",
            "developement": "development",
            "sucessful": "successful"
        }
        
        for misspelling in common_misspellings:
            if misspelling in resume_text.lower():
                score -= 5
        
        # Bonus for bullet points
        bullet_count = resume_text.count("•") + resume_text.count("-") + resume_text.count("*")
        if bullet_count > 5:
            score += 10
        
        return max(0, min(100, score))
    
    def _apply_strict_adjustments(self, base_score: float, resume_text: str, 
                                   job_description: str, keyword_score: float,
                                   skills_score: float, achievements_score: float) -> float:
        """Apply strict adjustments to differentiate scores"""
        
        # Major penalty for very low keyword match
        if keyword_score < 30:
            base_score *= 0.7
        
        # Major penalty for missing achievements
        if achievements_score < 20:
            base_score *= 0.8
        
        # Penalty for very short resumes
        if len(resume_text.split()) < 150:
            base_score *= 0.75
        
        # Penalty for missing skills entirely
        if skills_score < 20:
            base_score *= 0.85
        
        # Bonus for strong keyword match
        if keyword_score >= 80:
            base_score *= 1.05
        
        # Bonus for strong achievements
        if achievements_score >= 70:
            base_score *= 1.05
        
        return base_score
    
    def _determine_verdict(self, score: float) -> Dict[str, str]:
        """Determine final verdict based on score"""
        if score >= 80:
            return {
                "level": "High",
                "color": "#10B981",
                "message": "Excellent match! Your resume is well-optimized for this position.",
                "badge": "🏆 Strong Candidate"
            }
        elif score >= 60:
            return {
                "level": "Medium",
                "color": "#F59E0B",
                "message": "Good potential. Some improvements could strengthen your application.",
                "badge": "👍 Potential Match"
            }
        else:
            return {
                "level": "Low",
                "color": "#EF4444",
                "message": "Significant improvements needed to match this position.",
                "badge": "⚠️ Needs Work"
            }
    
    def _get_missing_keywords(self, resume_text: str, job_keywords: List[str]) -> List[Dict]:
        """Get missing important keywords with importance rating"""
        resume_lower = resume_text.lower()
        missing = []
        
        for keyword in job_keywords:
            if keyword not in resume_lower:
                # Determine importance based on position in keyword list
                importance = "high" if job_keywords.index(keyword) < 10 else "medium"
                missing.append({
                    "keyword": keyword,
                    "importance": importance,
                    "suggestion": f"Consider adding '{keyword}' to your resume"
                })
        
        return missing
    
    def _identify_weak_areas(self, breakdown: Dict[str, float]) -> List[Dict]:
        """Identify weak areas from breakdown"""
        weak_areas = []
        
        area_names = {
            "keyword_match": "Keyword Optimization",
            "skills_match": "Skills Alignment",
            "experience_relevance": "Experience Relevance",
            "structure_ats_compatibility": "ATS Structure",
            "achievements_impact": "Achievements & Impact",
            "language_quality": "Language Quality"
        }
        
        for key, score in breakdown.items():
            if score < 60:
                weak_areas.append({
                    "area": area_names.get(key, key),
                    "score": score,
                    "severity": "high" if score < 40 else "medium"
                })
        
        return sorted(weak_areas, key=lambda x: x["score"])
    
    def _identify_strengths(self, breakdown: Dict[str, float], resume_text: str) -> List[str]:
        """Identify resume strengths"""
        strengths = []
        
        for key, score in breakdown.items():
            if score >= 80:
                area_names = {
                    "keyword_match": "Strong keyword optimization",
                    "skills_match": "Excellent skills alignment",
                    "experience_relevance": "Relevant experience",
                    "structure_ats_compatibility": "Well-structured for ATS",
                    "achievements_impact": "Quantifiable achievements",
                    "language_quality": "Professional language"
                }
                strengths.append(area_names.get(key, key))
        
        # Check for additional strengths
        if re.search(r"linkedin\.com", resume_text, re.IGNORECASE):
            strengths.append("LinkedIn profile included")
        
        if re.search(r"github\.com", resume_text, re.IGNORECASE):
            strengths.append("GitHub portfolio linked")
        
        return strengths
    
    def _generate_suggestions(self, breakdown: Dict, missing_keywords: List,
                              resume_text: str, job_description: str) -> List[Dict]:
        """Generate actionable improvement suggestions"""
        suggestions = []
        
        # Keyword suggestions
        if breakdown.get("keyword_match", 0) < 70:
            important_missing = [k for k in missing_keywords[:5]]
            if important_missing:
                suggestions.append({
                    "category": "Keywords",
                    "priority": "high",
                    "title": "Add Missing Keywords",
                    "description": f"Include these keywords: {', '.join([k['keyword'] for k in important_missing])}",
                    "impact": "+10-15 points potential"
                })
        
        # Achievements suggestions
        if breakdown.get("achievements_impact", 0) < 60:
            suggestions.append({
                "category": "Impact",
                "priority": "high",
                "title": "Add Quantifiable Metrics",
                "description": "Include specific numbers, percentages, and outcomes in your achievements",
                "impact": "+15-20 points potential"
            })
        
        # Skills suggestions
        if breakdown.get("skills_match", 0) < 60:
            suggestions.append({
                "category": "Skills",
                "priority": "high",
                "title": "Highlight Relevant Skills",
                "description": "Create a dedicated skills section with technologies from the job description",
                "impact": "+10-15 points potential"
            })
        
        # Structure suggestions
        if breakdown.get("structure_ats_compatibility", 0) < 70:
            suggestions.append({
                "category": "Structure",
                "priority": "medium",
                "title": "Improve Resume Structure",
                "description": "Ensure clear sections: Summary, Experience, Skills, Education",
                "impact": "+5-10 points potential"
            })
        
        # Language suggestions
        if breakdown.get("language_quality", 0) < 70:
            suggestions.append({
                "category": "Language",
                "priority": "medium",
                "title": "Strengthen Action Verbs",
                "description": "Replace passive language with strong action verbs: 'achieved', 'developed', 'led'",
                "impact": "+5-10 points potential"
            })
        
        return suggestions
    
    def _get_quick_wins(self, resume_text: str, job_keywords: List[str]) -> List[str]:
        """Get quick win suggestions"""
        quick_wins = []
        resume_lower = resume_text.lower()
        
        # Check for email
        if not re.search(r"[a-zA-Z0-9._%+-]+@", resume_text):
            quick_wins.append("Add your email address")
        
        # Check for LinkedIn
        if "linkedin" not in resume_lower:
            quick_wins.append("Add your LinkedIn profile URL")
        
        # Check for phone
        if not re.search(r"\d{3}[-.\s]?\d{3}[-.\s]?\d{4}", resume_text):
            quick_wins.append("Add your phone number")
        
        # Check for summary
        if not any(word in resume_lower for word in ["summary", "objective", "profile"]):
            quick_wins.append("Add a professional summary")
        
        return quick_wins
    
    # ============== ADDITIONAL FEATURES ==============
    
    async def recruiter_simulation(self, resume_text: str, job_description: str) -> Dict:
        """Simulate recruiter's first 6-second scan"""
        # What recruiters look for in 6 seconds
        attention_items = {
            "current_title": self._extract_current_title(resume_text),
            "years_experience": self._estimate_experience_years(resume_text),
            "current_company": self._extract_current_company(resume_text),
            "education": self._extract_education(resume_text),
            "key_skills": self._extract_technical_skills(resume_text)[:5],
            "has_metrics": bool(re.search(r"\d+%|\$\d+", resume_text)),
            "contact_info": bool(re.search(r"[a-zA-Z0-9._%+-]+@", resume_text))
        }
        
        # What gets ignored
        ignored_sections = self._identify_ignored_sections(resume_text)
        
        # First impression score
        first_impression = self._calculate_first_impression(attention_items, job_description)
        
        return {
            "attention_items": attention_items,
            "ignored_sections": ignored_sections,
            "first_impression": first_impression,
            "recruiter_notes": self._generate_recruiter_notes(attention_items, job_description)
        }
    
    def _extract_current_title(self, text: str) -> str:
        """Extract most recent job title"""
        lines = text.split('\n')
        for i, line in enumerate(lines):
            if re.search(r'\d{4}', line):  # Line with year (likely job entry)
                if i + 1 < len(lines):
                    return lines[i + 1].strip()[:50]
        return "Not found"
    
    def _extract_current_company(self, text: str) -> str:
        """Extract most recent company"""
        lines = text.split('\n')
        for line in lines:
            if re.search(r'(inc|llc|corp|ltd|technologies|solutions|systems)', line, re.I):
                return line.strip()[:50]
        return "Not found"
    
    def _extract_education(self, text: str) -> str:
        """Extract education info"""
        text_lower = text.lower()
        if "phd" in text_lower or "doctor" in text_lower:
            return "PhD"
        elif "master" in text_lower or "mba" in text_lower:
            return "Master's"
        elif "bachelor" in text_lower:
            return "Bachelor's"
        return "Not specified"
    
    def _identify_ignored_sections(self, text: str) -> List[str]:
        """Identify sections recruiters typically skip"""
        ignored = []
        text_lower = text.lower()
        
        skip_keywords = ["references", "hobbies", "personal details", "marital status", "age"]
        for keyword in skip_keywords:
            if keyword in text_lower:
                ignored.append(keyword.title())
        
        return ignored
    
    def _calculate_first_impression(self, attention_items: Dict, job_description: str) -> Dict:
        """Calculate first impression score"""
        score = 50
        
        if attention_items["has_metrics"]:
            score += 20
        
        if len(attention_items["key_skills"]) >= 3:
            score += 15
        
        if attention_items["contact_info"]:
            score += 10
        
        if attention_items["years_experience"] >= 2:
            score += 10
        
        return {
            "score": min(100, score),
            "rating": "Positive" if score >= 70 else "Neutral" if score >= 50 else "Needs Work"
        }
    
    def _generate_recruiter_notes(self, attention_items: Dict, job_description: str) -> List[str]:
        """Generate simulated recruiter notes"""
        notes = []
        
        if attention_items["has_metrics"]:
            notes.append("✓ Quantifiable achievements visible")
        else:
            notes.append("✗ No clear metrics or impact shown")
        
        if len(attention_items["key_skills"]) >= 3:
            notes.append("✓ Relevant technical skills highlighted")
        else:
            notes.append("✗ Skills section needs work")
        
        if attention_items["contact_info"]:
            notes.append("✓ Contact info available")
        
        return notes
    
    async def calculate_job_match_probability(self, resume_text: str, job_description: str) -> Dict:
        """Calculate probability of getting shortlisted"""
        analysis = await self.analyze(resume_text, job_description)
        score = analysis["ats_score"]
        
        # Calculate probability based on score with realistic curve
        if score >= 85:
            probability = min(95, 70 + (score - 85) * 1.5)
        elif score >= 70:
            probability = 40 + (score - 70) * 2
        elif score >= 50:
            probability = 15 + (score - 50) * 1.25
        else:
            probability = max(5, score * 0.3)
        
        return {
            "probability": round(probability, 1),
            "confidence": "High" if score >= 75 else "Medium" if score >= 50 else "Low",
            "factors": {
                "positive": analysis["strengths"][:3],
                "negative": [w["area"] for w in analysis["weak_areas"][:3]]
            },
            "recommendation": self._get_probability_recommendation(probability)
        }
    
    def _get_probability_recommendation(self, probability: float) -> str:
        """Get recommendation based on probability"""
        if probability >= 70:
            return "Strong candidate. Focus on highlighting key achievements in your application."
        elif probability >= 50:
            return "Competitive candidate. Tailor your resume further for better odds."
        else:
            return "Application may struggle. Consider significant resume improvements or targeting roles that better match your profile."
    
    async def generate_interview_questions(self, resume_text: str, job_description: str,
                                            interview_type: str = "technical") -> Dict:
        """Generate interview questions based on resume and job"""
        # Extract skills from resume
        skills = self._extract_technical_skills(resume_text)
        
        questions = {
            "technical": self._generate_technical_questions(skills, job_description),
            "hr": self._generate_hr_questions(resume_text, job_description),
            "behavioral": self._generate_behavioral_questions(resume_text)
        }
        
        return {
            "interview_type": interview_type,
            "questions": questions.get(interview_type, questions["technical"]),
            "tips": self._get_interview_tips(interview_type)
        }
    
    def _generate_technical_questions(self, skills: List[str], job_description: str) -> List[Dict]:
        """Generate technical interview questions"""
        questions = []
        
        # Skill-based questions
        for skill in skills[:5]:
            questions.append({
                "question": f"Can you explain your experience with {skill}?",
                "category": "Skill-Based",
                "difficulty": "Medium",
                "follow_up": f"What challenges have you faced while working with {skill}?"
            })
        
        # General technical questions
        general_questions = [
            {
                "question": "Describe a complex technical problem you solved recently.",
                "category": "Problem Solving",
                "difficulty": "Hard",
                "follow_up": "What was your approach and what did you learn?"
            },
            {
                "question": "How do you stay updated with the latest technologies?",
                "category": "Learning",
                "difficulty": "Easy",
                "follow_up": "Can you give a recent example of something new you learned?"
            },
            {
                "question": "Explain your approach to debugging a complex issue.",
                "category": "Technical",
                "difficulty": "Medium",
                "follow_up": "What tools do you typically use?"
            }
        ]
        
        questions.extend(general_questions)
        return questions[:8]
    
    def _generate_hr_questions(self, resume_text: str, job_description: str) -> List[Dict]:
        """Generate HR interview questions"""
        years = self._estimate_experience_years(resume_text)
        
        questions = [
            {
                "question": "Tell me about yourself and your professional background.",
                "category": "Introduction",
                "difficulty": "Easy",
                "follow_up": "What motivated you to pursue this career path?"
            },
            {
                "question": f"You have approximately {years} years of experience. How has this prepared you for this role?",
                "category": "Experience",
                "difficulty": "Medium",
                "follow_up": "Can you elaborate on your most significant achievement?"
            },
            {
                "question": "Why are you interested in this position?",
                "category": "Motivation",
                "difficulty": "Easy",
                "follow_up": "Where do you see yourself in 5 years?"
            },
            {
                "question": "What are your salary expectations?",
                "category": "Compensation",
                "difficulty": "Hard",
                "follow_up": "Are you open to negotiation?"
            },
            {
                "question": "Describe a time when you had to work with a difficult team member.",
                "category": "Teamwork",
                "difficulty": "Medium",
                "follow_up": "How did you resolve the situation?"
            }
        ]
        
        return questions
    
    def _generate_behavioral_questions(self, resume_text: str) -> List[Dict]:
        """Generate behavioral interview questions using STAR method"""
        questions = [
            {
                "question": "Tell me about a time you led a project from start to finish.",
                "category": "Leadership",
                "difficulty": "Medium",
                "star_prompt": "Situation: What was the project? Task: What was your role? Action: What steps did you take? Result: What was the outcome?"
            },
            {
                "question": "Describe a situation where you had to meet a tight deadline.",
                "category": "Time Management",
                "difficulty": "Medium",
                "star_prompt": "How did you prioritize? What trade-offs did you make?"
            },
            {
                "question": "Give an example of a time you failed. How did you handle it?",
                "category": "Resilience",
                "difficulty": "Hard",
                "star_prompt": "What did you learn? How did you grow from the experience?"
            },
            {
                "question": "Tell me about a time you had to learn something new quickly.",
                "category": "Adaptability",
                "difficulty": "Medium",
                "star_prompt": "What resources did you use? How quickly did you become proficient?"
            },
            {
                "question": "Describe a situation where you went above and beyond.",
                "category": "Initiative",
                "difficulty": "Medium",
                "star_prompt": "What motivated you? What was the impact?"
            }
        ]
        
        return questions
    
    def _get_interview_tips(self, interview_type: str) -> List[str]:
        """Get interview tips"""
        tips = {
            "technical": [
                "Review core concepts and fundamentals",
                "Practice coding problems if applicable",
                "Prepare to explain your projects in detail",
                "Be ready to write code or explain architectures on a whiteboard"
            ],
            "hr": [
                "Research the company culture and values",
                "Prepare thoughtful questions about the role and company",
                "Practice your elevator pitch",
                "Be prepared to discuss salary expectations"
            ],
            "behavioral": [
                "Use the STAR method (Situation, Task, Action, Result)",
                "Prepare specific examples from your experience",
                "Focus on outcomes and measurable results",
                "Be honest about challenges and how you grew from them"
            ]
        }
        
        return tips.get(interview_type, tips["technical"])
    
    async def analyze_resume_dna(self, resume_text: str, job_description: str) -> Dict:
        """Perform Resume DNA analysis"""
        skills = self._extract_technical_skills(resume_text)
        years = self._estimate_experience_years(resume_text)
        achievements = self._extract_achievements(resume_text)
        
        # Skills DNA
        skills_dna = {
            "technical": [s for s in skills if s.lower() in [
                "python", "javascript", "java", "sql", "aws", "docker", "kubernetes",
                "react", "node.js", "typescript", "golang", "rust"
            ]],
            "frameworks": [s for s in skills if s.lower() in [
                "django", "flask", "react", "angular", "vue", "spring", "express"
            ]],
            "tools": [s for s in skills if s.lower() in [
                "git", "docker", "kubernetes", "jenkins", "jira", "figma", "tableau"
            ]],
            "methodologies": [s for s in skills if s.lower() in [
                "agile", "scrum", "ci/cd", "devops", "machine learning", "deep learning"
            ]]
        }
        
        # Experience DNA
        experience_dna = {
            "total_years": years,
            "level": "Senior" if years >= 5 else "Mid" if years >= 2 else "Junior",
            "domains": self._extract_domains(resume_text),
            "leadership": self._detect_leadership(resume_text)
        }
        
        # Impact DNA
        impact_dna = {
            "metrics_count": len(re.findall(r"\d+%|\$\d+|\d+\s*(?:million|thousand)", resume_text, re.I)),
            "action_verbs_count": sum(1 for v in self.industry_keywords["action_verbs"] if v in resume_text.lower()),
            "quantified_achievements": achievements,
            "impact_score": self._calculate_impact_score(resume_text)
        }
        
        return {
            "skills_dna": skills_dna,
            "experience_dna": experience_dna,
            "impact_dna": impact_dna,
            "overall_strength": self._calculate_dna_strength(skills_dna, experience_dna, impact_dna),
            "recommendations": self._get_dna_recommendations(skills_dna, experience_dna, impact_dna)
        }
    
    def _extract_achievements(self, text: str) -> List[str]:
        """Extract achievement statements"""
        achievements = []
        
        # Look for lines with metrics
        lines = text.split('\n')
        for line in lines:
            if re.search(r"\d+%|\$\d+|increased|decreased|improved|reduced|saved|generated", line, re.I):
                achievements.append(line.strip()[:100])
        
        return achievements[:5]
    
    def _extract_domains(self, text: str) -> List[str]:
        """Extract industry domains"""
        domains = []
        text_lower = text.lower()
        
        domain_keywords = {
            "FinTech": ["fintech", "financial", "banking", "payment", "trading"],
            "E-commerce": ["e-commerce", "ecommerce", "retail", "marketplace"],
            "Healthcare": ["healthcare", "medical", "health", "pharma"],
            "SaaS": ["saas", "software", "platform", "cloud"],
            "AI/ML": ["machine learning", "artificial intelligence", "ai", "ml", "deep learning"],
            "Data": ["data", "analytics", "big data", "business intelligence"]
        }
        
        for domain, keywords in domain_keywords.items():
            if any(kw in text_lower for kw in keywords):
                domains.append(domain)
        
        return domains if domains else ["General"]
    
    def _detect_leadership(self, text: str) -> Dict:
        """Detect leadership indicators"""
        text_lower = text.lower()
        
        leadership_keywords = ["led", "managed", "supervised", "directed", "headed", "mentor", "team lead", "manager"]
        has_leadership = any(kw in text_lower for kw in leadership_keywords)
        
        team_size = 0
        size_match = re.search(r"team of (\d+)", text_lower)
        if size_match:
            team_size = int(size_match.group(1))
        
        return {
            "has_leadership": has_leadership,
            "team_size": team_size,
            "level": "Team Lead+" if team_size >= 3 or has_leadership else "Individual Contributor"
        }
    
    def _calculate_impact_score(self, text: str) -> int:
        """Calculate impact score"""
        score = 0
        
        # Metrics
        metrics = len(re.findall(r"\d+%|\$\d+", text))
        score += min(40, metrics * 8)
        
        # Action verbs
        verbs = sum(1 for v in self.industry_keywords["action_verbs"] if v in text.lower())
        score += min(30, verbs * 5)
        
        # Impact words
        impacts = sum(1 for w in self.industry_keywords["impact_words"] if w in text.lower())
        score += min(30, impacts * 5)
        
        return min(100, score)
    
    def _calculate_dna_strength(self, skills_dna: Dict, experience_dna: Dict, impact_dna: Dict) -> Dict:
        """Calculate overall DNA strength"""
        skills_strength = len(skills_dna.get("technical", [])) * 5 + len(skills_dna.get("frameworks", [])) * 3
        experience_strength = min(50, experience_dna.get("total_years", 0) * 10)
        impact_strength = impact_dna.get("impact_score", 0)
        
        return {
            "skills": min(100, skills_strength),
            "experience": experience_strength,
            "impact": impact_strength,
            "overall": (skills_strength + experience_strength + impact_strength) // 3
        }
    
    def _get_dna_recommendations(self, skills_dna: Dict, experience_dna: Dict, impact_dna: Dict) -> List[str]:
        """Get recommendations based on DNA analysis"""
        recommendations = []
        
        if len(skills_dna.get("technical", [])) < 3:
            recommendations.append("Add more technical skills relevant to your target roles")
        
        if experience_dna.get("total_years", 0) < 2:
            recommendations.append("Highlight relevant projects or internships to demonstrate experience")
        
        if impact_dna.get("metrics_count", 0) < 3:
            recommendations.append("Add quantifiable metrics to your achievements (%, $, time saved)")
        
        if not experience_dna.get("leadership", {}).get("has_leadership", False):
            recommendations.append("Consider highlighting any leadership or mentorship experience")
        
        return recommendations
    
    async def generate_heatmap(self, resume_text: str, job_description: str) -> Dict:
        """Generate section-by-section heatmap"""
        sections = self._split_into_sections(resume_text)
        job_keywords = self._extract_keywords(job_description)
        
        heatmap = []
        
        for section_name, section_text in sections.items():
            score = self._score_section(section_text, job_keywords)
            
            if score >= 70:
                color = "#10B981"  # Green
                status = "Strong"
            elif score >= 50:
                color = "#F59E0B"  # Yellow
                status = "Moderate"
            else:
                color = "#EF4444"  # Red
                status = "Weak"
            
            heatmap.append({
                "section": section_name,
                "score": score,
                "color": color,
                "status": status,
                "word_count": len(section_text.split()),
                "highlights": self._get_section_highlights(section_text, job_keywords),
                "improvements": self._get_section_improvements(section_name, section_text, score)
            })
        
        return {
            "heatmap": heatmap,
            "overall_score": sum(s["score"] for s in heatmap) // len(heatmap) if heatmap else 0
        }
    
    def _split_into_sections(self, text: str) -> Dict[str, str]:
        """Split resume into sections"""
        sections = {}
        
        # Define section headers
        section_patterns = [
            (r"(?i)(summary|objective|profile|about).*?\n(.*?)(?=\n\s*(?:experience|education|skills|projects|$))", "Summary"),
            (r"(?i)(experience|work history|employment).*?\n(.*?)(?=\n\s*(?:education|skills|projects|certifications|$))", "Experience"),
            (r"(?i)(education|academic).*?\n(.*?)(?=\n\s*(?:skills|projects|certifications|experience|$))", "Education"),
            (r"(?i)(skills|technical skills|competencies).*?\n(.*?)(?=\n\s*(?:projects|certifications|experience|education|$))", "Skills"),
            (r"(?i)(projects|portfolio).*?\n(.*?)(?=\n\s*(?:certifications|education|skills|experience|$))", "Projects"),
            (r"(?i)(certifications|certificates).*?\n(.*?)(?=\n\s*(?:education|skills|projects|experience|$))", "Certifications")
        ]
        
        for pattern, section_name in section_patterns:
            match = re.search(pattern, text, re.DOTALL)
            if match:
                sections[section_name] = match.group(2).strip()
        
        # If no sections found, use the whole text
        if not sections:
            sections["Full Resume"] = text
        
        return sections
    
    def _score_section(self, section_text: str, job_keywords: List[str]) -> int:
        """Score a section based on relevance"""
        if not section_text:
            return 0
        
        text_lower = section_text.lower()
        matched_keywords = sum(1 for kw in job_keywords if kw in text_lower)
        keyword_score = min(50, matched_keywords * 5)
        
        # Check for action verbs
        verbs = sum(1 for v in self.industry_keywords["action_verbs"] if v in text_lower)
        verb_score = min(30, verbs * 5)
        
        # Check for metrics
        metrics = len(re.findall(r"\d+%|\$\d+", section_text))
        metric_score = min(20, metrics * 5)
        
        return keyword_score + verb_score + metric_score
    
    def _get_section_highlights(self, section_text: str, job_keywords: List[str]) -> List[str]:
        """Get highlights from section"""
        highlights = []
        text_lower = section_text.lower()
        
        for keyword in job_keywords[:5]:
            if keyword in text_lower:
                highlights.append(f"Contains '{keyword}'")
        
        if re.search(r"\d+%", section_text):
            highlights.append("Has quantifiable metrics")
        
        for verb in self.industry_keywords["action_verbs"][:3]:
            if verb in text_lower:
                highlights.append(f"Uses strong action verb: '{verb}'")
                break
        
        return highlights[:3]
    
    def _get_section_improvements(self, section_name: str, section_text: str, score: int) -> List[str]:
        """Get improvement suggestions for section"""
        improvements = []
        
        if score < 50:
            improvements.append(f"Consider expanding the {section_name} section")
        
        if not re.search(r"\d+%|\$\d+", section_text) and section_name in ["Experience", "Projects"]:
            improvements.append("Add quantifiable metrics to show impact")
        
        if section_name == "Skills" and len(section_text.split()) < 20:
            improvements.append("Add more relevant technical skills")
        
        return improvements
    
    async def suggest_keywords(self, resume_text: str, job_description: str) -> Dict:
        """Suggest ATS-friendly keywords"""
        job_keywords = self._extract_keywords(job_description)
        resume_lower = resume_text.lower()
        
        # Missing keywords
        missing = [kw for kw in job_keywords if kw not in resume_lower]
        
        # Categorize keywords
        categorized = {
            "technical": [],
            "soft_skills": [],
            "tools": [],
            "industry": []
        }
        
        tech_keywords = ["python", "javascript", "java", "sql", "aws", "docker", "kubernetes", 
                        "react", "node.js", "typescript", "git", "api", "database", "cloud"]
        soft_keywords = ["leadership", "communication", "teamwork", "problem-solving", "analytical"]
        tool_keywords = ["jira", "figma", "tableau", "power bi", "excel", "salesforce"]
        
        for kw in missing:
            if kw in tech_keywords:
                categorized["technical"].append(kw)
            elif kw in soft_keywords:
                categorized["soft_skills"].append(kw)
            elif kw in tool_keywords:
                categorized["tools"].append(kw)
            else:
                categorized["industry"].append(kw)
        
        # Generate suggested additions
        suggestions = []
        for category, keywords in categorized.items():
            if keywords:
                suggestions.append({
                    "category": category.replace("_", " ").title(),
                    "keywords": keywords[:5],
                    "priority": "High" if category == "technical" else "Medium",
                    "where_to_add": self._get_keyword_placement_advice(category)
                })
        
        return {
            "missing_keywords": missing[:20],
            "categorized": categorized,
            "suggestions": suggestions,
            "priority_keywords": missing[:5]
        }
    
    def _get_keyword_placement_advice(self, category: str) -> str:
        """Get advice on where to add keywords"""
        advice = {
            "technical": "Add to Skills section and mention in Experience bullet points",
            "soft_skills": "Include in Summary and demonstrate through Experience examples",
            "tools": "Add to Skills section and mention specific projects where used",
            "industry": "Incorporate into Summary and Experience descriptions"
        }
        return advice.get(category, "Add where relevant throughout resume")
    
    async def personalize_resume(self, resume_text: str, job_description: str, target: str = "mnc") -> Dict:
        """Generate personalized resume version"""
        # Analyze current resume
        analysis = await self.analyze(resume_text, job_description)
        dna = await self.analyze_resume_dna(resume_text, job_description)
        
        # Get suggestions based on target
        if target.lower() == "mnc":
            suggestions = self._get_mnc_suggestions(analysis, dna, resume_text)
        else:
            suggestions = self._get_startup_suggestions(analysis, dna, resume_text)
        
        return {
            "target": target.upper(),
            "current_score": analysis["ats_score"],
            "optimization_suggestions": suggestions,
            "key_changes": self._get_key_changes(target),
            "expected_improvement": "+10-20 points"
        }
    
    def _get_mnc_suggestions(self, analysis: Dict, dna: Dict, resume_text: str) -> List[Dict]:
        """Get suggestions for MNC applications"""
        suggestions = [
            {
                "area": "Summary",
                "suggestion": "Add a formal professional summary (3-4 lines) highlighting your expertise",
                "example": "Results-driven professional with X years of experience in [field], specializing in [skills]. Proven track record of [achievements]."
            },
            {
                "area": "Format",
                "suggestion": "Use a clean, professional format with clear section headers",
                "example": "Standard sections: Summary, Experience, Skills, Education"
            },
            {
                "area": "Achievements",
                "suggestion": "Quantify achievements with specific metrics",
                "example": "Increased revenue by 25%, Managed team of 10, Reduced costs by $50K"
            },
            {
                "area": "Skills",
                "suggestion": "Create a dedicated technical skills section",
                "example": "Technical Skills: Python, AWS, Docker, SQL, Machine Learning"
            }
        ]
        
        return suggestions
    
    def _get_startup_suggestions(self, analysis: Dict, dna: Dict, resume_text: str) -> List[Dict]:
        """Get suggestions for startup applications"""
        suggestions = [
            {
                "area": "Impact",
                "suggestion": "Highlight direct impact and ownership",
                "example": "Built feature that increased user engagement by 40%"
            },
            {
                "area": "Versatility",
                "suggestion": "Emphasize cross-functional experience",
                "example": "Full-stack development, product thinking, and team leadership"
            },
            {
                "area": "Projects",
                "suggestion": "Showcase personal/side projects and entrepreneurial initiatives",
                "example": "Built and launched [product] with [X] users"
            },
            {
                "area": "Culture Fit",
                "suggestion": "Demonstrate adaptability and fast-paced work experience",
                "example": "Shipped [feature] in 2 weeks, 0 to 1 product experience"
            }
        ]
        
        return suggestions
    
    def _get_key_changes(self, target: str) -> List[str]:
        """Get key changes to make"""
        if target.lower() == "mnc":
            return [
                "Add formal professional summary",
                "Include quantified achievements",
                "Use standard section headings",
                "Add relevant certifications",
                "Include LinkedIn profile URL"
            ]
        else:
            return [
                "Highlight ownership and impact",
                "Show versatility across roles",
                "Include side projects",
                "Demonstrate fast execution",
                "Show cultural fit indicators"
            ]