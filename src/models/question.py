from dataclasses import dataclass
from typing import Dict

@dataclass
class Question:
    question: str
    options: Dict[str, str]  # {'A': '...', 'B': '...', 'C': '...', 'D': '...'}
    correct: str  # 'A', 'B', 'C' ou 'D'
    difficulty: str = 'medium'
    
    def to_dict(self) -> dict:
        return {
            'question': self.question,
            'options': self.options,
            'correct': self.correct,
            'difficulty': self.difficulty
        }
