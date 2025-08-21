import discord
from discord.ext import commands
import json
import os

PAYMENT_FILE = "database/payment_methods.json"

class Payment(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        if not os.path.exists("database"):
            os.makedirs("database")
        if not os.path.exists(PAYMENT_FILE):
            with open(PAYMENT_FILE, "w") as f:
                json.dump({}, f, indent=4)

    def load_payments(self):
        with open(PAYMENT_FILE, "r") as f:
            return json.load(f)

    def save_payments(self, data):
        with open(PAYMENT_FILE, "w") as f:
            json.dump(data, f, indent=4)

    @commands.command()
    async def setltc(self, ctx, address: str):
        """Set your Litecoin (LTC) address."""
        if not address.startswith("L"):
            return await ctx.send("Invalid Litecoin address. Must start with 'L'.")
        
        payments = self.load_payments()
        payments.setdefault(str(ctx.author.id), {})["ltc"] = address
        self.save_payments(payments)

        await ctx.send(f"✅ Successfully set your Litecoin address: `{address}`")

    @commands.command()
    async def ltc(self, ctx, user: discord.Member = None):
        """Retrieve a user's Litecoin (LTC) address."""
        user = user or ctx.author
        payments = self.load_payments()
        
        if str(user.id) in payments and "ltc" in payments[str(user.id)]:
            address = payments[str(user.id)]["ltc"]
            await ctx.send(f"💰 {user.mention}'s Litecoin address: `{address}`")
        else:
            await ctx.send(f"🚫 {user.mention} has not set a Litecoin address.")

    @commands.command()
    async def setltc2(self, ctx, address: str):
        """Set your second Litecoin (LTC2) address."""
        if not address.startswith("L"):
            return await ctx.send("Invalid Litecoin address. Must start with 'L'.")
        
        payments = self.load_payments()
        payments.setdefault(str(ctx.author.id), {})["ltc2"] = address
        self.save_payments(payments)

        await ctx.send(f"✅ Successfully set your second Litecoin address: `{address}`")

    @commands.command()
    async def ltc2(self, ctx, user: discord.Member = None):
        """Retrieve a user's second Litecoin (LTC2) address."""
        user = user or ctx.author
        payments = self.load_payments()
        
        if str(user.id) in payments and "ltc2" in payments[str(user.id)]:
            address = payments[str(user.id)]["ltc2"]
            await ctx.send(f"💰 {user.mention}'s second Litecoin address: `{address}`")
        else:
            await ctx.send(f"🚫 {user.mention} has not set a second Litecoin address.")

    @commands.command()
    async def setusdt(self, ctx, address: str):
        """Set your USDT address."""
        payments = self.load_payments()
        payments.setdefault(str(ctx.author.id), {})["usdt"] = address
        self.save_payments(payments)

        await ctx.send(f"✅ Successfully set your USDT address: `{address}`")

    @commands.command()
    async def usdt(self, ctx, user: discord.Member = None):
        """Retrieve a user's USDT address."""
        user = user or ctx.author
        payments = self.load_payments()
        
        if str(user.id) in payments and "usdt" in payments[str(user.id)]:
            address = payments[str(user.id)]["usdt"]
            await ctx.send(f"💰 {user.mention}'s USDT address: `{address}`")
        else:
            await ctx.send(f"🚫 {user.mention} has not set a USDT address.")

    @commands.command()
    async def setupi(self, ctx, address: str):
        """Set your UPI address."""
        payments = self.load_payments()
        payments.setdefault(str(ctx.author.id), {})["upi"] = address
        self.save_payments(payments)

        await ctx.send(f"✅ Successfully set your UPI address: `{address}`")

    @commands.command()
    async def upi(self, ctx, user: discord.Member = None):
        """Retrieve a user's UPI address."""
        user = user or ctx.author
        payments = self.load_payments()
        
        if str(user.id) in payments and "upi" in payments[str(user.id)]:
            address = payments[str(user.id)]["upi"]
            await ctx.send(f"💰 {user.mention}'s UPI address: `{address}`")
        else:
            await ctx.send(f"🚫 {user.mention} has not set a UPI address.")

    @commands.command()
    async def setupi2(self, ctx, address: str):
        """Set your second UPI (UPI2) address."""
        payments = self.load_payments()
        payments.setdefault(str(ctx.author.id), {})["upi2"] = address
        self.save_payments(payments)

        await ctx.send(f"✅ Successfully set your second UPI address: `{address}`")

    @commands.command()
    async def upi2(self, ctx, user: discord.Member = None):
        """Retrieve a user's second UPI (UPI2) address."""
        user = user or ctx.author
        payments = self.load_payments()
        
        if str(user.id) in payments and "upi2" in payments[str(user.id)]:
            address = payments[str(user.id)]["upi2"]
            await ctx.send(f"💰 {user.mention}'s second UPI address: `{address}`")
        else:
            await ctx.send(f"🚫 {user.mention} has not set a second UPI address.")

async def setup(bot):
    await bot.add_cog(Payment(bot))