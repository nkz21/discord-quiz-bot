import discord
from typing import Callable, Dict
from config.constants import ButtonEmoji

class GameView(discord.ui.View):
    def __init__(self, on_answer: Callable, timeout: int = 30):
        super().__init__(timeout=timeout)
        self.on_answer = on_answer
        self.answers: Dict[int, str] = {}  # user_id -> answer
    
    async def _handle_answer(self, interaction: discord.Interaction, answer: str):
        """Gestion commune des réponses"""
        user_id = interaction.user.id
        
        # Vérifier si déjà répondu
        if user_id in self.answers:
            await interaction.response.send_message(
                "❌ Tu as déjà répondu !",
                ephemeral=True
            )
            return
        
        # Enregistrer la réponse
        self.answers[user_id] = answer
        
        await interaction.response.send_message(
            f"✅ Réponse enregistrée : **{answer}**",
            ephemeral=True
        )
        
        # Callback
        await self.on_answer(interaction, answer)
    
    @discord.ui.button(
        label="A",
        style=discord.ButtonStyle.primary,
        emoji=ButtonEmoji.A,
        custom_id="game:answer_a"
    )
    async def button_a(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_answer(interaction, "A")
    
    @discord.ui.button(
        label="B",
        style=discord.ButtonStyle.primary,
        emoji=ButtonEmoji.B,
        custom_id="game:answer_b"
    )
    async def button_b(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_answer(interaction, "B")
    
    @discord.ui.button(
        label="C",
        style=discord.ButtonStyle.primary,
        emoji=ButtonEmoji.C,
        custom_id="game:answer_c"
    )
    async def button_c(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_answer(interaction, "C")
    
    @discord.ui.button(
        label="D",
        style=discord.ButtonStyle.primary,
        emoji=ButtonEmoji.D,
        custom_id="game:answer_d"
    )
    async def button_d(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._handle_answer(interaction, "D")
    
    async def on_timeout(self):
        """Désactive les boutons après timeout"""
        for item in self.children:
            item.disabled = True
