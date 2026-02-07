import asyncio
from typing import Optional, List
from models.game import Game
from models.question import Question
from core.database import Database
from services.llama_service import LlamaService
from services.player_manager import PlayerManager
from config.constants import GameState
from config.settings import settings
from utils.logger import setup_logger

logger = setup_logger("game_manager")

class GameManager:
    def __init__(self, db: Database):
        self.db = db
        self.llama = LlamaService()
        self.player_manager = PlayerManager(db)
        self.active_games = {}  # game_id -> asyncio.Task
    
    async def create_game(self, guild_id: int, channel_id: int, 
                         game_master_id: int) -> Optional[Game]:
        """Crée une nouvelle partie"""
        # Vérifier qu'il n'y a pas déjà une partie active
        existing = await self.db.get_active_game(guild_id)
        if existing:
            logger.warning(f"Partie déjà active sur le serveur {guild_id}")
            return None
        
        game_id = await self.db.create_game(guild_id, channel_id, game_master_id)
        game_data = await self.db.get_active_game(guild_id)
        
        return Game.from_dict(game_data)
    
    async def start_game(self, game_id: int) -> bool:
        """Démarre une partie"""
        players = await self.player_manager.get_active_players(game_id)
        
        if len(players) < settings.MIN_PLAYERS:
            logger.warning(f"Pas assez de joueurs : {len(players)}/{settings.MIN_PLAYERS}")
            return False
        
        await self.db.update_game_state(game_id, GameState.IN_PROGRESS.value)
        logger.info(f"🎮 Partie {game_id} démarrée avec {len(players)} joueurs")
        
        return True
    
    async def play_round(self, game_id: int) -> dict:
        """Joue un round complet"""
        # Générer la question
        question = await self.llama.generate_question()
        if not question:
            logger.warning("Échec génération question, utilisation fallback")
            question = await self.llama.generate_fallback_question()
        
        # Incrémenter le round
        round_num = await self.db.increment_round(game_id)
        
        # Sauvegarder la question
        question_id = await self.db.save_question(
            game_id, round_num, question.to_dict()
        )
        
        logger.info(f"❓ Round {round_num} - Question générée (ID={question_id})")
        
        return {
            'round_number': round_num,
            'question': question,
            'question_id': question_id
        }
    
    async def process_answers(self, game_id: int, question_id: int, 
                             question: Question, answers: dict) -> dict:
        """
        Traite les réponses des joueurs
        answers = {player_id: 'A'/'B'/'C'/'D'}
        """
        eliminated = []
        survived = []
        
        for player_id, answer in answers.items():
            is_correct = (answer == question.correct)
            
            # Sauvegarder la réponse
            await self.db.save_answer(
                game_id, player_id, question_id, answer, is_correct
            )
            
            if not is_correct:
                await self.db.eliminate_player(player_id)
                eliminated.append(player_id)
            else:
                survived.append(player_id)
        
        # Joueurs qui n'ont pas répondu = éliminés
        all_players = await self.player_manager.get_active_players(game_id)
        for player in all_players:
            if player.id not in answers:
                await self.db.eliminate_player(player.id)
                eliminated.append(player.id)
        
        logger.info(f"✅ {len(survived)} survivants | ❌ {len(eliminated)} éliminés")
        
        return {
            'eliminated': eliminated,
            'survived': survived,
            'correct_answer': question.correct
        }
    
    async def check_winner(self, game_id: int) -> Optional[int]:
        """Vérifie s'il y a un vainqueur"""
        active_count = await self.db.get_active_players_count(game_id)
        
        if active_count == 1:
            winner = await self.player_manager.get_winner(game_id)
            await self.db.update_game_state(game_id, GameState.FINISHED.value)
            logger.info(f"🏆 Vainqueur : {winner.username}")
            return winner.user_id
        elif active_count == 0:
            await self.db.update_game_state(game_id, GameState.FINISHED.value)
            logger.info("💀 Tous les joueurs éliminés")
            return None
        
        return None
    
    async def cancel_game(self, game_id: int):
        """Annule une partie"""
        await self.db.update_game_state(game_id, GameState.CANCELLED.value)
        await self.db.delete_game_cache(game_id)
        logger.info(f"🛑 Partie {game_id} annulée")
