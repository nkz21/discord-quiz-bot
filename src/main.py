import discord
from discord.ext import commands
import asyncio
from core.database import Database
from utils.logger import setup_logger
from config.settings import settings

logger = setup_logger()

class QuizBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.members = True
        
        super().__init__(
            command_prefix="!",
            intents=intents,
            help_command=None
        )
        
        self.db = None
    
    async def setup_hook(self):
        """Appelé avant la connexion au serveur Discord"""
        logger.info("🔧 Initialisation de la base de données...")
        self.db = Database()
        await self.db.connect()
        
        logger.info("📦 Chargement des commandes...")
        try:
            await self.load_extension("commands.game_master")
            await self.load_extension("commands.player")
            logger.info("✅ Commandes chargées")
        except Exception as e:
            logger.error(f"❌ Erreur chargement commandes : {e}")
            raise
        
        logger.info("🔄 Synchronisation des commandes slash...")
        try:
            synced = await self.tree.sync()
            logger.info(f"✅ {len(synced)} commandes synchronisées")
        except Exception as e:
            logger.error(f"❌ Erreur sync commandes : {e}")
    
    async def on_ready(self):
        logger.info(f"✅ Bot connecté en tant que {self.user}")
        logger.info(f"📊 Serveurs : {len(self.guilds)}")
        logger.info(f"🔖 Discord.py version: {discord.__version__}")
        
        await self.change_presence(
            activity=discord.Game(name="🎮 Quiz Battle Royale | /quiz_start")
        )
    
    async def on_command_error(self, ctx, error):
        """Gestion des erreurs de commandes"""
        logger.error(f"Erreur commande : {error}")
    
    async def close(self):
        """Fermeture propre du bot"""
        logger.info("🛑 Arrêt du bot...")
        if self.db:
            await self.db.close()
        await super().close()

async def main():
    bot = QuizBot()
    
    try:
        logger.info("🚀 Démarrage du bot...")
        await bot.start(settings.DISCORD_TOKEN)
    except KeyboardInterrupt:
        logger.info("⏸️  Interruption clavier détectée")
    except Exception as e:
        logger.error(f"❌ Erreur fatale : {e}")
    finally:
        await bot.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("👋 Arrêt du bot")
