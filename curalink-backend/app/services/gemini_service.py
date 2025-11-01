import google.generativeai as genai
from typing import List, Dict, Optional
import os
import json
from app.core.config import settings

# Configure Gemini API
if settings.GEMINI_API_KEY:
    genai.configure(api_key=settings.GEMINI_API_KEY)
    model = genai.GenerativeModel('gemini-pro')
else:
    model = None

class GeminiService:
    def __init__(self):
        self.model = model
    
    async def summarize_publication(self, title: str, abstract: str) -> str:
        """Summarize medical publication for patients using Gemini"""
        if not self.model:
            return "AI service temporarily unavailable. Please check the full publication."
        
        prompt = f"""
        Summarize this medical research in simple, clear terms for patients:
        
        Title: {title}
        Abstract: {abstract}
        
        Guidelines:
        - Use simple language (8th grade reading level)
        - Focus on practical implications for patients
        - Highlight key findings in 2-3 sentences
        - Avoid medical jargon
        - Keep it under 150 words
        """
        
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            print(f"Gemini API error: {e}")
            return "Summary temporarily unavailable. Please check the full publication."
    
    async def extract_medical_conditions(self, user_input: str) -> List[str]:
        """Extract medical conditions from natural language input"""
        if not self.model:
            return []
        
        prompt = f"""
        Extract medical conditions, symptoms, or diseases from this text:
        
        User input: "{user_input}"
        
        Return only the medical terms as a comma-separated list.
        If no medical conditions are found, return "None".
        """
        
        try:
            response = self.model.generate_content(prompt)
            conditions = response.text.strip().split(', ')
            return [c.strip() for c in conditions if c.strip().lower() != 'none' and c.strip()]
        except Exception as e:
            print(f"Gemini API error: {e}")
            return []
    
    async def generate_trial_recommendations(
        self, 
        patient_conditions: List[str], 
        available_trials: List[Dict]
    ) -> List[Dict]:
        """Generate personalized trial recommendations"""
        if not self.model or not available_trials:
            return available_trials[:5] if available_trials else []
        
        conditions_str = ', '.join(patient_conditions)
        trials_text = json.dumps(available_trials[:10], indent=2)  # Limit to first 10 trials
        
        prompt = f"""
        Patient conditions: {conditions_str}
        
        Review these clinical trials and rank them by relevance:
        {trials_text}
        
        Return a JSON array with the top 5 most relevant trials.
        Format: [{{"nct_id": "id", "relevance_score": 0.9, "reason": "brief explanation"}}]
        """
        
        try:
            response = self.model.generate_content(prompt)
            # Parse JSON response (simplified parsing)
            return self._parse_recommendations(response.text, available_trials)
        except Exception as e:
            print(f"Gemini API error: {e}")
            return available_trials[:5]
    
    async def generate_researcher_collaboration_suggestions(
        self,
        researcher_profile: Dict,
        potential_collaborators: List[Dict]
    ) -> List[Dict]:
        """Suggest research collaborators based on compatibility"""
        if not self.model or not potential_collaborators:
            return potential_collaborators[:5] if potential_collaborators else []
        
        profile_text = json.dumps(researcher_profile, indent=2)
        collaborators_text = json.dumps(potential_collaborators[:10], indent=2)
        
        prompt = f"""
        Researcher profile: {profile_text}
        
        Analyze these potential collaborators and suggest the best matches:
        {collaborators_text}
        
        Consider: research interests, specialties, publication history
        Return top 5 matches as JSON with compatibility scores.
        Format: [{{"user_id": "id", "compatibility_score": 0.9, "reason": "explanation"}}]
        """
        
        try:
            response = self.model.generate_content(prompt)
            return self._parse_collaboration_suggestions(response.text, potential_collaborators)
        except Exception as e:
            print(f"Gemini API error: {e}")
            return potential_collaborators[:5]
    
    async def generate_forum_response_suggestion(self, question_title: str, question_content: str) -> str:
        """Generate AI-powered response suggestions for medical questions"""
        try:
            prompt = f"""
            As a medical research expert, provide a helpful and informative response to this patient question.
            Be empathetic, clear, and provide evidence-based information. Always include a disclaimer about consulting healthcare professionals.

            Question Title: {question_title}
            Question: {question_content}

            Provide a response that:
            1. Acknowledges the patient's concern
            2. Provides accurate medical information
            3. Suggests relevant resources or next steps
            4. Includes appropriate medical disclaimers
            5. Is written in clear, patient-friendly language

            Response:
            """

            response = await self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            print(f"Error generating forum response suggestion: {e}")
            return "I apologize, but I'm unable to generate a response at this time. Please consult with a healthcare professional for medical advice."
    
    def _parse_recommendations(self, response_text: str, original_trials: List[Dict]) -> List[Dict]:
        """Simple parser for Gemini recommendations"""
        try:
            # Try to extract JSON from response
            import re
            json_match = re.search(r'\[.*\]', response_text, re.DOTALL)
            if json_match:
                recommendations = json.loads(json_match.group())
                # Merge with original trial data
                result = []
                for rec in recommendations:
                    trial = next((t for t in original_trials if t.get('nct_id') == rec.get('nct_id')), None)
                    if trial:
                        trial.update(rec)
                        result.append(trial)
                return result
        except:
            pass
        return original_trials[:5]
    
    def _parse_collaboration_suggestions(self, response_text: str, original_collaborators: List[Dict]) -> List[Dict]:
        """Simple parser for collaboration suggestions"""
        try:
            import re
            json_match = re.search(r'\[.*\]', response_text, re.DOTALL)
            if json_match:
                suggestions = json.loads(json_match.group())
                result = []
                for sug in suggestions:
                    collaborator = next((c for c in original_collaborators if str(c.get('id')) == sug.get('user_id')), None)
                    if collaborator:
                        collaborator.update(sug)
                        result.append(collaborator)
                return result
        except:
            pass
        return original_collaborators[:5]

# Global instance
gemini_service = GeminiService()
