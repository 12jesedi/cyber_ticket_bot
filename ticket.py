import discord
from discord.ext import commands
from discord import app_commands
import json
import os
from datetime import datetime
import aiofiles
from typing import Dict, Set

# Store modal completion state per user per ticket
user_modal_state: Dict[int, Dict[str, bool]] = {}  # {user_id: {"ad": bool, "link": bool}}

class AdModal(discord.ui.Modal, title="Advertisement Submission"):
    def __init__(self):
        super().__init__()
    
    ad_text = discord.ui.TextInput(
        label="Enter your advertisement text",
        placeholder="Type your advertisement paragraph here...",
        style=discord.TextStyle.paragraph,
        required=True,
        max_length=1000
    )
    
    async def on_submit(self, interaction: discord.Interaction):
        try:
            user_id = interaction.user.id
            
            # Initialize user state if doesn't exist
            if user_id not in user_modal_state:
                user_modal_state[user_id] = {"ad": False, "link": False}
            
            # Mark ad as completed
            user_modal_state[user_id]["ad"] = True
            print(f"Ad submitted by user {user_id}: {self.ad_text.value[:50]}...")
            
            await interaction.response.send_message(
                "✅ Advertisement submitted successfully!", 
                ephemeral=True
            )
        except Exception as e:
            print(f"Error in AdModal.on_submit: {e}")
            await interaction.response.send_message(
                "❌ An error occurred while submitting your advertisement.",
                ephemeral=True
            )

class LinkModal(discord.ui.Modal, title="Link Submission"):
    def __init__(self):
        super().__init__()
    
    link_url = discord.ui.TextInput(
        label="Enter your link URL",
        placeholder="https://example.com",
        style=discord.TextStyle.short,
        required=True,
        max_length=200
    )
    
    async def on_submit(self, interaction: discord.Interaction):
        try:
            user_id = interaction.user.id
            
            # Initialize user state if doesn't exist
            if user_id not in user_modal_state:
                user_modal_state[user_id] = {"ad": False, "link": False}
            
            # Mark link as completed
            user_modal_state[user_id]["link"] = True
            print(f"Link submitted by user {user_id}: {self.link_url.value}")
            
            await interaction.response.send_message(
                "✅ Link submitted successfully!", 
                ephemeral=True
            )
        except Exception as e:
            print(f"Error in LinkModal.on_submit: {e}")
            await interaction.response.send_message(
                "❌ An error occurred while submitting your link.",
                ephemeral=True
            )

class TicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    
    @discord.ui.button(label="ad", style=discord.ButtonStyle.primary, emoji="📝", custom_id="ticket:ad_button")
    async def ad_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        try:
            print(f"Ad button clicked by user {interaction.user.id}")
            modal = AdModal()
            await interaction.response.send_modal(modal)
        except Exception as e:
            print(f"Error opening ad modal: {e}")
            if not interaction.response.is_done():
                await interaction.response.send_message(
                    "❌ Failed to open advertisement form.",
                    ephemeral=True
                )
    
    @discord.ui.button(label="link", style=discord.ButtonStyle.secondary, emoji="🔗", custom_id="ticket:link_button")
    async def link_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        try:
            print(f"Link button clicked by user {interaction.user.id}")
            modal = LinkModal()
            await interaction.response.send_modal(modal)
        except Exception as e:
            print(f"Error opening link modal: {e}")
            if not interaction.response.is_done():
                await interaction.response.send_message(
                    "❌ Failed to open link form.",
                    ephemeral=True
                )

class ConfirmCloseView(discord.ui.View):
    def __init__(self, ticket_channel, opener_id, created_at):
        super().__init__(timeout=60)
        self.ticket_channel = ticket_channel
        self.opener_id = opener_id
        self.created_at = created_at
    
    @discord.ui.button(label="Confirm Close", style=discord.ButtonStyle.danger, emoji="✅")
    async def confirm_close(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()
        
        # Generate transcript
        transcript = await self.generate_transcript()
        
        # Get log channel from config
        try:
            with open('config.json', 'r') as f:
                config = json.load(f)
                log_channel_id = config.get('log_channel')
        except:
            log_channel_id = None
        
        if log_channel_id:
            log_channel = interaction.guild.get_channel(log_channel_id)
            if log_channel:
                # Create embed for log
                embed = discord.Embed(
                    title="🔒 Ticket Closed",
                    color=discord.Color.red(),
                    timestamp=datetime.now()
                )
                
                opener = interaction.guild.get_member(self.opener_id)
                embed.add_field(
                    name="Ticket Opener", 
                    value=f"{opener.mention if opener else 'Unknown'} (ID: {self.opener_id})",
                    inline=False
                )
                embed.add_field(name="Opened At", value=self.created_at.strftime("%Y-%m-%d %H:%M:%S"), inline=True)
                embed.add_field(name="Closed At", value=datetime.now().strftime("%Y-%m-%d %H:%M:%S"), inline=True)
                embed.add_field(name="Closed By", value=interaction.user.mention, inline=True)
                
                # Send transcript file
                with open(f"transcript_{self.ticket_channel.name}.html", "w", encoding="utf-8") as f:
                    f.write(transcript)
                
                file = discord.File(f"transcript_{self.ticket_channel.name}.html")
                await log_channel.send(embed=embed, file=file)
                
                # Clean up transcript file
                os.remove(f"transcript_{self.ticket_channel.name}.html")
        
        # Clean up user modal state
        if self.opener_id in user_modal_state:
            del user_modal_state[self.opener_id]
        
        # Delete the channel
        await self.ticket_channel.delete()
    
    @discord.ui.button(label="Cancel", style=discord.ButtonStyle.secondary, emoji="❌")
    async def cancel_close(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.edit_message(content="❌ Ticket close cancelled.", view=None)
    
    async def generate_transcript(self):
        """Generate HTML transcript of the channel"""
        messages = []
        async for message in self.ticket_channel.history(limit=None, oldest_first=True):
            messages.append({
                'author': str(message.author),
                'content': message.content,
                'timestamp': message.created_at.strftime("%Y-%m-%d %H:%M:%S"),
                'embeds': [embed.to_dict() for embed in message.embeds] if message.embeds else []
            })
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Ticket Transcript - {self.ticket_channel.name}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .message {{ margin: 10px 0; padding: 10px; border-left: 3px solid #7289da; }}
                .author {{ font-weight: bold; color: #7289da; }}
                .timestamp {{ color: #666; font-size: 0.9em; }}
                .content {{ margin: 5px 0; }}
            </style>
        </head>
        <body>
            <h1>Ticket Transcript: {self.ticket_channel.name}</h1>
            <p>Generated on: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
            <hr>
        """
        
        for msg in messages:
            html_content += f"""
            <div class="message">
                <div class="author">{msg['author']}</div>
                <div class="timestamp">{msg['timestamp']}</div>
                <div class="content">{msg['content']}</div>
            </div>
            """
        
        html_content += "</body></html>"
        return html_content

class TicketCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @app_commands.command(name="cyber", description="Create a new cyber challenge ticket")
    async def cyber(self, interaction: discord.Interaction):
        # Load config to get ticket category
        try:
            with open('config.json', 'r') as f:
                config = json.load(f)
                category_id = config.get('ticket_category')
        except:
            await interaction.response.send_message(
                "❌ Ticket category not configured. Please ask an admin to use `/setcategory`.",
                ephemeral=True
            )
            return
        
        if not category_id:
            await interaction.response.send_message(
                "❌ Ticket category not configured. Please ask an admin to use `/setcategory`.",
                ephemeral=True
            )
            return
        
        category = interaction.guild.get_channel(category_id)
        if not category:
            await interaction.response.send_message(
                "❌ Configured ticket category not found.",
                ephemeral=True
            )
            return
        
        # Check if user already has a ticket
        for channel in category.channels:
            if isinstance(channel, discord.TextChannel) and channel.name.startswith("ticket-"):
                # Check if this user has access to this channel
                for overwrite in channel.overwrites:
                    if isinstance(overwrite, discord.Member) and overwrite.id == interaction.user.id:
                        await interaction.response.send_message(
                            f"❌ You already have an open ticket: {channel.mention}",
                            ephemeral=True
                        )
                        return
        
        # Create ticket channel
        staff_role = interaction.guild.get_role(1104097677463015454)
        
        overwrites = {
            interaction.guild.default_role: discord.PermissionOverwrite(read_messages=False),
            interaction.user: discord.PermissionOverwrite(read_messages=True, send_messages=True),
            interaction.guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True)
        }
        
        if staff_role:
            overwrites[staff_role] = discord.PermissionOverwrite(read_messages=True, send_messages=True)
        
        channel_name = f"ticket-{interaction.user.name}".lower().replace(" ", "-")
        
        try:
            ticket_channel = await interaction.guild.create_text_channel(
                name=channel_name,
                category=category,
                overwrites=overwrites
            )
        except Exception as e:
            await interaction.response.send_message(
                f"❌ Failed to create ticket: {str(e)}",
                ephemeral=True
            )
            return
        
        # Initialize user modal state
        user_modal_state[interaction.user.id] = {"ad": False, "link": False}
        
        # Create embed
        embed = discord.Embed(
            title="Hey New hacker — welcome back for another challenge!",
            description="There's 4 rounds. To win this challenge, first round you must enter the code (ad + link) to get access to the files! Type /data once you're done.",
            color=discord.Color.blue()
        )
        
        # Send embed with buttons
        view = TicketView()
        await ticket_channel.send(embed=embed, view=view)
        
        await interaction.response.send_message(
            f"✅ Ticket created! Please check {ticket_channel.mention}",
            ephemeral=True
        )
    
    @app_commands.command(name="data", description="Access second round after completing first round")
    async def data(self, interaction: discord.Interaction):
        # Check if this is a ticket channel
        if not interaction.channel.name.startswith("ticket-"):
            await interaction.response.send_message(
                "❌ This command can only be used in ticket channels.",
                ephemeral=True
            )
            return
        
        user_id = interaction.user.id
        
        # Check if user has completed both modals
        if user_id in user_modal_state and user_modal_state[user_id]["ad"] and user_modal_state[user_id]["link"]:
            await interaction.response.send_message(
                "🎉 You've entered the second round! To pass this round, you must join the https://discord.gg/ubFq8yursG server & post t2b! checkpoints, sent in one msg."
            )
        else:
            await interaction.response.send_message(
                "❌ You must complete both the advertisement and link submissions first. Use the buttons in the welcome message!",
                ephemeral=True
            )
    
    @app_commands.command(name="close", description="Close a ticket (Staff only)")
    @app_commands.describe(reason="Reason for closing the ticket")
    async def close_ticket(self, interaction: discord.Interaction, reason: str = "No reason provided"):
        # Check if user has the staff role
        staff_role = interaction.guild.get_role(1104097677463015454)
        if staff_role not in interaction.user.roles:
            await interaction.response.send_message(
                "❌ You don't have permission to close tickets.",
                ephemeral=True
            )
            return
        
        # Check if this is a ticket channel
        if not interaction.channel.name.startswith("ticket-"):
            await interaction.response.send_message(
                "❌ This is not a ticket channel.",
                ephemeral=True
            )
            return
        
        # Get ticket opener from channel overwrites
        opener_id = None
        for target, overwrite in interaction.channel.overwrites.items():
            if isinstance(target, discord.Member) and overwrite.read_messages and target.id != interaction.guild.me.id and staff_role not in target.roles:
                opener_id = target.id
                break
        
        if not opener_id:
            await interaction.response.send_message(
                "❌ Could not identify ticket opener.",
                ephemeral=True
            )
            return
        
        # Show confirmation
        embed = discord.Embed(
            title="⚠️ Close Ticket Confirmation",
            description=f"Are you sure you want to close this ticket?\n\n**Reason:** {reason}",
            color=discord.Color.orange()
        )
        
        view = ConfirmCloseView(interaction.channel, opener_id, interaction.channel.created_at)
        await interaction.response.send_message(embed=embed, view=view)
    
    @app_commands.command(name="testbuttons", description="Test the ticket buttons (Admin only)")
    @app_commands.default_permissions(administrator=True)
    async def test_buttons(self, interaction: discord.Interaction):
        """Test command to recreate the ticket buttons"""
        embed = discord.Embed(
            title="🧪 Button Test",
            description="Testing the ad and link buttons - these should work!",
            color=discord.Color.blue()
        )
        
        view = TicketView()
        await interaction.response.send_message(embed=embed, view=view)
    
    @app_commands.command(name="refreshticket", description="Refresh ticket message with new buttons (Admin only)")
    @app_commands.default_permissions(administrator=True)
    async def refresh_ticket(self, interaction: discord.Interaction):
        """Refresh the ticket message with working buttons"""
        # Check if this is a ticket channel
        if not interaction.channel.name.startswith("ticket-"):
            await interaction.response.send_message(
                "❌ This command can only be used in ticket channels.",
                ephemeral=True
            )
            return
        
        # Create the embed again
        embed = discord.Embed(
            title="Hey New hacker — welcome back for another challenge!",
            description="There's 4 rounds. To win this challenge, first round you must enter the code (ad + link) to get access to the files! Type /data once you're done.",
            color=discord.Color.blue()
        )
        
        # Send embed with fresh buttons
        view = TicketView()
        await interaction.response.send_message(
            content="🔄 **Refreshed ticket message with working buttons:**",
            embed=embed, 
            view=view
        )

async def setup(bot):
    await bot.add_cog(TicketCog(bot))