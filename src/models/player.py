from dataclasses import dataclass
from typing import Optional
from datetime import datetime

@dataclass
class Player:
    id: int
    game_id: int
    user_id: int
    username: str
    is_eliminated: bool = False
    eliminated_at: Optional[datetime] = None
    current_score: int = 0
    joined_at: Optional[datetime] = None
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Player':
        return cls(
            id=data['id'],
            game_id=data['game_id'],
            user_id=data['user_id'],
            username=data['username'],
            is_eliminated=data.get('is_eliminated', False),
            eliminated_at=data.get('eliminated_at'),
            current_score=data.get('current_score', 0),
            joined_at=data.get('joined_at')
        )
