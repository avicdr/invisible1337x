import discord
from discord.ext import commands
import json
import os

WARN_FILE = "warns.json"

class WarnSystem(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.warns = self.load_warns()

    def load_warns(self):
        """Load warns from file"""
        if os.path.exists(WARN_FILE):
            with open(WARN_FILE, "r") as f:
                return json.load(f)
        return {}

    def save_warns(self):
        """Save warns to file"""
        with open(WARN_FILE, "w") as f:
            json.dump(self.warns, f, indent=4)

    @commands.command()
    @commands.has_permissions(manage_messages=True)
    async def warn(self, ctx, member: discord.Member, *, reason="No reason provided"):
        """Warn a user with a reason"""
        user_id = str(member.id)

        if user_id not in self.warns:
            self.warns[user_id] = []

        self.warns[user_id].append({"reason": reason, "moderator": ctx.author.name})

        self.save_warns()

        embed = discord.Embed(
            title="User Warned",
            description=f"{member.mention} has been warned.",
            color=discord.Color.red()
        )
        embed.add_field(name="Reason", value=reason, inline=False)
        embed.add_field(name="Moderator", value=ctx.author.name, inline=False)

        await ctx.send(embed=embed)

    @commands.command(aliases=["warnings"])
    async def warns(self, ctx, member: discord.Member):
        """View warnings of a user"""
        user_id = str(member.id)

        if user_id not in self.warns or len(self.warns[user_id]) == 0:
            await ctx.send(f"{member.mention} has no warnings.")
            return

        embed = discord.Embed(
            title=f"Warnings for {member.name}",
            color=discord.Color.orange()
        )

        for i, warn in enumerate(self.warns[user_id], 1):
            embed.add_field(
                name=f"Warning {i}",
                value=f"**Reason:** {warn['reason']}\n**Moderator:** {warn['moderator']}",
                inline=False
            )

        await ctx.send(embed=embed)

    @commands.command()
    @commands.has_permissions(manage_messages=True)
    async def clearwarns(self, ctx, member: discord.Member):
        """Clear all warnings of a user"""
        user_id = str(member.id)

        if user_id in self.warns:
            del self.warns[user_id]
            self.save_warns()
            await ctx.send(f"All warnings cleared for {member.mention}.")
        else:
            await ctx.send(f"{member.mention} has no warnings.")

async def setup(bot):
    await bot.add_cog(WarnSystem(bot))
