from typing import Optional

def validate_answer(answer: str) -> bool:
    """Valide qu'une réponse est A, B, C ou D"""
    return answer.upper() in ['A', 'B', 'C', 'D']

def validate_difficulty(difficulty: str) -> bool:
    """Valide le niveau de difficulté"""
    return difficulty.lower() in ['easy', 'medium', 'hard']

def sanitize_username(username: str, max_length: int = 32) -> str:
    """Nettoie un nom d'utilisateur"""
    return username[:max_length].strip()
