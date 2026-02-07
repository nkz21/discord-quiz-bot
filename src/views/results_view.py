import discord

class ResultsView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=10)  # 10 secondes avant le prochain round
    
    @discord.ui.button(
        label="Résultats détaillés",
        style=discord.ButtonStyle.secondary,
        emoji="📊",
        custom_id="results:details"
    )
    async def details_button(self, interaction: discord.Interaction, 
                           button: discord.ui.Button):
        await interaction.response.send_message(
            "📊 Statistiques complètes bientôt disponibles !",
            ephemeral=True
        )
