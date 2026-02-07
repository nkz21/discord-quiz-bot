import discord
from discord import app_commands
from discord.ext import commands
import asyncio
from typing import Optional
from config.settings import settings
from services.game_manager import GameManager
from services.player_manager import PlayerManager
from views.lobby_view import LobbyView
from views.game_view import GameView
from utils.embed_builder import EmbedBuilder
from utils.logger import setup_logger

logger = setup_logger("commands")

class GameMasterCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.game_manager = GameManager(bot.db)
        self.player_manager = PlayerManager(bot.db)
        self.active_lobbies = {}  # guild_id -> message
        self.active_games = {}  # game_id -> game_data
    
    @app_commands.command(name="quiz_start", description="Créer un lobby pour une partie de quiz")
    async def quiz_start(self, interaction: discord.Interaction):
        """Crée un nouveau lobby"""
        await interaction.response.defer()
        
        # Créer la partie
        game = await self.game_manager.create_game(
            guild_id=interaction.guild_id,
            channel_id=interaction.channel_id,
            game_master_id=interaction.user.id
        )
        
        if not game:
            await interaction.followup.send(
                embed=EmbedBuilder.error_embed(
                    "❌ Une partie est déjà en cours sur ce serveur !\n"
                    "Utilisez `/quiz_stop` pour l'annuler."
                )
            )
            return
        
        # Créer l'embed du lobby
        embed = EmbedBuilder.lobby_embed([], interaction.user.display_name)
        
        # Callbacks pour les boutons
        async def on_join(button_interaction: discord.Interaction):
            player_id = await self.player_manager.add_player(
                game.id,
                button_interaction.user.id,
                button_interaction.user.display_name
            )
            
            if player_id:
                # Mettre à jour l'embed
                players = await self.player_manager.get_all_players(game.id)
                new_embed = EmbedBuilder.lobby_embed(
                    players, 
                    interaction.user.display_name
                )
                await button_interaction.response.edit_message(embed=new_embed)
            else:
                await button_interaction.response.send_message(
                    "✅ Tu es déjà dans la partie !",
                    ephemeral=True
                )
        
        async def on_leave(button_interaction: discord.Interaction):
            await button_interaction.response.send_message(
                "⚠️ Fonction de départ bientôt disponible",
                ephemeral=True
            )
        
        # Envoyer le message avec les boutons
        view = LobbyView(on_join, on_leave)
        message = await interaction.followup.send(embed=embed, view=view)
        
        self.active_lobbies[interaction.guild_id] = {
            'message': message,
            'game_id': game.id
        }
        
        logger.info(f"✅ Lobby créé par {interaction.user.display_name} (Game ID: {game.id})")
    
    @app_commands.command(name="quiz_begin", description="Démarrer la partie (minimum 2 joueurs)")
    async def quiz_begin(self, interaction: discord.Interaction):
        """Lance la partie"""
        await interaction.response.defer()
        
        # Récupérer la partie active
        game_data = await self.bot.db.get_active_game(interaction.guild_id)
        if not game_data:
            await interaction.followup.send(
                embed=EmbedBuilder.error_embed(
                    "❌ Aucune partie en attente !\n"
                    "Utilisez `/quiz_start` pour créer un lobby."
                )
            )
            return
        
        game_id = game_data['id']
        
        # Vérifier que c'est le game master
        if game_data['game_master_id'] != interaction.user.id:
            await interaction.followup.send(
                embed=EmbedBuilder.error_embed(
                    "❌ Seul le maître du jeu peut démarrer la partie !"
                ),
                ephemeral=True
            )
            return
        
        # Démarrer la partie
        started = await self.game_manager.start_game(game_id)
        
        if not started:
            await interaction.followup.send(
                embed=EmbedBuilder.error_embed(
                    f"❌ Il faut au moins {settings.MIN_PLAYERS} joueurs pour commencer !"
                )
            )
            return
        
        await interaction.followup.send("🎮 **La partie commence !**")
        
        # Lancer le jeu
        asyncio.create_task(self._run_game(interaction.channel, game_id))
    
    async def _run_game(self, channel: discord.TextChannel, game_id: int):
        """Boucle principale du jeu"""
        logger.info(f"🎮 Début de la partie {game_id}")
        
        while True:
            # Vérifier s'il reste assez de joueurs
            active_count = await self.bot.db.get_active_players_count(game_id)
            
            if active_count <= 1:
                break
            
            # Jouer un round
            await asyncio.sleep(3)  # Pause entre les rounds
            
            round_data = await self.game_manager.play_round(game_id)
            question = round_data['question']
            question_id = round_data['question_id']
            round_num = round_data['round_number']
            
            # Récupérer les joueurs actifs
            players = await self.player_manager.get_active_players(game_id)
            player_dict = {p.user_id: p.id for p in players}
            
            # Afficher la question
            embed = EmbedBuilder.question_embed(
                round_num, 
                question, 
                len(players),
                settings.QUESTION_TIMEOUT
            )
            
            # Dictionnaire pour collecter les réponses
            answers = {}
            
            async def on_answer(interaction: discord.Interaction, answer: str):
                """Callback quand un joueur répond"""
                if interaction.user.id in player_dict:
                    player_id = player_dict[interaction.user.id]
                    answers[player_id] = answer
            
            view = GameView(on_answer, timeout=settings.QUESTION_TIMEOUT)
            question_message = await channel.send(embed=embed, view=view)
            
            # Attendre les réponses
            await asyncio.sleep(settings.QUESTION_TIMEOUT + 1)
            
            # Désactiver les boutons
            for item in view.children:
                item.disabled = True
            await question_message.edit(view=view)
            
            # Traiter les réponses
            results = await self.game_manager.process_answers(
                game_id, question_id, question, answers
            )
            
            # Récupérer les noms des joueurs pour l'affichage
            all_players = await self.player_manager.get_all_players(game_id)
            player_names = {p.id: p.username for p in all_players}
            
            eliminated_names = [player_names[pid] for pid in results['eliminated']]
            survived_names = [player_names[pid] for pid in results['survived']]
            
            # Afficher les résultats
            results_embed = EmbedBuilder.results_embed(
                results['correct_answer'],
                eliminated_names,
                survived_names
            )
            await channel.send(embed=results_embed)
            
            # Vérifier s'il y a un vainqueur
            winner_id = await self.game_manager.check_winner(game_id)
            if winner_id is not None:
                break
        
        # Fin de partie
        await self._end_game(channel, game_id)
    
    async def _end_game(self, channel: discord.TextChannel, game_id: int):
        """Termine la partie et affiche le vainqueur"""
        game_data = await self.bot.db.get_active_game(channel.guild.id)
        
        if game_data:
            round_num = game_data['current_round']
            winner = await self.player_manager.get_winner(game_id)
            
            if winner:
                embed = EmbedBuilder.winner_embed(winner.username, round_num)
                await channel.send(embed=embed)
                logger.info(f"🏆 Vainqueur : {winner.username}")
            else:
                embed = EmbedBuilder.no_winner_embed()
                await channel.send(embed=embed)
                logger.info("💀 Aucun vainqueur")
        
        # Nettoyer
        if channel.guild.id in self.active_lobbies:
            del self.active_lobbies[channel.guild.id]
    
    @app_commands.command(name="quiz_stop", description="Annuler la partie en cours")
    async def quiz_stop(self, interaction: discord.Interaction):
        """Annule la partie"""
        await interaction.response.defer()
        
        game_data = await self.bot.db.get_active_game(interaction.guild_id)
        
        if not game_data:
            await interaction.followup.send(
                embed=EmbedBuilder.error_embed("❌ Aucune partie en cours !")
            )
            return
        
        # Vérifier que c'est le game master
        if game_data['game_master_id'] != interaction.user.id:
            await interaction.followup.send(
                embed=EmbedBuilder.error_embed(
                    "❌ Seul le maître du jeu peut annuler la partie !"
                ),
                ephemeral=True
            )
            return
        
        await self.game_manager.cancel_game(game_data['id'])
        
        await interaction.followup.send("🛑 **Partie annulée**")
        
        # Nettoyer
        if interaction.guild_id in self.active_lobbies:
            del self.active_lobbies[interaction.guild_id]

async def setup(bot):
    await bot.add_cog(GameMasterCog(bot))
