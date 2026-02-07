import discord
from typing import List
from models.player import Player
from models.question import Question
from config.constants import COLORS, ButtonEmoji

class EmbedBuilder:
    
    @staticmethod
    def lobby_embed(players: List[Player], game_master_name: str) -> discord.Embed:
        """Embed du lobby"""
        embed = discord.Embed(
            title="🎮 Quiz Battle Royale - Lobby",
            description=f"Maître du jeu : **{game_master_name}**\n\n"
                       f"Cliquez sur {ButtonEmoji.JOIN} pour rejoindre la partie !",
            color=COLORS['lobby']
        )
        
        if players:
            player_list = "\n".join([
                f"{i+1}. {p.username}" for i, p in enumerate(players)
            ])
            embed.add_field(
                name=f"👥 Joueurs ({len(players)})",
                value=player_list,
                inline=False
            )
        else:
            embed.add_field(
                name="👥 Joueurs (0)",
                value="*Aucun joueur pour le moment*",
                inline=False
            )
        
        embed.set_footer(text="Le maître du jeu lancera la partie avec /quiz_begin")
        return embed
    
    @staticmethod
    def question_embed(round_num: int, question: Question, 
                      players_alive: int, timeout: int) -> discord.Embed:
        """Embed d'une question"""
        embed = discord.Embed(
            title=f"❓ Round {round_num}",
            description=f"**{question.question}**\n\n",
            color=COLORS['question']
        )
        
        # Options
        options_text = ""
        for key, value in question.options.items():
            emoji = getattr(ButtonEmoji, key)
            options_text += f"{emoji} **{key}** : {value}\n"
        
        embed.add_field(
            name="Réponses possibles",
            value=options_text,
            inline=False
        )
        
        embed.add_field(
            name="⏱️ Temps",
            value=f"{timeout} secondes",
            inline=True
        )
        
        embed.add_field(
            name="👥 Joueurs restants",
            value=str(players_alive),
            inline=True
        )
        
        embed.set_footer(text="Cliquez sur votre réponse !")
        return embed
    
    @staticmethod
    def results_embed(correct_answer: str, eliminated: List[str], 
                     survived: List[str]) -> discord.Embed:
        """Embed des résultats d'un round"""
        emoji = getattr(ButtonEmoji, correct_answer)
        
        embed = discord.Embed(
            title="📊 Résultats du Round",
            description=f"✅ Bonne réponse : {emoji} **{correct_answer}**",
            color=COLORS['correct']
        )
        
        if survived:
            embed.add_field(
                name=f"✅ Survivants ({len(survived)})",
                value="\n".join(survived) if len(survived) <= 10 else f"{len(survived)} joueurs",
                inline=True
            )
        
        if eliminated:
            embed.add_field(
                name=f"❌ Éliminés ({len(eliminated)})",
                value="\n".join(eliminated) if len(eliminated) <= 10 else f"{len(eliminated)} joueurs",
                inline=True
            )
        
        return embed
    
    @staticmethod
    def winner_embed(winner_name: str, total_rounds: int) -> discord.Embed:
        """Embed du vainqueur"""
        embed = discord.Embed(
            title="🏆 VICTOIRE !",
            description=f"**{winner_name}** remporte la partie !\n\n"
                       f"🎯 {total_rounds} rounds survivés",
            color=COLORS['winner']
        )
        
        embed.set_footer(text="Bravo ! 🎉")
        return embed
    
    @staticmethod
    def no_winner_embed() -> discord.Embed:
        """Embed si tous les joueurs sont éliminés"""
        embed = discord.Embed(
            title="💀 Aucun Vainqueur",
            description="Tous les joueurs ont été éliminés !\n\nAucun vainqueur cette fois.",
            color=COLORS['eliminated']
        )
        return embed
    
    @staticmethod
    def error_embed(message: str) -> discord.Embed:
        """Embed d'erreur"""
        embed = discord.Embed(
            title="❌ Erreur",
            description=message,
            color=COLORS['eliminated']
        )
        return embed
