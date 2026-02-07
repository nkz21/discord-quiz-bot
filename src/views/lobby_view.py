import discord
from typing import Callable
from config.constants import ButtonEmoji

class LobbyView(discord.ui.View):
    def __init__(self, on_join: Callable, on_leave: Callable):
        super().__init__(timeout=None)  # Pas de timeout pour le lobby
        self.on_join = on_join
        self.on_leave = on_leave
    
    @discord.ui.button(
        label="Rejoindre",
        style=discord.ButtonStyle.success,
        emoji=ButtonEmoji.JOIN,
        custom_id="lobby:join"
    )
    async def join_button(self, interaction: discord.Interaction, 
                         button: discord.ui.Button):
        await self.on_join(interaction)
    
    @discord.ui.button(
        label="Quitter",
        style=discord.ButtonStyle.danger,
        emoji=ButtonEmoji.LEAVE,
        custom_id="lobby:leave"
    )
    async def leave_button(self, interaction: discord.Interaction, 
                          button: discord.ui.Button):
        await self.on_leave(interaction)
