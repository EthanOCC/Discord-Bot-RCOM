import discord
from discord.ext import commands
from discord import app_commands
from database import Database
from config import *

db = Database()

class ScrimsCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    async def is_admin(self, interaction: discord.Interaction) -> bool:
        """Check if user has admin permissions"""
        return interaction.user.guild_permissions.administrator
    
    async def is_captain(self, interaction: discord.Interaction) -> bool:
        """Check if user has the Captain role"""
        try:
            captain_role = interaction.guild.get_role(CAPTAIN_ROLE_ID)
            if not captain_role:
                return False
            return captain_role in interaction.user.roles
        except:
            return False
    
    @app_commands.command(name="create_scrim", description="Create a new scrim lobby")
    async def create_scrim(self, interaction: discord.Interaction, scrim_name: str):
        """Create a new scrim lobby"""
        
        if not await self.is_admin(interaction):
            embed = discord.Embed(
                title="❌ Permission Denied",
                description="Only server admins can create scrims.",
                color=EMBED_COLOR_ERROR
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        import time
        scrim_id = int(time.time() * 1000) % 10000000
        scrim = db.create_scrim(scrim_id, scrim_name, interaction.user.id)
        
        embed = discord.Embed(
            title="Scrim Created",
            description=f"Scrim lobby **{scrim_name}** has been created!",
            color=EMBED_COLOR_SUCCESS
        )
        embed.add_field(name="Scrim ID", value=scrim_id, inline=False)
        embed.add_field(name="Registered Teams", value="0/25", inline=True)
        embed.add_field(name="Reserve List", value="0", inline=True)
        
        await interaction.response.send_message(embed=embed, ephemeral=True)
    
    @app_commands.command(name="register_scrim", description="Register your team for a scrim")
    async def register_scrim(self, interaction: discord.Interaction, scrim_id: int):
        """Register team for scrim"""
        
        if not await self.is_captain(interaction):
            embed = discord.Embed(
                title="❌ Permission Denied",
                description="Only captains can register teams.",
                color=EMBED_COLOR_ERROR
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        scrim = db.get_scrim(scrim_id)
        if not scrim:
            embed = discord.Embed(
                title="❌ Scrim Not Found",
                description=f"Scrim with ID {scrim_id} not found.",
                color=EMBED_COLOR_ERROR
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        user_team = db.get_user_team(interaction.user.id)
        if not user_team:
            embed = discord.Embed(
                title="❌ No Team Found",
                description="You must be in a team to register.",
                color=EMBED_COLOR_ERROR
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        success, result = db.register_team_for_scrim(scrim_id, user_team["id"])
        if not success:
            embed = discord.Embed(
                title="Cannot Register",
                description=result,
                color=EMBED_COLOR_ERROR
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        scrim = db.get_scrim(scrim_id)
        status = "Registered" if result == "registered" else "Added to Reserve List"
        embed = discord.Embed(
            title=status,
            description=f"**{user_team['name']}** {result}!",
            color=EMBED_COLOR_SUCCESS
        )
        embed.add_field(name="Registered Teams", value=f"{len(scrim['registered_teams'])}/25", inline=True)
        embed.add_field(name="Reserve List", value=len(scrim['reserve_list']), inline=True)
        
        await interaction.response.send_message(embed=embed, ephemeral=True)
    
    @app_commands.command(name="view_scrim", description="View a scrim's registered teams")
    async def view_scrim(self, interaction: discord.Interaction, scrim_id: int):
        """View scrim details"""
        
        scrim = db.get_scrim(scrim_id)
        if not scrim:
            embed = discord.Embed(
                title="❌ Scrim Not Found",
                description=f"Scrim with ID {scrim_id} not found.",
                color=EMBED_COLOR_ERROR
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        registered_text = ""
        for i, team_id in enumerate(scrim["registered_teams"], 1):
            team = db.get_team(team_id)
            if team:
                registered_text += f"{i}. **{team['name']}**\n"
        
        if not registered_text:
            registered_text = "No teams registered"
        
        reserve_text = ""
        for i, team_id in enumerate(scrim["reserve_list"], 1):
            team = db.get_team(team_id)
            if team:
                reserve_text += f"{i}. **{team['name']}**\n"
        
        if not reserve_text:
            reserve_text = "No teams on reserve"
        
        embed = discord.Embed(
            title=f"{scrim['name']}",
            description=f"Scrim ID: {scrim_id}",
            color=EMBED_COLOR_INFO
        )
        embed.add_field(name=f"Registered ({len(scrim['registered_teams'])}/25)", value=registered_text, inline=False)
        embed.add_field(name=f"Reserve ({len(scrim['reserve_list'])})", value=reserve_text, inline=False)
        
        await interaction.response.send_message(embed=embed, ephemeral=True)

async def setup(bot):
    await bot.add_cog(ScrimsCog(bot))
