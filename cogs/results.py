import discord
from discord.ext import commands
from discord import app_commands
import os
from pathlib import Path

# Try to import pytesseract for OCR
try:
    import pytesseract
    from PIL import Image
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False

from database import Database
from config import *

db = Database()

class ResultsSubmissionModal(discord.ui.Modal, title="Submit Match Result"):
    placement = discord.ui.TextInput(
        label="Team Placement (1-25)",
        placeholder="e.g., 8",
        min_length=1,
        max_length=2,
        custom_id="placement_input"
    )
    kills = discord.ui.TextInput(
        label="Team Kills",
        placeholder="e.g., 8",
        min_length=1,
        max_length=3,
        custom_id="kills_input"
    )
    
    async def on_submit(self, interaction: discord.Interaction):
        try:
            placement = int(self.placement.value.strip())
            kills = int(self.kills.value.strip())
            
            # Validate placement
            if placement < 1 or placement > 25:
                embed = discord.Embed(
                    title="❌ Invalid Placement",
                    description="Placement must be between 1 and 25.",
                    color=EMBED_COLOR_ERROR
                )
                await interaction.response.send_message(embed=embed, ephemeral=True)
                return
            
            # Validate kills
            if kills < 0:
                embed = discord.Embed(
                    title="❌ Invalid Kills",
                    description="Kills cannot be negative.",
                    color=EMBED_COLOR_ERROR
                )
                await interaction.response.send_message(embed=embed, ephemeral=True)
                return
            
            # Get user's team
            user_team = db.get_user_team(interaction.user.id)
            if not user_team:
                embed = discord.Embed(
                    title="❌ No Team Found",
                    description="You're not in a team. Create or join a team first.",
                    color=EMBED_COLOR_ERROR
                )
                await interaction.response.send_message(embed=embed, ephemeral=True)
                return
            
            # Add match result
            points = kills + (26 - placement)
            db.add_match_result(user_team["id"], placement, kills)
            
            embed = discord.Embed(
                title="✅ Match Result Submitted",
                description=f"Great job **{user_team['name']}**!",
                color=EMBED_COLOR_SUCCESS
            )
            embed.add_field(name="Placement", value=f"#{placement}", inline=True)
            embed.add_field(name="Kills", value=kills, inline=True)
            embed.add_field(name="Points Earned", value=f"+{points}", inline=True)
            
            await interaction.response.send_message(embed=embed, ephemeral=True)
            
        except ValueError:
            embed = discord.Embed(
                title="❌ Invalid Input",
                description="Placement and kills must be numbers.",
                color=EMBED_COLOR_ERROR
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)


class ResultsPanel(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    
    @discord.ui.button(label="📊 Submit Match Result", style=discord.ButtonStyle.green, custom_id="btn_submit_result")
    async def submit_result(self, interaction: discord.Interaction, button: discord.ui.Button):
        modal = ResultsSubmissionModal()
        await interaction.response.send_modal(modal)
    
    @discord.ui.button(label="🏆 Leaderboard", style=discord.ButtonStyle.gold, custom_id="btn_leaderboard")
    async def leaderboard(self, interaction: discord.Interaction, button: discord.ui.Button):
        leaderboard = db.get_leaderboard()
        
        if not leaderboard:
            embed = discord.Embed(
                title="🏆 Leaderboard",
                description="No results yet. Submit your match results!",
                color=EMBED_COLOR_INFO
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        embed = discord.Embed(
            title="🏆 SCRIM LEADERBOARD",
            description="Ranked by Total Points (Kills + Placement Score)",
            color=EMBED_COLOR_GOLD
        )
        
        leaderboard_text = ""
        for idx, team in enumerate(leaderboard, 1):
            medal = "🥇" if idx == 1 else "🥈" if idx == 2 else "🥉" if idx == 3 else f"#{idx}"
            avg_place = f"{team['avg_placement']:.1f}" if team['avg_placement'] > 0 else "N/A"
            leaderboard_text += f"{medal} **{team['name']}** - {team['total_points']} pts | {team['kills']} kills | Avg Place: {avg_place}\n"
        
        embed.description = leaderboard_text
        embed.set_footer(text=f"Updated at {discord.utils.format_dt(discord.utils.utcnow())}")
        
        await interaction.response.send_message(embed=embed, ephemeral=False)
    
    @discord.ui.button(label="📈 My Team Stats", style=discord.ButtonStyle.blurple, custom_id="btn_my_stats")
    async def my_stats(self, interaction: discord.Interaction, button: discord.ui.Button):
        user_team = db.get_user_team(interaction.user.id)
        if not user_team:
            embed = discord.Embed(
                title="❌ No Team Found",
                description="You're not in a team.",
                color=EMBED_COLOR_ERROR
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        stats = db.get_team_stats(user_team["id"])
        if not stats or stats["matches"] == 0:
            embed = discord.Embed(
                title=f"📈 {user_team['name']} - Stats",
                description="No matches submitted yet.",
                color=EMBED_COLOR_INFO
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)
            return
        
        avg_placement = sum(stats["placements"]) / len(stats["placements"])
        
        embed = discord.Embed(
            title=f"📈 {user_team['name']} - Team Stats",
            color=EMBED_COLOR_INFO
        )
        embed.add_field(name="Matches Played", value=stats["matches"], inline=True)
        embed.add_field(name="Total Kills", value=stats["kills"], inline=True)
        embed.add_field(name="Total Points", value=stats["total_points"], inline=True)
        embed.add_field(name="Avg Placement", value=f"#{avg_placement:.1f}", inline=True)
        embed.add_field(name="Best Placement", value=f"#{min(stats['placements'])}", inline=True)
        embed.add_field(name="Worst Placement", value=f"#{max(stats['placements'])}", inline=True)
        
        await interaction.response.send_message(embed=embed, ephemeral=True)


class ResultsCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.command(name="post_results_panel", hidden=True)
    @commands.is_owner()
    async def post_results_panel(self, ctx):
        """Post the results submission panel to the current channel."""
        embed = discord.Embed(
            title="📊 SCRIM RESULTS TRACKER",
            description="Submit your team's match results and view the live leaderboard!",
            color=EMBED_COLOR_INFO
        )
        embed.add_field(name="📊 Submit Match Result", value="Click the button to submit your team's placement and kills.", inline=False)
        embed.add_field(name="🏆 Leaderboard", value="View the current standings of all teams ranked by points.", inline=False)
        embed.add_field(name="📈 My Team Stats", value="Check your team's cumulative statistics.", inline=False)
        embed.set_footer(text="Scoring: Points = Kills + (26 - Placement)")
        
        await ctx.channel.send(embed=embed, view=ResultsPanel())
        await ctx.send("✅ Results panel posted!", delete_after=5)

async def setup(bot):
    await bot.add_cog(ResultsCog(bot))
