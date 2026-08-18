import json
import os
from datetime import datetime
from config import DATABASE_FILE


class Database:
    """Handles all data storage for the bot."""

    def __init__(self):
        self.file = DATABASE_FILE
        self.data = self.load_data()

    def load_data(self):
        """Load data from JSON file."""
        if os.path.exists(self.file):
            try:
                with open(self.file, "r", encoding="utf-8") as file:
                    return json.load(file)
            except (OSError, json.JSONDecodeError):
                return self._get_empty_data()
        return self._get_empty_data()

    def _get_empty_data(self):
        return {
            "teams": {},
            "scrims": {},
            "user_teams": {},
        }

    def save(self):
        with open(self.file, "w", encoding="utf-8") as file:
            json.dump(self.data, file, indent=2)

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
        self.save()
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
        self.save()
        return True

    def set_team_logo(self, team_id, logo_url):
        team = self.get_team(team_id)
        if not team:
            return False
        team["logo_url"] = logo_url
        self.save()
        return True

    def transfer_ownership(self, team_id, new_captain_id, new_captain_name):
        team = self.get_team(team_id)
        if not team:
            return False
        team["captain_id"] = new_captain_id
        team["captain_name"] = new_captain_name
        self.save()
        return True

    def disband_team(self, team_id):
        team = self.get_team(team_id)
        if not team:
            return False
        for member in team["main_roster"] + team["substitutes"]:
            self.data["user_teams"].pop(str(member["user_id"]), None)
        del self.data["teams"][str(team_id)]
        self.save()
        return True

    def get_user_team(self, user_id):
        team_id = self.data["user_teams"].get(str(user_id))
        return self.get_team(int(team_id)) if team_id else None

    def create_scrim(self, scrim_id, scrim_name, creator_id):
        scrim = {
            "id": scrim_id,
            "name": scrim_name,
            "creator_id": creator_id,
            "registered_teams": [],
            "reserve_list": [],
            "created_at": datetime.now().isoformat(),
            "status": "open",
        }
        self.data["scrims"][str(scrim_id)] = scrim
        self.save()
        return scrim

    def get_scrim(self, scrim_id):
        return self.data["scrims"].get(str(scrim_id))

    def scrim_exists(self, scrim_id):
        return str(scrim_id) in self.data["scrims"]

    def register_team_for_scrim(self, scrim_id, team_id):
        scrim = self.get_scrim(scrim_id)
        team = self.get_team(team_id)
        if not scrim or not team:
            return False, "Scrim or team not found"
        if len(team["main_roster"]) < 4:
            return False, f"Team needs at least 4 members on main roster ({len(team['main_roster'])}/4)"
        if team_id in scrim["registered_teams"]:
            return False, "Team already registered"
        if team_id in scrim["reserve_list"]:
            return False, "Team already on reserve list"
        from config import MAX_TEAMS_IN_SCRIM
        if len(scrim["registered_teams"]) < MAX_TEAMS_IN_SCRIM:
            scrim["registered_teams"].append(team_id)
            result = "registered"
        else:
            scrim["reserve_list"].append(team_id)
            result = "reserve"
        self.save()
        return True, result

    def remove_team_from_scrim(self, scrim_id, team_id):
        scrim = self.get_scrim(scrim_id)
        if not scrim:
            return False
        removed = False
        if team_id in scrim["registered_teams"]:
            scrim["registered_teams"].remove(team_id)
            removed = True
            if scrim["reserve_list"]:
                scrim["registered_teams"].append(scrim["reserve_list"].pop(0))
        elif team_id in scrim["reserve_list"]:
            scrim["reserve_list"].remove(team_id)
            removed = True
        if removed:
            self.save()
        return removed

    def get_all_teams(self):
        return list(self.data["teams"].values())

    def get_all_scrims(self):
        return list(self.data["scrims"].values())
