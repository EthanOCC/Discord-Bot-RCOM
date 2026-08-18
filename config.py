# Configuration settings for the Discord Bot

# Scrim Lobby Settings
MAX_TEAMS_IN_SCRIM = 25
MIN_ROSTER_SIZE = 4
MAX_SUBSTITUTES = 2

# Team Settings
MAX_TEAM_NAME_LENGTH = 50
MAX_TEAM_MEMBERS = 6  # 4 main + 2 subs

# Database file location
DATABASE_FILE = "bot_data.json"
STATS_FILE = "scrim_stats.json"

# Color settings for embeds
EMBED_COLOR_SUCCESS = 0x00FF00
EMBED_COLOR_ERROR = 0xFF0000
EMBED_COLOR_INFO = 0x0099FF
EMBED_COLOR_WARNING = 0xFFCC00
EMBED_COLOR_GOLD = 0xFFD700
EMBED_COLOR_SILVER = 0xC0C0C0
EMBED_COLOR_BRONZE = 0xCD7F32

# Discord Role IDs
CAPTAIN_ROLE_ID = 1507167582015328286

# Results Channel ID (where the permanent panel will be posted)
# Set this to your desired channel ID
RESULTS_CHANNEL_ID = None  # Will be set dynamically or via command
