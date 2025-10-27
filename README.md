# Cyber Ticket Bot

A Discord bot for managing cyber challenge tickets with interactive forms and automated transcription.

## Features

- **Ticket System**: Create private ticket channels with `/cyber` command
- **Interactive Forms**: [ad] and [link] buttons for user submissions
- **Progress Tracking**: `/data` command to advance through challenge rounds
- **Admin Controls**: `/close` command with transcript generation
- **Configuration**: Easy setup with `/setcategory` and `/setlog` commands

## Commands

### User Commands
- `/cyber` - Create a new cyber challenge ticket
- `/data` - Access second round after completing first round requirements

### Admin Commands
- `/close <reason>` - Close a ticket with optional reason
- `/setcategory <category>` - Set ticket creation category
- `/setlog <channel>` - Set log channel for transcripts
- `/config` - View current bot configuration
- `/testbuttons` - Test button functionality
- `/refreshticket` - Refresh ticket message with working buttons

## Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Bot**:
   - Edit `main.py` and replace `YOUR_BOT_TOKEN_HERE` with your Discord bot token
   - Or create a separate config file for the token

3. **Run Bot**:
   ```bash
   python main.py
   ```

4. **Initial Configuration** (as admin):
   - Use `/setcategory` to set where tickets are created
   - Use `/setlog` to set where transcripts are sent

## File Structure

- `main.py` - Bot entry point and initialization
- `ticket.py` - Ticket system functionality and commands
- `config.py` - Configuration management commands
- `config.json` - Persistent bot configuration
- `requirements.txt` - Python dependencies

## Requirements

- Python 3.8+
- discord.py 2.3.0+
- Proper Discord bot permissions:
  - Manage Channels
  - Send Messages
  - Use Slash Commands
  - Attach Files

## Staff Role

The bot uses staff role ID `1104097677463015454` for ticket permissions and admin commands.

## License

This project is for educational/demonstration purposes.