# Discord Bot - Team & Scrim Manager

A complete Discord bot for managing competitive teams and scrim lobbies, ready to deploy on Replit.

## Features

### Team Management
- ✅ Create teams with a captain
- ✅ Add/remove members (main roster and substitutes)
- ✅ View team roster
- ✅ Disband team

### Scrim Lobbies
- ✅ Create scrim lobbies (max 25 teams)
- ✅ Team registration with validation
- ✅ Reserve list system
- ✅ Auto-promotion from reserve when team leaves
- ✅ View scrim teams and reserve list

## 🚀 Quick Start on Replit

### 1. Import to Replit
1. Go to [Replit.com](https://replit.com)
2. Click "Import from GitHub"
3. Paste: `https://github.com/EthanOCC/Discord-Bot-RCOM`
4. Click "Import"

### 2. Set Up Secrets (Environment Variables)
1. In Replit, click the "Secrets" icon (lock icon on the left sidebar)
2. Add these secrets:
   - **Key:** `DISCORD_TOKEN` | **Value:** Your bot token
   - **Key:** `GUILD_ID` | **Value:** Your Discord server ID

### 3. Run the Bot
- Click the "Run" button
- Your bot will stay online 24/7 on Replit!

## 🤖 Getting Your Bot Token

1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Click "New Application"
3. Go to "Bot" section and click "Add Bot"
4. Copy the token under "TOKEN"
5. Enable these **Intents**:
   - ✅ Message Content Intent
   - ✅ Server Members Intent
   - ✅ Presence Intent

## 📩 Adding Bot to Your Server

1. Go to **OAuth2 > URL Generator**
2. Select scopes: `bot`
3. Select permissions:
   - ✅ Send Messages
   - ✅ Embed Links
   - ✅ Manage Messages
   - ✅ Manage Roles
4. Copy the generated URL and open it to invite the bot to your server

## 📋 Commands

### Team Commands
- `/create_team <name> <abbreviation>` - Create a new team
- `/add_member <member>` - Add member to team
- `/view_roster` - View team roster
- `/disband_team` - Disband your team (captain only)

### Scrim Commands
- `/create_scrim <name>` - Create a scrim lobby (admin only)
- `/register_scrim <scrim_id>` - Register team for scrim
- `/view_scrim <scrim_id>` - View scrim teams and reserves

## ⚙️ Configuration

Edit `config.py` to customize:
- Team size limits
- Scrim team limits
- Embed colors
- Discord role IDs

## 📊 Team Rules

- **Teams**: 4 main roster + 2 substitutes (6 total max)
- **Scrims**: Maximum 25 teams per lobby
- **Registration**: Teams need minimum 4 main roster members to register
- **Reserves**: Teams beyond the 25 limit go to reserve list
- **Auto-Promotion**: When a registered team leaves, the first reserve team is promoted

## 💾 Data Storage

All data is stored in `bot_data.json` (persistent on Replit)

## 📝 Need Help?

If you need to modify the bot functionality, just ask and we can update it!
