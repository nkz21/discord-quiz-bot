import discord
from discord import app_commands
from discord.ext import commands

class PlayerCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @app_commands.command(name="stats", description="Voir tes statistiques")
    async def stats(self, interaction: discord.Interaction):
        """Affiche les stats du joueur"""
        await interaction.response.send_message(
            "📊 **Statistiques**\n\nFonctionnalité bientôt disponible !",
            ephemeral=True
        )
    
    @app_commands.command(name="leaderboard", description="Voir le classement du serveur")
    async def leaderboard(self, interaction: discord.Interaction):
        """Affiche le leaderboard"""
        await interaction.response.send_message(
            "🏆 **Classement**\n\nFonctionnalité bientôt disponible !",
            ephemeral=True
        )

async def setup(bot):
    await bot.add_cog(PlayerCog(bot))
