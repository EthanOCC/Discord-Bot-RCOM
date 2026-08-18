import json
import os
from datetime import datetime
from config import DATABASE_FILE, STATS_FILE


class Database:
    """Handles all data storage for the bot."""

    def __init__(self):
        self.file = DATABASE_FILE
        self.stats_file = STATS_FILE
        self.data = self.load_data()
        self.stats = self.load_stats()

    def load_data(self):
        """Load data from JSON file."""
        if os.path.exists(self.file):
            try:
                with open(self.file, "r", encoding="utf-8") as file:
                    return json.load(file)
            except (OSError, json.JSONDecodeError):
                return self._get_empty_data()
        return self._get_empty_data()

    def load_stats(self):
        """Load stats from JSON file."""
        if os.path.exists(self.stats_file):
            try:
                with open(self.stats_file, "r", encoding="utf-8") as file:
                    return json.load(file)
            except (OSError, json.JSONDecodeError):
                return self._get_empty_stats()
        return self._get_empty_stats()

    def _get_empty_data(self):
        return {
            "teams": {},
            "scrims": {},
            "user_teams": {},
        }

    def _get_empty_stats(self):
        return {
            "teams": {},  # team_id -> {"name": "", "kills": 0, "placements": [], "total_points": 0, "matches": 0}
        }

    def save(self):
        with open(self.file, "w", encoding="utf-8") as file:
            json.dump(self.data, file, indent=2)

    def save_stats(self):
        with open(self.stats_file, "w", encoding="utf-8") as file:
            json.dump(self.stats, file, indent=2)

    def create_team(self, team_id, team_name, captain_id, captain_name, abbreviation, team_role_id):
        team = {
            "id": team_id,
            "name": team_name,
            "abbreviation": abbreviation,
            "team_role_id": team_role_id,
            "captain_id": captain_id,
            "captain_name": captain_name,
            "logo_url": None,
            "main_roster": [{"user_id": captain_id, "username": captain_name}],
            "substitutes": [],
            "created_at": datetime.now().isoformat(),
        }
        self.data["teams"][str(team_id)] = team
        self.data["user_teams"][str(captain_id)] = str(team_id)
        
        # Initialize stats for this team
        self.stats["teams"][str(team_id)] = {
            "name": team_name,
            "kills": 0,
            "placements": [],
            "total_points": 0,
            "matches": 0
        }
        
        self.save()
        self.save_stats()
        return team

    def get_team(self, team_id):
        return self.data["teams"].get(str(team_id))

    def get_team_role_id(self, team_id):
        team = self.get_team(team_id)
        return team.get("team_role_id") if team else None

    def team_exists(self, team_id):
        return str(team_id) in self.data["teams"]

    def add_member(self, team_id, user_id, username, is_substitute=False):
        team = self.get_team(team_id)
        if not team:
            return False
        member = {"user_id": user_id, "username": username}
        roster = team["substitutes"] if is_substitute else team["main_roster"]
        if is_substitute and len(roster) >= 2:
            return False
        roster.append(member)
        self.data["user_teams"][str(user_id)] = str(team_id)
        self.save()
        return True

    def remove_member(self, team_id, user_id):
        team = self.get_team(team_id)
        if not team:
            return False
        team["main_roster"] = [member for member in team["main_roster"] if member["user_id"] != user_id]
        team["substitutes"] = [member for member in team["substitutes"] if member["user_id"] != user_id]
        self.data["user_teams"].pop(str(user_id), None)
        self.save()
        return True

    def rename_team(self, team_id, new_name):
        team = self.get_team(team_id)
        if not team:
            return False
        team["name"] = new_name
        self.stats["teams"][str(team_id)]["name"] = new_name
        self.save()
        self.save_stats()
        return True

    def disband_team(self, team_id):
        team = self.get_team(team_id)
        if not team:
            return False
        for member in team["main_roster"] + team["substitutes"]:
            self.data["user_teams"].pop(str(member["user_id"]), None)
        del self.data["teams"][str(team_id)]
        if str(team_id) in self.stats["teams"]:
            del self.stats["teams"][str(team_id)]
        self.save()
        self.save_stats()
        return True

    def get_user_team(self, user_id):
        team_id = self.data["user_teams"].get(str(user_id))
        return self.get_team(int(team_id)) if team_id else None

    # ===== STATS METHODS =====
    def add_match_result(self, team_id, placement, kills):
        """Add a match result for a team and calculate points."""
        team_id_str = str(team_id)
        
        if team_id_str not in self.stats["teams"]:
            return False
        
        # Calculate points: kills + (26 - placement)
        points = kills + (26 - placement)
        
        stats = self.stats["teams"][team_id_str]
        stats["kills"] += kills
        stats["placements"].append(placement)
        stats["total_points"] += points
        stats["matches"] += 1
        
        self.save_stats()
        return True

    def get_leaderboard(self, limit=25):
        """Get leaderboard sorted by total points (highest to lowest)."""
        teams_list = []
        for team_id, stats in self.stats["teams"].items():
            teams_list.append({
                "team_id": team_id,
                "name": stats["name"],
                "kills": stats["kills"],
                "placements": stats["placements"],
                "matches": stats["matches"],
                "total_points": stats["total_points"],
                "avg_placement": sum(stats["placements"]) / len(stats["placements"]) if stats["placements"] else 0
            })
        
        # Sort by total_points descending
        teams_list.sort(key=lambda x: x["total_points"], reverse=True)
        return teams_list[:limit]

    def get_team_stats(self, team_id):
        """Get stats for a specific team."""
        return self.stats["teams"].get(str(team_id))

    def reset_season(self):
        """Reset all stats for a new season."""
        for team_id in self.stats["teams"]:
            self.stats["teams"][team_id] = {
                "name": self.stats["teams"][team_id]["name"],
                "kills": 0,
                "placements": [],
                "total_points": 0,
                "matches": 0
            }
        self.save_stats()
