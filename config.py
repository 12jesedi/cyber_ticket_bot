import discord
from discord.ext import commands
from discord import app_commands
import json
import os

class ConfigCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        # Ensure config file exists
        if not os.path.exists('config.json'):
            with open('config.json', 'w') as f:
                json.dump({"ticket_category": None, "log_channel": None}, f, indent=2)
    
    def load_config(self):
        """Load configuration from config.json"""
        try:
            with open('config.json', 'r') as f:
                return json.load(f)
        except:
            return {"ticket_category": None, "log_channel": None}
    
    def save_config(self, config):
        """Save configuration to config.json"""
        with open('config.json', 'w') as f:
            json.dump(config, f, indent=2)
    
    @app_commands.command(name="setcategory", description="Set the category for ticket channels (Admin only)")
    @app_commands.describe(category="The category where ticket channels will be created")
    @app_commands.default_permissions(administrator=True)
    async def set_category(self, interaction: discord.Interaction, category: discord.CategoryChannel):
        """Set the ticket category"""
        config = self.load_config()
        config['ticket_category'] = category.id
        self.save_config(config)
        
        embed = discord.Embed(
            title="✅ Category Set",
            description=f"Ticket category has been set to: **{category.name}**",
            color=discord.Color.green()
        )
        
        await interaction.response.send_message(embed=embed)
    
    @app_commands.command(name="setlog", description="Set the log channel for ticket transcripts (Admin only)")
    @app_commands.describe(channel="The channel where ticket logs will be sent")
    @app_commands.default_permissions(administrator=True)
    async def set_log(self, interaction: discord.Interaction, channel: discord.TextChannel):
        """Set the log channel"""
        config = self.load_config()
        config['log_channel'] = channel.id
        self.save_config(config)
        
        embed = discord.Embed(
            title="✅ Log Channel Set",
            description=f"Log channel has been set to: {channel.mention}",
            color=discord.Color.green()
        )
        
        await interaction.response.send_message(embed=embed)
    
    @app_commands.command(name="config", description="View current configuration (Admin only)")
    @app_commands.default_permissions(administrator=True)
    async def view_config(self, interaction: discord.Interaction):
        """View current configuration"""
        config = self.load_config()
        
        embed = discord.Embed(
            title="🔧 Bot Configuration",
            color=discord.Color.blue()
        )
        
        # Ticket Category
        category_id = config.get('ticket_category')
        if category_id:
            category = interaction.guild.get_channel(category_id)
            category_text = category.name if category else f"Category not found (ID: {category_id})"
        else:
            category_text = "Not set"
        
        embed.add_field(name="Ticket Category", value=category_text, inline=False)
        
        # Log Channel
        log_id = config.get('log_channel')
        if log_id:
            log_channel = interaction.guild.get_channel(log_id)
            log_text = log_channel.mention if log_channel else f"Channel not found (ID: {log_id})"
        else:
            log_text = "Not set"
        
        embed.add_field(name="Log Channel", value=log_text, inline=False)
        
        await interaction.response.send_message(embed=embed)

async def setup(bot):
    await bot.add_cog(ConfigCog(bot))