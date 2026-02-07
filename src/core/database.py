import asyncpg
import redis.asyncio as redis
from typing import Optional, List, Dict, Any
from config.settings import settings
from utils.logger import setup_logger

logger = setup_logger("database")

class Database:
    def __init__(self):
        self.pool: Optional[asyncpg.Pool] = None
        self.redis: Optional[redis.Redis] = None
    
    async def connect(self):
        """Initialise les connexions PostgreSQL et Redis"""
        try:
            # PostgreSQL
            self.pool = await asyncpg.create_pool(
                settings.DATABASE_URL,
                min_size=5,
                max_size=20,
                command_timeout=60
            )
            logger.info("✅ Connexion PostgreSQL établie")
            
            # Redis
            self.redis = await redis.from_url(
                settings.REDIS_URL,
                encoding="utf-8",
                decode_responses=True
            )
            await self.redis.ping()
            logger.info("✅ Connexion Redis établie")
            
        except Exception as e:
            logger.error(f"❌ Erreur de connexion DB : {e}")
            raise
    
    async def close(self):
        """Ferme les connexions"""
        if self.pool:
            await self.pool.close()
            logger.info("PostgreSQL déconnecté")
        if self.redis:
            await self.redis.close()
            logger.info("Redis déconnecté")
    
    # --- GAMES ---
    async def create_game(self, guild_id: int, channel_id: int, game_master_id: int) -> int:
        """Crée une nouvelle partie"""
        async with self.pool.acquire() as conn:
            game_id = await conn.fetchval(
                """
                INSERT INTO games (guild_id, channel_id, game_master_id, state)
                VALUES ($1, $2, $3, 'lobby')
                RETURNING id
                """,
                guild_id, channel_id, game_master_id
            )
            logger.info(f"🎮 Partie créée : ID={game_id}")
            return game_id
    
    async def get_active_game(self, guild_id: int) -> Optional[Dict]:
        """Récupère la partie active d'un serveur"""
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                SELECT * FROM games 
                WHERE guild_id = $1 AND state IN ('lobby', 'in_progress')
                ORDER BY created_at DESC LIMIT 1
                """,
                guild_id
            )
            return dict(row) if row else None
    
    async def update_game_state(self, game_id: int, state: str):
        """Met à jour l'état de la partie"""
        async with self.pool.acquire() as conn:
            await conn.execute(
                "UPDATE games SET state = $1 WHERE id = $2",
                state, game_id
            )
            
            if state == 'in_progress':
                await conn.execute(
                    "UPDATE games SET started_at = NOW() WHERE id = $1",
                    game_id
                )
            elif state == 'finished':
                await conn.execute(
                    "UPDATE games SET ended_at = NOW() WHERE id = $1",
                    game_id
                )
    
    async def increment_round(self, game_id: int) -> int:
        """Incrémente le numéro de round"""
        async with self.pool.acquire() as conn:
            round_num = await conn.fetchval(
                """
                UPDATE games SET current_round = current_round + 1
                WHERE id = $1
                RETURNING current_round
                """,
                game_id
            )
            return round_num
    
    # --- PLAYERS ---
    async def add_player(self, game_id: int, user_id: int, username: str) -> int:
        """Ajoute un joueur à la partie"""
        async with self.pool.acquire() as conn:
            player_id = await conn.fetchval(
                """
                INSERT INTO players (game_id, user_id, username)
                VALUES ($1, $2, $3)
                ON CONFLICT DO NOTHING
                RETURNING id
                """,
                game_id, user_id, username
            )
            return player_id
    
    async def get_players(self, game_id: int, active_only: bool = False) -> List[Dict]:
        """Récupère les joueurs d'une partie"""
        query = """
            SELECT * FROM players 
            WHERE game_id = $1
        """
        if active_only:
            query += " AND is_eliminated = FALSE"
        query += " ORDER BY joined_at"
        
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(query, game_id)
            return [dict(row) for row in rows]
    
    async def eliminate_player(self, player_id: int):
        """Élimine un joueur"""
        async with self.pool.acquire() as conn:
            await conn.execute(
                """
                UPDATE players 
                SET is_eliminated = TRUE, eliminated_at = NOW()
                WHERE id = $1
                """,
                player_id
            )
    
    async def get_active_players_count(self, game_id: int) -> int:
        """Compte les joueurs actifs"""
        async with self.pool.acquire() as conn:
            count = await conn.fetchval(
                "SELECT COUNT(*) FROM players WHERE game_id = $1 AND is_eliminated = FALSE",
                game_id
            )
            return count
    
    # --- QUESTIONS ---
    async def save_question(self, game_id: int, round_number: int, 
                           question_data: Dict) -> int:
        """Sauvegarde une question"""
        async with self.pool.acquire() as conn:
            question_id = await conn.fetchval(
                """
                INSERT INTO questions 
                (game_id, round_number, question_text, option_a, option_b, 
                 option_c, option_d, correct_answer, difficulty)
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
                RETURNING id
                """,
                game_id, round_number, question_data['question'],
                question_data['options']['A'], question_data['options']['B'],
                question_data['options']['C'], question_data['options']['D'],
                question_data['correct'], question_data.get('difficulty', 'medium')
            )
            return question_id
    
    async def save_answer(self, game_id: int, player_id: int, 
                         question_id: int, answer: str, is_correct: bool):
        """Sauvegarde une réponse"""
        async with self.pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO answers (game_id, player_id, question_id, answer, is_correct)
                VALUES ($1, $2, $3, $4, $5)
                """,
                game_id, player_id, question_id, answer, is_correct
            )
    
    # --- REDIS CACHE ---
    async def cache_game_state(self, game_id: int, data: Dict):
        """Cache l'état d'une partie dans Redis"""
        key = f"game:{game_id}"
        await self.redis.hset(key, mapping=data)
        await self.redis.expire(key, 7200)  # 2 heures
    
    async def get_cached_game(self, game_id: int) -> Optional[Dict]:
        """Récupère l'état en cache"""
        key = f"game:{game_id}"
        data = await self.redis.hgetall(key)
        return data if data else None
    
    async def delete_game_cache(self, game_id: int):
        """Supprime le cache d'une partie"""
        await self.redis.delete(f"game:{game_id}")
