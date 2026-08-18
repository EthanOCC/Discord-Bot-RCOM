import discord
from discord.ext import commands
from discord import app_commands
from database import Database
from config import *

db = Database()

class TeamsCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    async def is_captain(self, interaction: discord.Interaction) -> bool:
        """Check if user has the Captain role"""
        try:
            captain_role = interaction.guild.get_role(CAPTAIN_ROLE_ID)
            if not captain_role:
                return False
            return captain_role in interaction.user.roles
        except:
            return False
    
    def is_in_team(self, user_id) -> bool:
        """Check if user is in any team"""
        return db.get_user_team(user_id) is not None
    
    @app_commands.command(name="create_team", description="Create a new team")
    async def create_team(self, interaction: discord.Interaction, team_name: str, team_abbreviation: str):
        """Create a new team"""
        
        if db.get_user_team(interaction.user.id):
            embed = discord.Embed(
                title="Already in Team",
                description="You're already a member of a team. Leave or disband your current team first.",
                color=EMBED_COLOR_ERROR
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        if len(team_name) > MAX_TEAM_NAME_LENGTH:
            embed = discord.Embed(
                title="Team Name Too Long",
                description=f"Team name must be {MAX_TEAM_NAME_LENGTH} characters or less.",
                color=EMBED_COLOR_ERROR
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        if len(team_abbreviation) > 10 or len(team_abbreviation) < 2:
            embed = discord.Embed(
                title="Invalid Abbreviation",
                description="Team abbreviation must be between 2-10 characters.",
                color=EMBED_COLOR_ERROR
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        import time
        team_id = int(time.time() * 1000) % 10000000
        team_role = discord.utils.get(interaction.guild.roles, name=team_abbreviation.upper())
        
        if not team_role:
            try:
                team_role = await interaction.guild.create_role(
                    name=team_abbreviation.upper(),
                    color=discord.Color.random(),
                    mentionable=True
                )
            except Exception as e:
                embed = discord.Embed(
                    title="Error Creating Role",
                    description=f"Could not create Discord role: {str(e)}",
                    color=EMBED_COLOR_ERROR
                )
                await interaction.response.send_message(embed=embed, ephemeral=True)
                return
        
        team = db.create_team(team_id, team_name, interaction.user.id, interaction.user.name, team_abbreviation.upper(), team_role.id)
        
        try:
            captain_role = interaction.guild.get_role(CAPTAIN_ROLE_ID)
            if captain_role:
                await interaction.user.add_roles(captain_role)
        except Exception as e:
            print(f"Error adding Captain role: {e}")
        
        try:
            await interaction.user.add_roles(team_role)
        except Exception as e:
            print(f"Error adding team role: {e}")
        
        embed = discord.Embed(
            title="Team Created",
            description=f"Team **{team_name}** has been created!",
            color=EMBED_COLOR_SUCCESS
        )
        embed.add_field(name="Captain", value=interaction.user.mention, inline=False)
        embed.add_field(name="Team Role", value=f"<@&{team_role.id}>", inline=True)
        embed.add_field(name="Abbreviation", value=team_abbreviation.upper(), inline=True)
        embed.add_field(name="Current Members", value="1/6", inline=True)
        
        await interaction.response.send_message(embed=embed, ephemeral=True)
    
    @app_commands.command(name="add_member", description="Add a member to your team")
    async def add_member(self, interaction: discord.Interaction, member: discord.User, is_substitute: bool = False):
        """Add a member to team"""
        
        if not await self.is_captain(interaction):
            embed = discord.Embed(
                title="❌ Permission Denied",
                description="Only captains can add members.",
                color=EMBED_COLOR_ERROR
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        user_team = db.get_user_team(interaction.user.id)
        if not user_team:
            embed = discord.Embed(
                title="❌ No Team Found",
                description="You must be a team captain to add members.",
                color=EMBED_COLOR_ERROR
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        if db.get_user_team(member.id):
            embed = discord.Embed(
                title="Member Already in Team",
                description=f"{member.mention} is already in a team.",
                color=EMBED_COLOR_ERROR
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        total_members = len(user_team["main_roster"]) + len(user_team["substitutes"])
        if total_members >= MAX_TEAM_MEMBERS:
            embed = discord.Embed(
                title="Team Full",
                description=f"Team is full ({total_members}/{MAX_TEAM_MEMBERS}).",
                color=EMBED_COLOR_ERROR
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        success = db.add_member(user_team["id"], member.id, member.name, is_substitute)
        if not success:
            embed = discord.Embed(
                title="Cannot Add Member",
                description="Maximum substitutes reached (2).",
                color=EMBED_COLOR_ERROR
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        team_role_id = db.get_team_role_id(user_team["id"])
        if team_role_id:
            try:
                team_role = interaction.guild.get_role(team_role_id)
                if team_role:
                    await member.add_roles(team_role)
            except:
                pass
        
        user_team = db.get_team(user_team["id"])
        role = "substitute" if is_substitute else "main roster"
        
        embed = discord.Embed(
            title="Member Added",
            description=f"{member.mention} added to {user_team['name']}!",
            color=EMBED_COLOR_SUCCESS
        )
        embed.add_field(name="Total Members", value=f"{len(user_team['main_roster']) + len(user_team['substitutes'])}/6", inline=True)
        
        await interaction.response.send_message(embed=embed, ephemeral=True)
    
    @app_commands.command(name="view_roster", description="View your team's roster")
    async def view_roster(self, interaction: discord.Interaction):
        """View team roster"""
        
        user_team = db.get_user_team(interaction.user.id)
        if not user_team:
            embed = discord.Embed(
                title="❌ No Team Found",
                description="You're not in a team.",
                color=EMBED_COLOR_ERROR
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        main_roster_text = ""
        for i, member in enumerate(user_team["main_roster"], 1):
            member_str = f"{i}. {member['username']}"
            if member['user_id'] == user_team['captain_id']:
                member_str += " (Captain)"
            main_roster_text += member_str + "\n"
        
        if not main_roster_text:
            main_roster_text = "No members"
        
        subs_text = ""
        for i, member in enumerate(user_team["substitutes"], 1):
            subs_text += f"{i}. {member['username']}\n"
        
        if not subs_text:
            subs_text = "No substitutes"
        
        embed = discord.Embed(
            title=f"{user_team['name']} - Roster",
            color=EMBED_COLOR_INFO
        )
        embed.add_field(name=f"Main Roster ({len(user_team['main_roster'])}/4)", value=main_roster_text, inline=False)
        embed.add_field(name=f"Substitutes ({len(user_team['substitutes'])}/2)", value=subs_text, inline=False)
        
        await interaction.response.send_message(embed=embed, ephemeral=True)
    
    @app_commands.command(name="disband_team", description="Disband your team")
    async def disband_team(self, interaction: discord.Interaction):
        """Disband team"""
        
        if not await self.is_captain(interaction):
            embed = discord.Embed(
                title="❌ Permission Denied",
                description="Only captains can disband teams.",
                color=EMBED_COLOR_ERROR
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        user_team = db.get_user_team(interaction.user.id)
        if not user_team:
            embed = discord.Embed(
                title="❌ No Team Found",
                description="You're not in a team.",
                color=EMBED_COLOR_ERROR
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        team_name = user_team["name"]
        db.disband_team(user_team["id"])
        
        embed = discord.Embed(
            title="Team Disbanded",
            description=f"**{team_name}** has been disbanded.",
            color=EMBED_COLOR_SUCCESS
        )
        
        await interaction.response.send_message(embed=embed, ephemeral=True)

async def setup(bot):
    await bot.add_cog(TeamsCog(bot))
