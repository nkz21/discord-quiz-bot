import json
import aiohttp
from typing import Optional
from config.settings import settings
from models.question import Question
from utils.logger import setup_logger

logger = setup_logger("llama")

class LlamaService:
    def __init__(self):
        self.host = settings.OLLAMA_HOST
        self.model = settings.LLAMA_MODEL
    
    async def generate_question(self, difficulty: str = "medium", 
                               category: str = "general") -> Optional[Question]:
        """Génère une question via Llama"""
        
        prompt = f"""Génère une question de culture générale en français.
Difficulté : {difficulty}
Catégorie : {category}

Réponds UNIQUEMENT avec un JSON valide dans ce format exact :
{{
    "question": "Texte de la question ?",
    "options": {{
        "A": "Première réponse",
        "B": "Deuxième réponse",
        "C": "Troisième réponse",
        "D": "Quatrième réponse"
    }},
    "correct": "A",
    "difficulty": "{difficulty}"
}}

La bonne réponse doit être indiquée dans "correct" (A, B, C ou D).
Ne génère QUE le JSON, sans texte avant ou après."""

        try:
            async with aiohttp.ClientSession() as session:
                payload = {
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "format": "json",
                    "options": {
                        "temperature": 0.7,
                        "top_p": 0.9
                    }
                }
                
                async with session.post(
                    f"{self.host}/api/generate",
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        question_json = json.loads(data['response'])
                        
                        # Validation
                        if self._validate_question(question_json):
                            return Question(**question_json)
                        else:
                            logger.error("Question invalide générée par Llama")
                            return None
                    else:
                        logger.error(f"Erreur Ollama : {response.status}")
                        return None
                        
        except Exception as e:
            logger.error(f"Erreur génération question : {e}")
            return None
    
    def _validate_question(self, data: dict) -> bool:
        """Valide le format de la question"""
        required_keys = ['question', 'options', 'correct']
        if not all(key in data for key in required_keys):
            return False
        
        options = data['options']
        if not all(key in options for key in ['A', 'B', 'C', 'D']):
            return False
        
        if data['correct'] not in ['A', 'B', 'C', 'D']:
            return False
        
        return True
    
    async def generate_fallback_question(self) -> Question:
        """Question de secours si Llama échoue"""
        return Question(
            question="Quelle est la capitale de la France ?",
            options={
                'A': 'Londres',
                'B': 'Paris',
                'C': 'Berlin',
                'D': 'Madrid'
            },
            correct='B',
            difficulty='easy'
        )
