from typing import List, Optional
from models.player import Player
from core.database import Database
from utils.logger import setup_logger

logger = setup_logger("player_manager")

class PlayerManager:
    def __init__(self, db: Database):
        self.db = db
    
    async def add_player(self, game_id: int, user_id: int, username: str) -> Optional[int]:
        """Ajoute un joueur à la partie"""
        try:
            player_id = await self.db.add_player(game_id, user_id, username)
            if player_id:
                logger.info(f"➕ Joueur ajouté : {username} (ID={player_id})")
            return player_id
        except Exception as e:
            logger.error(f"Erreur ajout joueur : {e}")
            return None
    
    async def get_active_players(self, game_id: int) -> List[Player]:
        """Récupère les joueurs actifs"""
        players_data = await self.db.get_players(game_id, active_only=True)
        return [Player.from_dict(p) for p in players_data]
    
    async def get_all_players(self, game_id: int) -> List[Player]:
        """Récupère tous les joueurs"""
        players_data = await self.db.get_players(game_id, active_only=False)
        return [Player.from_dict(p) for p in players_data]
    
    async def eliminate_players(self, player_ids: List[int]):
        """Élimine plusieurs joueurs"""
        for player_id in player_ids:
            await self.db.eliminate_player(player_id)
        logger.info(f"❌ {len(player_ids)} joueur(s) éliminé(s)")
    
    async def get_winner(self, game_id: int) -> Optional[Player]:
        """Récupère le vainqueur (dernier joueur actif)"""
        active = await self.get_active_players(game_id)
        return active[0] if len(active) == 1 else None
