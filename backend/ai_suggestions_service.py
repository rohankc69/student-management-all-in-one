"""
AI SUGGESTIONS SERVICE
======================
Generate personalized improvement suggestions using GPT or Claude
"""

import openai
import anthropic
from automation_config import config
from typing import Dict, Any, List

class AISuggestionsService:
    """Generate AI-powered improvement suggestions for students"""
    
    def __init__(self):
        self.provider = config.LLM_PROVIDER
        self.model = config.LLM_MODEL
        
        # Initialize appropriate client
        if self.provider == 'openai' and config.OPENAI_API_KEY:
            openai.api_key = config.OPENAI_API_KEY
            self.client = openai
        elif self.provider == 'anthropic' and config.ANTHROPIC_API_KEY:
            self.client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
        else:
            self.client = None
            print("⚠ No LLM API key configured")
    
    def generate_suggestions(
        self,
        student_name: str,
        predicted_grade: float,
        confidence: float,
        feature_impact: List[Dict],
        previous_grade: float = None,
        class_name: str = None
    ) -> str:
        """
        Generate personalized improvement suggestions using LLM.
        
        Args:
            student_name: Student's name
            predicted_grade: Predicted grade (0-100)
            confidence: Prediction confidence (0-100)
            feature_impact: List of feature impacts from XGBoost
            previous_grade: Previous grade for comparison
            class_name: Name of the class
        
        Returns:
            str: Personalized suggestions text
        """
        if not self.client or not config.AI_SUGGESTIONS_ENABLED:
            return self._generate_fallback_suggestions(predicted_grade, feature_impact)
        
        try:
            # Build context for LLM
            prompt = self._build_prompt(
                student_name, predicted_grade, confidence, 
                feature_impact, previous_grade, class_name
            )
            
            # Generate suggestions based on provider
            if self.provider == 'openai':
                return self._generate_openai_suggestions(prompt)
            elif self.provider == 'anthropic':
                return self._generate_anthropic_suggestions(prompt)
            else:
                return self._generate_fallback_suggestions(predicted_grade, feature_impact)
        
        except Exception as e:
            print(f"⚠ Error generating AI suggestions: {e}")
            return self._generate_fallback_suggestions(predicted_grade, feature_impact)
    
    def _build_prompt(
        self, 
        student_name: str,
        predicted_grade: float,
        confidence: float,
        feature_impact: List[Dict],
        previous_grade: float,
        class_name: str
    ) -> str:
        """Build prompt for LLM"""
        
        # Determine grade status
        if predicted_grade >= 90:
            status = "excellent"
        elif predicted_grade >= 80:
            status = "good"
        elif predicted_grade >= 70:
            status = "satisfactory"
        else:
            status = "needs improvement"
        
        # Build feature analysis
        features_text = ""
        for item in feature_impact[:5]:  # Top 5 factors
            feature = item['feature'].replace('_', ' ').title()
            impact = item['impact']
            value = item.get('value', 'N/A')
            features_text += f"- {feature}: Current value = {value}, Impact = {impact:.1f} points\n"
        
        # Comparison with previous grade
        comparison = ""
        if previous_grade:
            diff = predicted_grade - previous_grade
            if diff > 0:
                comparison = f"{student_name} has improved by {diff:.1f} points from their previous grade of {previous_grade:.1f}."
            elif diff < 0:
                comparison = f"{student_name}'s grade has declined by {abs(diff):.1f} points from their previous grade of {previous_grade:.1f}."
            else:
                comparison = f"{student_name}'s performance has remained stable at {previous_grade:.1f}."
        
        prompt = f"""You are an educational AI assistant helping parents understand their child's academic performance.

Student: {student_name}
Class: {class_name or 'General'}
Predicted Grade: {predicted_grade:.1f}/100 ({self._get_letter_grade(predicted_grade)})
Confidence: {confidence:.1f}%
Status: {status}
{comparison}

Key Performance Factors:
{features_text}

Please generate a concise, supportive, and actionable message for the parent that includes:
1. A brief assessment of the student's performance (2-3 sentences)
2. 3-4 specific, actionable suggestions for improvement based on the key factors above
3. Positive encouragement and next steps

Keep the tone professional, supportive, and parent-friendly. Focus on practical advice they can implement at home.
Limit response to 200 words maximum."""

        return prompt
    
    def _generate_openai_suggestions(self, prompt: str) -> str:
        """Generate suggestions using OpenAI API"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful educational AI assistant."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
                temperature=0.7
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"OpenAI API error: {e}")
            raise
    
    def _generate_anthropic_suggestions(self, prompt: str) -> str:
        """Generate suggestions using Anthropic Claude API"""
        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=300,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            return message.content[0].text.strip()
        except Exception as e:
            print(f"Anthropic API error: {e}")
            raise
    
    def _generate_fallback_suggestions(self, predicted_grade: float, feature_impact: List[Dict]) -> str:
        """Generate simple rule-based suggestions if LLM unavailable"""
        
        suggestions = []
        
        # Analyze top factors
        for item in feature_impact[:3]:
            feature = item['feature']
            value = item.get('value', 0)
            
            if 'attendance' in feature.lower() and value < 90:
                suggestions.append("- Improve attendance: Regular class attendance is crucial for success.")
            elif 'study' in feature.lower() and value < 10:
                suggestions.append("- Increase study time: Aim for at least 10-15 hours per week.")
            elif 'assignment' in feature.lower() and value < 85:
                suggestions.append("- Complete all assignments: Ensure homework is submitted on time.")
            elif 'participation' in feature.lower() and value < 75:
                suggestions.append("- Participate more in class: Active engagement improves learning.")
            elif 'quiz' in feature.lower() and value < 75:
                suggestions.append("- Review quiz topics: Focus on areas where quiz scores are low.")
        
        if not suggestions:
            suggestions.append("- Maintain consistent study habits")
            suggestions.append("- Seek help when needed")
            suggestions.append("- Stay organized and manage time effectively")
        
        # Build message
        if predicted_grade >= 80:
            intro = f"Your student is performing well with a predicted grade of {predicted_grade:.1f}. To maintain this performance:"
        else:
            intro = f"Your student's predicted grade is {predicted_grade:.1f}. Here are ways to improve:"
        
        return intro + "\n\n" + "\n".join(suggestions[:4])
    
    def _get_letter_grade(self, grade: float) -> str:
        """Convert numeric grade to letter grade"""
        if grade >= 93: return "A"
        elif grade >= 90: return "A-"
        elif grade >= 87: return "B+"
        elif grade >= 83: return "B"
        elif grade >= 80: return "B-"
        elif grade >= 77: return "C+"
        elif grade >= 73: return "C"
        elif grade >= 70: return "C-"
        elif grade >= 67: return "D+"
        elif grade >= 63: return "D"
        elif grade >= 60: return "D-"
        else: return "F"
