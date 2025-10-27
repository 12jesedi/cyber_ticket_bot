import discord
from discord.ext import commands
import asyncio
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)

class CyberTicketBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.guilds = True
        intents.message_content = True
        intents.members = True
        
        super().__init__(
            command_prefix='!',
            intents=intents,
            help_command=None
        )
    
    async def setup_hook(self):
        # Load cogs
        await self.load_extension('ticket')
        await self.load_extension('config')
        
        # Add persistent views
        from ticket import TicketView
        self.add_view(TicketView())
        print("Added persistent TicketView")
        
        # Sync commands
        try:
            synced = await self.tree.sync()
            print(f"Synced {len(synced)} command(s)")
        except Exception as e:
            print(f"Failed to sync commands: {e}")
    
    async def on_ready(self):
        print(f'{self.user} has connected to Discord!')
        print(f'Bot is in {len(self.guilds)} guilds')

async def main():
    bot = CyberTicketBot()
    
    # Replace with your bot token
    TOKEN = "YOUR_DISCORD_BOT_TOKEN_HERE"
    
    try:
        await bot.start(TOKEN)
    except KeyboardInterrupt:
        await bot.close()

if __name__ == "__main__":
    asyncio.run(main())