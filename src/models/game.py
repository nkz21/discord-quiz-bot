from dataclasses import dataclass
from typing import List, Optional
from datetime import datetime
from config.constants import GameState

@dataclass
class Game:
    id: int
    guild_id: int
    channel_id: int
    game_master_id: int
    state: GameState
    current_round: int = 0
    created_at: Optional[datetime] = None
    started_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Game':
        return cls(
            id=data['id'],
            guild_id=data['guild_id'],
            channel_id=data['channel_id'],
            game_master_id=data['game_master_id'],
            state=GameState(data['state']),
            current_round=data.get('current_round', 0),
            created_at=data.get('created_at'),
            started_at=data.get('started_at'),
            ended_at=data.get('ended_at')
        )
    
    def is_active(self) -> bool:
        return self.state in [GameState.LOBBY, GameState.IN_PROGRESS]
