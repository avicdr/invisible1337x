import discord
from discord.ext import commands, tasks
import sqlite3
import os
from datetime import datetime, timedelta
import jishaku


os.environ["JISHAKU_NO_DM_TRACEBACK"] = "True"
os.environ["JISHAKU_HIDE"] = "True"
os.environ["JISHAKU_NO_UNDERSCORE"] = "True"
os.environ["JISHAKU_FORCE_PAGINATOR"] = "True"

intents = discord.Intents.all()
bot = commands.Bot(command_prefix='>>>', intents=intents, owner_ids={1342832965750886461})
data_db = "data.db"
whitelist_db = "whitelist.db"
admin_users = set()
mod_users = set()
whitelisted_guilds = set()

async def load_whitelisted_guilds():
    conn = sqlite3.connect(whitelist_db)
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS whitelist (guild_id INTEGER PRIMARY KEY)")
    cursor.execute("CREATE TABLE IF NOT EXISTS admins (user_id INTEGER PRIMARY KEY)")
    cursor.execute("CREATE TABLE IF NOT EXISTS mods (user_id INTEGER PRIMARY KEY)")
    
    cursor.execute("SELECT guild_id FROM whitelist")
    whitelisted_guilds.update(row[0] for row in cursor.fetchall())
    
    cursor.execute("SELECT user_id FROM admins")
    admin_users.update(row[0] for row in cursor.fetchall())
    
    cursor.execute("SELECT user_id FROM mods")
    mod_users.update(row[0] for row in cursor.fetchall())
    
    conn.close()

async def add_guild_to_whitelist(guild_id):
    conn = sqlite3.connect(whitelist_db)
    cursor = conn.cursor()
    cursor.execute("INSERT OR IGNORE INTO whitelist (guild_id) VALUES (?)", (guild_id,))
    conn.commit()
    conn.close()

async def remove_guild_from_whitelist(guild_id):
    conn = sqlite3.connect(whitelist_db)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM whitelist WHERE guild_id = ?", (guild_id,))
    conn.commit()
    conn.close()

async def add_admin_user(user_id):
    conn = sqlite3.connect(whitelist_db)
    cursor = conn.cursor()
    cursor.execute("INSERT OR IGNORE INTO admins (user_id) VALUES (?)", (user_id,))
    conn.commit()
    conn.close()

async def remove_admin_user(user_id):
    conn = sqlite3.connect(whitelist_db)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM admins WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()

    
async def add_mod_user(user_id):
    conn = sqlite3.connect(whitelist_db)
    cursor = conn.cursor()
    cursor.execute("INSERT OR IGNORE INTO mods (user_id) VALUES (?)", (user_id,))
    conn.commit()
    conn.close()

async def remove_mod_user(user_id):
    conn = sqlite3.connect(whitelist_db)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM mods WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()

def is_whitelisted(ctx):
    return ctx.guild and ctx.guild.id in whitelisted_guilds

async def whitelist_check(ctx):
    if not is_whitelisted(ctx):
        await ctx.send("This server is not whitelisted to use this bot.")
        return False
    return True

def is_admin(ctx):
    return ctx.author.id in admin_users

def is_mod(ctx):
    return ctx.author.id in mod_users or admin_users

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")
    await load_whitelisted_guilds()

data_db = "data.db"

async def fetch_total_exchange_data(cursor, date_filter=None):
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()

    total_i2c = 0
    total_c2i = 0

    for table in tables:
        user_id = table[0]

        if date_filter:
            cursor.execute(f"SELECT SUM(lb_i2c), SUM(lb_c2i) FROM [{user_id}] WHERE {date_filter}")
        else:
            cursor.execute(f"SELECT SUM(lb_i2c), SUM(lb_c2i) FROM [{user_id}]")

        result = cursor.fetchone()
        if result:
            total_i2c += result[0] if result[0] else 0
            total_c2i += result[1] if result[1] else 0

    return total_i2c, total_c2i



@bot.command()
async def whitelist(ctx, action: str, guild_id: int):
    """Add or remove guilds from the whitelist."""
    if not is_admin(ctx):
        await ctx.send("You do not have permission to modify the whitelist.")
        return

    if action.lower() == "add":
        if guild_id in whitelisted_guilds:
            await ctx.send(f"Guild {guild_id} is already whitelisted.")
        else:
            whitelisted_guilds.add(guild_id)
            await add_guild_to_whitelist(guild_id)
            await ctx.send(f"Guild {guild_id} has been added to the whitelist.")

    elif action.lower() == "remove":
        if guild_id not in whitelisted_guilds:
            await ctx.send(f"Guild {guild_id} is not in the whitelist.")
        else:
            whitelisted_guilds.remove(guild_id)
            await remove_guild_from_whitelist(guild_id)
            await ctx.send(f"Guild {guild_id} has been removed from the whitelist.")

    else:
        await ctx.send("Invalid action. Use 'add' or 'remove'.")

@bot.command()
async def admin(ctx, action: str, user_id: int):
    """Add or remove admin users for whitelist management."""
    if ctx.author.id not in admin_users:
        await ctx.send("You do not have permission to modify admin users.")
        return

    if action.lower() == "add":
        if user_id in admin_users:
            await ctx.send(f"User {user_id} is already an admin.")
        else:
            admin_users.add(user_id)
            await add_admin_user(user_id)
            await ctx.send(f"User {user_id} has been added as an admin.")

    elif action.lower() == "remove":
        if user_id not in admin_users:
            await ctx.send(f"User {user_id} is not an admin.")
        else:
            admin_users.remove(user_id)
            await remove_admin_user(user_id)
            await ctx.send(f"User {user_id} has been removed as an admin.")

    else:
        await ctx.send("Invalid action. Use 'add' or 'remove'.")

@bot.command()
async def mod(ctx, action: str, user_id: int):
    """Add or remove admin users for whitelist management."""
    if ctx.author.id not in admin_users:
        await ctx.send("You do not have permission to modify admin users.")
        return

    if action.lower() == "add":
        if user_id in mod_users:
            await ctx.send(f"User {user_id} is already an mod.")
        else:
            mod_users.add(user_id)
            await add_mod_user(user_id)
            await ctx.send(f"User {user_id} has been added as an mod.")

    elif action.lower() == "remove":
        if user_id not in mod_users:
            await ctx.send(f"User {user_id} is not an mod.")
        else:
            mod_users.remove(user_id)
            await remove_mod_user(user_id)
            await ctx.send(f"User {user_id} has been removed as an mod.")

    else:
        await ctx.send("Invalid action. Use 'add' or 'remove'.")

@bot.command()
async def add(ctx, user: discord.Member, amount: float = 0):
    team_fusion_role = discord.utils.get(ctx.guild.roles, name="Team Fusion")
    if team_fusion_role not in ctx.author.roles:
        await ctx.send("You must have the 'Team Fusion' role to use this command.")
        return
    if not await whitelist_check(ctx):
        return
    user_id = f"user_{ctx.author.id}"
    today_date = datetime.now().strftime("%Y-%m-%d")
    conn = sqlite3.connect(data_db)
    cursor = conn.cursor()
    try:
        cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS [{user_id}] (
            date TEXT UNIQUE,
            i2c REAL DEFAULT 0,
            c2i REAL DEFAULT 0,
            lb_i2c REAL DEFAULT 0,
            lb_c2i REAL DEFAULT 0,
            PENDING REAL DEFAULT 0
        )
        """)
        category = ctx.channel.category.name if ctx.channel.category else "Unknown"
        cursor.execute(f"SELECT i2c, c2i, lb_i2c, lb_c2i FROM [{user_id}] WHERE date = ?", (today_date,))
        result = cursor.fetchone()
        if category in ["INR 2 CRYPTO", "INR 2 CRYPTO OVERFLOW"]:
            if result:
                cursor.execute(f"UPDATE [{user_id}] SET i2c = i2c + ?, lb_i2c = lb_i2c + ? WHERE date = ?", (amount, amount, today_date))
            else:
                cursor.execute(f"INSERT INTO [{user_id}] (date, i2c, lb_i2c) VALUES (?, ?, ?)", (today_date, amount, amount))
        elif category in ["CRYPTO 2 INR", "CRYPTO 2 INR OVERFLOW"]:
            if result:
                cursor.execute(f"UPDATE [{user_id}] SET c2i = c2i + ?, lb_c2i = lb_c2i + ? WHERE date = ?", (amount, amount, today_date))
            else:
                cursor.execute(f"INSERT INTO [{user_id}] (date, c2i, lb_c2i) VALUES (?, ?, ?)", (today_date, amount, amount))

        else:
            await ctx.send("Data not added.")
        conn.commit()
    finally:
        conn.close()

@bot.command(aliases=["t"])
async def total(ctx, user: discord.Member = None):
    team_fusion_role = discord.utils.get(ctx.guild.roles, name="Team Fusion")
    if team_fusion_role not in ctx.author.roles:
        await ctx.send("You must have the 'Team Fusion' role to use this command.")
        return
    if not await whitelist_check(ctx):
        return
    user_id = f"user_{user.id if user else ctx.author.id}"

    conn = sqlite3.connect(data_db)
    cursor = conn.cursor()

    try:
        cursor.execute(f"SELECT SUM(lb_i2c), SUM(lb_c2i) FROM [{user_id}]")
        result = cursor.fetchone()
        if result:
            total_i2c = result[0] if result[0] else 0
            total_c2i = result[1] if result[1] else 0
            embed = discord.Embed(title=f"Total Transactions for {user if user else ctx.author.name}", color=discord.Color.blue())
            embed.add_field(name="INR 2 CRYPTO", value=f"{total_i2c}$", inline=False)
            embed.add_field(name="CRYPTO 2 INR", value=f"{total_c2i}$", inline=False)
            await ctx.send(embed=embed)
        else:
            await ctx.send("No Data Found.")
    except Exception as e:
        await ctx.send(f"No Data Found.")
    finally:
        conn.close()

@bot.command()
async def today(ctx, user: discord.Member = None):
    team_fusion_role = discord.utils.get(ctx.guild.roles, name="Team Fusion")
    if team_fusion_role not in ctx.author.roles:
        await ctx.send("You must have the 'Team Fusion' role to use this command.")
        return
    if not await whitelist_check(ctx):
        return
    user_id = f"user_{user.id if user else ctx.author.id}"
    today_date = datetime.now().strftime("%Y-%m-%d")

    conn = sqlite3.connect(data_db)
    cursor = conn.cursor()

    try:
        cursor.execute(f"SELECT lb_i2c, lb_c2i FROM [{user_id}] WHERE date = ?", (today_date,))
        result = cursor.fetchone()
        if result:
            today_i2c = result[0] if result[0] else 0
            today_c2i = result[1] if result[1] else 0

            embed = discord.Embed(title=f"Today's Transactions for {user if user else ctx.author.name}", color=discord.Color.green())
            embed.add_field(name="INR 2 CRYPTO", value=f"{today_i2c}$", inline=False)
            embed.add_field(name="CRYPTO 2 INR", value=f"{today_c2i}$", inline=False)

            await ctx.send(embed=embed)
        else:
            await ctx.send("No Data Found.")
    except Exception as e:
        await ctx.send("No Data Found.")
    finally:
        conn.close()

@bot.command()
async def alldays(ctx, user: discord.Member = None):
    team_fusion_role = discord.utils.get(ctx.guild.roles, name="Team Fusion")
    if team_fusion_role not in ctx.author.roles:
        await ctx.send("You must have the 'Team Fusion' role to use this command.")
        return
    if not await whitelist_check(ctx):
        return

    user_id = f"user_{user.id if user else ctx.author.id}"

    conn = sqlite3.connect(data_db)
    cursor = conn.cursor()

    try:
        cursor.execute(f"SELECT date, lb_i2c, lb_c2i FROM [{user_id}] ORDER BY date")
        records = cursor.fetchall()

        if not records:
            await ctx.send("No data found for the user.")
            return

        description = ""

        for record in records:
            date, i2c, c2i = record
            i2c = i2c if i2c else 0
            c2i = c2i if c2i else 0
            description += f"**Date:** {date}\n**INR 2 CRYPTO**: {i2c:.2f}$\n**CRYPTO 2 INR**: {c2i:.2f}$\n\n"

        embed = discord.Embed(
            title=f"Daily Transactions for {user.name if user else ctx.author.name}",
            description=description,
            color=discord.Color.green()
        )

        await ctx.send(embed=embed)

    except Exception as e:
        await ctx.send(f"An error occurred while fetching data: {e}")

    finally:
        conn.close()

@bot.command()
async def yesterday(ctx, user: discord.Member = None):
    team_fusion_role = discord.utils.get(ctx.guild.roles, name="Team Fusion")
    if team_fusion_role not in ctx.author.roles:
        await ctx.send("You must have the 'Team Fusion' role to use this command.")
        return
    if not await whitelist_check(ctx):
        return
    user_id = f"user_{user.id if user else ctx.author.id}"
    yesterday_date = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")

    conn = sqlite3.connect(data_db)
    cursor = conn.cursor()

    try:
        cursor.execute(f"SELECT lb_i2c, lb_c2i FROM [{user_id}] WHERE date = ?", (yesterday_date,))
        result = cursor.fetchone()
        if result:
            yesterday_i2c = result[0] if result[0] else 0
            yesterday_c2i = result[1] if result[1] else 0
            embed = discord.Embed(title=f"Yesterday's Transactions for {user if user else ctx.author.name}", color=discord.Color.orange())
            embed.add_field(name="INR 2 CRYPTO", value=f"{yesterday_i2c}$", inline=False)
            embed.add_field(name="CRYPTO 2 INR", value=f"{yesterday_c2i}$", inline=False)
            await ctx.send(embed=embed)
        else:
            await ctx.send("No Data Found.")
    except Exception as e:
        await ctx.send("No Data Found.")
    finally:
        conn.close()

@bot.command()
async def monthly(ctx, user: discord.Member = None):
    team_fusion_role = discord.utils.get(ctx.guild.roles, name="Team Fusion")
    if team_fusion_role not in ctx.author.roles:
        await ctx.send("You must have the 'Team Fusion' role to use this command.")
        return
    if not await whitelist_check(ctx):
        return
    user_id = f"user_{user.id if user else ctx.author.id}"
    current_month = datetime.now().strftime("%Y-%m")

    conn = sqlite3.connect(data_db)
    cursor = conn.cursor()
    try:
        cursor.execute(f"SELECT SUM(lb_i2c), SUM(lb_c2i) FROM [{user_id}] WHERE strftime('%Y-%m', date) = ?", (current_month,))
        result = cursor.fetchone()
        if result:
            monthly_i2c = result[0] if result[0] else 0
            monthly_c2i = result[1] if result[1] else 0
            embed = discord.Embed(title=f"Monthly Transactions for {user if user else ctx.author.name}", color=discord.Color.purple())
            embed.add_field(name="INR 2 CRYPTO", value=f"{monthly_i2c}$", inline=False)
            embed.add_field(name="CRYPTO 2 INR", value=f"{monthly_c2i}$", inline=False)
            await ctx.send(embed=embed)
        else:
            await ctx.send("No Data Found.")
    except Exception as e:
        await ctx.send("No Data Found.")
    finally:
        conn.close()




@bot.command()
async def get(ctx, user: discord.Member = None):
    team_fusion_role = discord.utils.get(ctx.guild.roles, name="Team Fusion")
    if team_fusion_role not in ctx.author.roles:
        await ctx.send("You must have the 'Team Fusion' role to use this command.")
        return
    if not await whitelist_check(ctx):
        return
    user_id = f"user_{user.id if user else ctx.author.id}"

    conn = sqlite3.connect(data_db)
    cursor = conn.cursor()

    try:
        cursor.execute(f"SELECT SUM(i2c), SUM(c2i) FROM [{user_id}]")
        result = cursor.fetchone()
        if result:
            total_i2c = result[0] if result[0] else 0
            total_c2i = result[1] if result[1] else 0
            embed = discord.Embed(title=f"Total Transactions for {user if user else ctx.author.name} For Tax", color=discord.Color.blue())
            embed.add_field(name="INR 2 CRYPTO", value=f"{total_i2c}$", inline=False)
            embed.add_field(name="CRYPTO 2 INR", value=f"{total_c2i}$", inline=False)
            await ctx.send(embed=embed)
        else:
            await ctx.send("No Data Found.")
    except Exception as e:
        await ctx.send(f"No Data Found. {e}")
    finally:
        conn.close()



@bot.command(aliases=["pc"])
async def pending(ctx, user: discord.Member = None):
    team_fusion_role = discord.utils.get(ctx.guild.roles, name="Team Fusion")
    if team_fusion_role not in ctx.author.roles:
        await ctx.send("You must have the 'Team Fusion' role to use this command.")
        return
    if not await whitelist_check(ctx):
        return
    user_id = f"user_{user.id if user else ctx.author.id}"
    conn = sqlite3.connect(data_db)
    cursor = conn.cursor()
    try:
        cursor.execute(f"SELECT SUM(i2c), SUM(c2i), SUM(PENDING) FROM [{user_id}]")
        result = cursor.fetchone()
        if result:
            total_i2c = result[0] if result[0] else 0
            total_c2i = result[1] if result[1] else 0
            total_pending = result[2] if result[2] else 0
            lowy = min(total_i2c, total_c2i)
            pending_amt = (lowy / 4) / 91
            adjusted_pending_amt = max(0, pending_amt - total_pending)
            embed = discord.Embed(
                title=f"Pending Transactions for {user.name if user else ctx.author.name}",
                color=discord.Color.red()
            )
            embed.add_field(name="Total Pending Amount", value=f"{pending_amt:.2f}$", inline=False)
            embed.add_field(name="Tax Paid", value=f"{total_pending:.2f}$", inline=False)
            embed.add_field(name="Remaining Pending Amount", value=f"{adjusted_pending_amt:.2f}$", inline=False)
            await ctx.send(embed=embed)
        else:
            await ctx.send("No Data Found.")
    except Exception as e:
        await ctx.send(f"No Data Found.")
    finally:
        conn.close()


@bot.command(aliases=["tpc"])
async def totalpending(ctx):
    if not await whitelist_check(ctx):
        return
    if ctx.author.id not in mod_users:
        await ctx.send("You do not have permission to use this command.")
        return
    conn = sqlite3.connect(data_db)
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'user_%'")
        tables = cursor.fetchall()
        pending_users = []
        for table in tables:
            table_name = table[0]
            user_id = table_name.split("_", 1)[1]
            cursor.execute(f"SELECT SUM(i2c), SUM(c2i), SUM(PENDING) FROM [{table_name}]")
            result = cursor.fetchone()
            if result:
                total_i2c = result[0] if result[0] else 0
                total_c2i = result[1] if result[1] else 0
                total_pending = result[2] if result[2] else 0
                lowy = min(total_i2c, total_c2i)
                pending_amt = (lowy / 4) / 91
                adjusted_pending_amt = max(0, pending_amt - total_pending)
                if adjusted_pending_amt > 0:
                    user = await bot.fetch_user(int(user_id))
                    pending_users.append((user.name, adjusted_pending_amt))
        if pending_users:
            pages = [pending_users[i:i + 10] for i in range(0, len(pending_users), 10)]
            class PendingPaginator(discord.ui.View):
                def __init__(self, pages):
                    super().__init__(timeout=None)
                    self.pages = pages
                    self.current_page = 0
                async def update_page(self, interaction):
                    embed = discord.Embed(title="Total Pending Transactions", color=discord.Color.blue())
                    for user_name, pending_amt in self.pages[self.current_page]:
                        embed.add_field(name=user_name, value=f"Pending Amount: {pending_amt:.2f}$", inline=False)
                    embed.set_footer(text=f"Page {self.current_page + 1}/{len(self.pages)}")
                    await interaction.response.edit_message(embed=embed, view=self)
                @discord.ui.button(label="Previous", style=discord.ButtonStyle.primary, disabled=True)
                async def previous_page(self, interaction: discord.Interaction, button: discord.ui.Button):
                    if self.current_page > 0:
                        self.current_page -= 1
                        if self.current_page == 0:
                            button.disabled = True
                        self.children[1].disabled = False
                        await self.update_page(interaction)
                @discord.ui.button(label="Next", style=discord.ButtonStyle.primary)
                async def next_page(self, interaction: discord.Interaction, button: discord.ui.Button):
                    if self.current_page < len(self.pages) - 1:
                        self.current_page += 1
                        if self.current_page == len(self.pages) - 1:
                            button.disabled = True
                        self.children[0].disabled = False
                        await self.update_page(interaction)
            view = PendingPaginator(pages)
            embed = discord.Embed(title="Total Pending Transactions", color=discord.Color.blue())
            for user_name, pending_amt in pages[0]:
                embed.add_field(name=user_name, value=f"Pending Amount: {pending_amt:.2f}$", inline=False)
            embed.set_footer(text=f"Page 1/{len(pages)}")
            await ctx.send(embed=embed, view=view)
        else:
            await ctx.send("No users with pending transactions found.")
    except Exception as e:
        await ctx.send(f"An error occurred while fetching total pending transactions: {e}")
    finally:
        conn.close()

@bot.command()
async def forceadd(ctx, user: discord.Member, amount: float, trans_type: str):
    if not await whitelist_check(ctx):
        return

    if ctx.author.id not in admin_users:
        await ctx.send("You do not have permission to use this command.")
        return

    if trans_type.lower() not in ["i2c", "c2i"]:
        await ctx.send("Invalid transaction type. Use 'i2c' or 'c2i'.")
        return

    if amount <= 0:
        await ctx.send("Please enter a valid amount greater than 0.")
        return

    user_id = f"user_{user.id}"
    conn = sqlite3.connect(data_db)
    cursor = conn.cursor()

    try:
        cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name = ?", (user_id,))
        if not cursor.fetchone():
            await ctx.send(f"No data found for {user.name}.")
            return

        trans_type = trans_type.upper()
        lb_column = f"lb_{trans_type.lower()}"

        cursor.execute(
            f"UPDATE [{user_id}] "
            f"SET {trans_type} = {trans_type} + ?, {lb_column} = {lb_column} + ? "
            f"WHERE date = (SELECT MAX(date) FROM [{user_id}])",
            (amount, amount)
        )

        conn.commit()

        await ctx.send(f"Successfully added {amount:.2f}$ to {trans_type} for {user.name}.")
    except Exception as e:
        await ctx.send(f"An error occurred while adding the amount: {e}")
    finally:
        conn.close()

@bot.command()
async def transfer(ctx, from_user: discord.Member, to_user: discord.Member):
    if not await whitelist_check(ctx):
        return

    if ctx.author.id not in admin_users:
        await ctx.send("You do not have permission to use this command.")
        return

    from_user_id = f"user_{from_user.id}"
    to_user_id = f"user_{to_user.id}"

    conn = sqlite3.connect(data_db)
    cursor = conn.cursor()

    try:
        cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name = ?", (from_user_id,))
        if not cursor.fetchone():
            await ctx.send(f"No data found for {from_user.name}.")
            return

        cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name = ?", (to_user_id,))
        if not cursor.fetchone():
            await ctx.send(f"No data found for {to_user.name}. Creating new table for the target user.")

            cursor.execute(f"CREATE TABLE [{to_user_id}] AS SELECT * FROM [{from_user_id}] WHERE 1=0")
            conn.commit()

        cursor.execute(f"SELECT * FROM [{from_user_id}]")
        from_user_data = cursor.fetchall()

        cursor.execute(f"PRAGMA table_info([{from_user_id}])")
        columns = [col[1] for col in cursor.fetchall()]

        placeholders = ", ".join(["?" for _ in columns])
        column_names = ", ".join(columns)
        for row in from_user_data:
            cursor.execute(
                f"INSERT INTO [{to_user_id}] ({column_names}) VALUES ({placeholders})", row
            )

        cursor.execute(f"DELETE FROM [{from_user_id}]")

        conn.commit()

        await ctx.send(f"Successfully transferred all data from {from_user.name} to {to_user.name}.")
    except Exception as e:
        await ctx.send(f"An error occurred while transferring data: {e}")
    finally:
        conn.close()

@bot.command(aliases=["tci"])
async def totalcharges(ctx):
    if not await whitelist_check(ctx):
        return

    if ctx.author.id not in admin_users:
        await ctx.send("You do not have permission to use this command.")
        return

    conn = sqlite3.connect(data_db)
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'user_%'")
        tables = cursor.fetchall()

        total_pending_sum = 0
        total_pending_charge = 0

        for table in tables:
            table_name = table[0]
            cursor.execute(f"SELECT SUM(i2c), SUM(c2i), SUM(PENDING) FROM [{table_name}]")
            result = cursor.fetchone()
            if result:
                i2c_sum = result[0] if result[0] else 0
                c2i_sum = result[1] if result[1] else 0
                pending_sum = result[2] if result[2] else 0

                total_pending_sum += pending_sum

                lowy = min(i2c_sum, c2i_sum)
                pending_charge = max(0, (lowy / 4) / 91 - pending_sum)
                total_pending_charge += pending_charge

        embed = discord.Embed(title="Total Charges Summary", color=discord.Color.green())
        embed.add_field(name="Total Charge Paid", value=f"{total_pending_sum:.2f}$", inline=False)
        embed.add_field(name="Total Pending Charge", value=f"{total_pending_charge:.2f}$", inline=False)

        await ctx.send(embed=embed)

    except Exception as e:
        await ctx.send(f"An error occurred while fetching total charges: {e}")
    finally:
        conn.close()



@bot.command(aliases=["pd"])
async def paid(ctx, user: discord.Member = None, amount: float = 0):
    if not await whitelist_check(ctx):
        return
    if ctx.author.id not in admin_users:
        await ctx.send("You do not have permission to use this command.")
        return
    user_id = f"user_{user.id if user else ctx.author.id}"

    conn = sqlite3.connect(data_db)
    cursor = conn.cursor()

    try:
        cursor.execute(f"SELECT date, PENDING FROM [{user_id}] ORDER BY date")
        records = cursor.fetchall()
        if not records:
            await ctx.send("No Data Found.")
            return
        
        remaining_amount = amount
        for record in records:
            if remaining_amount <= 0:
                break
            date, pending = record
            cursor.execute(f"UPDATE [{user_id}] SET PENDING = PENDING + ? WHERE date = ?", (remaining_amount, date))
            remaining_amount = 0
        
        conn.commit()
        await ctx.send(f"Tax Amount {amount}$ has been paid by {user.name if user else ctx.author.name}.")
    except Exception as e:
        await ctx.send(f"No Data Found.")
    finally:
        conn.close()




@bot.command(aliases=["tr"])
async def taxreminder(ctx):
    if not await whitelist_check(ctx):
        return

    if ctx.author.id not in mod_users:
        await ctx.send("You do not have permission to use this command.")
        return

    conn = sqlite3.connect(data_db)
    cursor = conn.cursor()
    successful_users = []

    try:
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()

        for table in tables:
            table_name = table[0]

            if not table_name.startswith("user_"):
                continue

            user_id = table_name[5:]

            try:
                cursor.execute(f"SELECT SUM(i2c), SUM(c2i), SUM(PENDING) FROM [{table_name}]")
                result = cursor.fetchone()

                if result:
                    total_i2c = result[0] if result[0] else 0
                    total_c2i = result[1] if result[1] else 0
                    total_pending = result[2] if result[2] else 0

                    lowy = min(total_i2c, total_c2i)
                    pending_amt = (lowy / 4) / 91

                    adjusted_pending_amt = max(0, pending_amt - total_pending)

                    if adjusted_pending_amt > 0:
                        user = await bot.fetch_user(int(user_id))
                        embed = discord.Embed(
                            title="Tax Payment Reminder",
                            description=f"Hello {user.name}, your pending tax amount is **{adjusted_pending_amt:.2f}$**. Please make the payment at your earliest convenience.",
                            color=discord.Color.red(),
                        )
                        embed.set_footer(text="Thank you for your prompt attention to this matter.")

                        view = discord.ui.View()
                        button = discord.ui.Button(label="Pay Now", url="https://discord.gg/hNmrGRJJ8T", style=discord.ButtonStyle.link)
                        view.add_item(button)

                        await user.send(embed=embed, view=view)
                        successful_users.append(user.name)
            except discord.Forbidden:
                print(f"Could not send DM to {user_id}.")
            except ValueError:
                print(f"Invalid user ID: {user_id}.")

        if successful_users:
            await ctx.send(f"Successfully sent a tax notice to users: {', '.join(successful_users)}")
        else:
            await ctx.send("No tax notices were sent.")
    except Exception as e:
        await ctx.send(f"An error occurred while sending reminders: {e}")
    finally:
        conn.close()


@bot.command(aliases=["truser"])
async def taxreminder_user(ctx, user: discord.User = None):
    if not await whitelist_check(ctx):
        return

    if ctx.author.id not in mod_users:
        await ctx.send("You do not have permission to use this command.")
        return

    if not user:
        await ctx.send("Please mention a user or provide their ID.")
        return

    conn = sqlite3.connect(data_db)
    cursor = conn.cursor()

    try:
        table_name = f"user_{user.id}"

        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table_name,))
        if not cursor.fetchone():
            await ctx.send(f"No data found for user {user.name}.")
            return

        cursor.execute(f"SELECT SUM(i2c), SUM(c2i), SUM(PENDING) FROM [{table_name}]")
        result = cursor.fetchone()

        if result:
            total_i2c = result[0] if result[0] else 0
            total_c2i = result[1] if result[1] else 0
            total_pending = result[2] if result[2] else 0

            lowy = min(total_i2c, total_c2i)
            pending_amt = (lowy / 4) / 91

            adjusted_pending_amt = max(0, pending_amt - total_pending)

            if adjusted_pending_amt > 0:
                embed = discord.Embed(
                    title="Tax Payment Reminder",
                    description=f"Hello {user.name}, your pending tax amount is **{adjusted_pending_amt:.2f}$**. Please make the payment at your earliest convenience.",
                    color=discord.Color.red(),
                )
                embed.set_footer(text="Thank you for your prompt attention to this matter.")

                view = discord.ui.View()
                button = discord.ui.Button(label="Pay Now", url="https://discord.gg/hNmrGRJJ8T", style=discord.ButtonStyle.link)
                view.add_item(button)

                try:
                    await user.send(embed=embed, view=view)
                    await ctx.send(f"Successfully sent a tax notice to {user.name}.")
                except discord.Forbidden:
                    await ctx.send(f"Could not send a DM to {user.name}. They may have DMs disabled.")
            else:
                await ctx.send(f"{user.name} has no pending tax amount.")
        else:
            await ctx.send(f"No data found for user {user.name}.")

    except Exception as e:
        await ctx.send(f"An error occurred while processing the request: {e}")
    finally:
        conn.close()


@bot.command(aliases=["lbe"])
async def leaderboard(ctx):
    team_fusion_role = discord.utils.get(ctx.guild.roles, name="Team Fusion")
    if team_fusion_role not in ctx.author.roles:
        await ctx.send("You must have the 'Team Fusion' role to use this command.")
        return
    if not await whitelist_check(ctx):
        return

    conn = sqlite3.connect(data_db)
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()

        leaderboard_data = []

        for table in tables:
            table_name = table[0]

            if not table_name.startswith("user_"):
                continue

            user_id = table_name[5:]

            try:
                cursor.execute(f"SELECT SUM(lb_i2c), SUM(lb_c2i) FROM [{table_name}]")
                result = cursor.fetchone()

                if result:
                    total_lb_i2c = result[0] if result[0] else 0
                    total_lb_c2i = result[1] if result[1] else 0

                    if total_lb_i2c > 0 or total_lb_c2i > 0:
                        user = await bot.fetch_user(int(user_id))
                        leaderboard_data.append((user.name, total_lb_i2c, total_lb_c2i))
            except Exception as e:
                print(f"Error processing table {table_name}: {e}")

        leaderboard_data.sort(key=lambda x: x[1] + x[2], reverse=True)
        pages = [leaderboard_data[i:i + 10] for i in range(0, len(leaderboard_data), 10)]

        class LeaderboardView(discord.ui.View):
            def __init__(self, pages):
                super().__init__(timeout=None)
                self.pages = pages
                self.current_page = 0

            async def update_page(self, interaction):
                embed = discord.Embed(
                    title="INR Exchange Leaderboard",
                    description=f"Page {self.current_page + 1}/{len(self.pages)}",
                    color=discord.Color.gold(),
                )
                for idx, (user_name, lb_i2c, lb_c2i) in enumerate(self.pages[self.current_page], start=1 + self.current_page * 10):
                    embed.add_field(name=f"{idx}. {user_name}", value=f"I2C: {lb_i2c:.2f}$, C2I: {lb_c2i:.2f}$", inline=False)
                await interaction.response.edit_message(embed=embed, view=self)

            @discord.ui.button(label="Previous", style=discord.ButtonStyle.primary, disabled=True)
            async def previous_page(self, interaction: discord.Interaction, button: discord.ui.Button):
                if self.current_page > 0:
                    self.current_page -= 1
                    button.disabled = self.current_page == 0
                    self.children[1].disabled = False
                    await self.update_page(interaction)

            @discord.ui.button(label="Next", style=discord.ButtonStyle.primary)
            async def next_page(self, interaction: discord.Interaction, button: discord.ui.Button):
                if self.current_page < len(self.pages) - 1:
                    self.current_page += 1
                    button.disabled = self.current_page == len(self.pages) - 1
                    self.children[0].disabled = False
                    await self.update_page(interaction)

        if pages:
            view = LeaderboardView(pages)
            embed = discord.Embed(
                title="Leaderboard",
                description=f"Page 1/{len(pages)}",
                color=discord.Color.gold(),
            )
            for idx, (user_name, lb_i2c, lb_c2i) in enumerate(pages[0], start=1):
                embed.add_field(name=f"{idx}. {user_name}", value=f"I2C: {lb_i2c:.2f}$, C2I: {lb_c2i:.2f}$", inline=False)
            await ctx.send(embed=embed, view=view)
        else:
            await ctx.send("No data available for the leaderboard.")
    except Exception as e:
        await ctx.send(f"An error occurred while fetching the leaderboard: {e}")
    finally:
        conn.close()


@bot.command(aliases=["de"])
async def dailyexchanged(ctx):
    team_fusion_role = discord.utils.get(ctx.guild.roles, name="Team Fusion")
    if team_fusion_role not in ctx.author.roles:
        await ctx.send("You must have the 'Team Fusion' role to use this command.")
        return
    if not await whitelist_check(ctx):
        return
    today_date = datetime.now().strftime("%Y-%m-%d")
    date_filter = f"date = '{today_date}'"

    conn = sqlite3.connect(data_db)
    cursor = conn.cursor()
    try:
        total_i2c, total_c2i = await fetch_total_exchange_data(cursor, date_filter)
        embed = discord.Embed(title="Today's Exchange Data", color=discord.Color.blue())
        embed.add_field(name="Total INR 2 CRYPTO", value=f"{total_i2c:.2f}$", inline=False)
        embed.add_field(name="Total CRYPTO 2 INR", value=f"{total_c2i:.2f}$", inline=False)
        await ctx.send(embed=embed)
    except Exception as e:
        await ctx.send("An error occurred while fetching today's exchange data.")
    finally:
        conn.close()
@bot.command()
async def yesterdayexchanged(ctx):
    team_fusion_role = discord.utils.get(ctx.guild.roles, name="Team Fusion")
    if team_fusion_role not in ctx.author.roles:
        await ctx.send("You must have the 'Team Fusion' role to use this command.")
        return
    if not await whitelist_check(ctx):
        return
    yesterday_date = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    date_filter = f"date = '{yesterday_date}'"

    conn = sqlite3.connect(data_db)
    cursor = conn.cursor()
    try:
        total_i2c, total_c2i = await fetch_total_exchange_data(cursor, date_filter)
        embed = discord.Embed(title="Yesterday's Exchange Data", color=discord.Color.orange())
        embed.add_field(name="Total INR 2 CRYPTO", value=f"{total_i2c:.2f}$", inline=False)
        embed.add_field(name="Total CRYPTO 2 INR", value=f"{total_c2i:.2f}$", inline=False)
        await ctx.send(embed=embed)
    except Exception as e:
        await ctx.send("An error occurred while fetching yesterday's exchange data.")
    finally:
        conn.close()
@bot.command(aliases=["me"])
async def monthlyexchanged(ctx):
    team_fusion_role = discord.utils.get(ctx.guild.roles, name="Team Fusion")
    if team_fusion_role not in ctx.author.roles:
        await ctx.send("You must have the 'Team Fusion' role to use this command.")
        return
    if not await whitelist_check(ctx):
        return
    current_month = datetime.now().strftime("%Y-%m")
    date_filter = f"strftime('%Y-%m', date) = '{current_month}'"

    conn = sqlite3.connect(data_db)
    cursor = conn.cursor()
    try:
        total_i2c, total_c2i = await fetch_total_exchange_data(cursor, date_filter)
        embed = discord.Embed(title="This Month's Exchange Data", color=discord.Color.green())
        embed.add_field(name="Total INR 2 CRYPTO", value=f"{total_i2c:.2f}$", inline=False)
        embed.add_field(name="Total CRYPTO 2 INR", value=f"{total_c2i:.2f}$", inline=False)
        await ctx.send(embed=embed)
    except Exception as e:
        await ctx.send("An error occurred while fetching this month's exchange data.")
    finally:
        conn.close()
@bot.command(aliases=["te"])
async def totalexchanged(ctx):
    team_fusion_role = discord.utils.get(ctx.guild.roles, name="Team Fusion")
    if team_fusion_role not in ctx.author.roles:
        await ctx.send("You must have the 'Team Fusion' role to use this command.")
        return
    if not await whitelist_check(ctx):
        return
    conn = sqlite3.connect(data_db)
    cursor = conn.cursor()
    try:
        total_i2c, total_c2i = await fetch_total_exchange_data(cursor)
        embed = discord.Embed(title="Total Exchange Data", color=discord.Color.purple())
        embed.add_field(name="Total INR 2 CRYPTO", value=f"{total_i2c:.2f}$", inline=False)
        embed.add_field(name="Total CRYPTO 2 INR", value=f"{total_c2i:.2f}$", inline=False)
        await ctx.send(embed=embed)
    except Exception as e:
        await ctx.send("An error occurred while fetching total exchange data.")
    finally:
        conn.close()

@bot.command()
async def rem(ctx, user: discord.Member, amount: float, trans_type: str):
    if not await whitelist_check(ctx):
        return

    if ctx.author.id not in admin_users:
        await ctx.send("You do not have permission to use this command.")
        return

    if trans_type.lower() not in ["i2c", "c2i"]:
        await ctx.send("Invalid transaction type. Use 'i2c' or 'c2i'.")
        return

    user_id = f"user_{user.id}"

    lb_column = f"lb_{trans_type.lower()}"

    conn = sqlite3.connect(data_db)
    cursor = conn.cursor()

    try:
        cursor.execute(f"SELECT date, {trans_type}, {lb_column} FROM [{user_id}] ORDER BY date")
        records = cursor.fetchall()

        if not records:
            await ctx.send("No Data Found.")
            return

        remaining_amount = amount

        for record in records:
            date, current_amount, current_lb_amount = record
            if remaining_amount <= 0:
                break

            if current_amount > 0:
                deduct_amount = min(remaining_amount, current_amount)

                cursor.execute(
                    f"UPDATE [{user_id}] SET {trans_type} = {trans_type} - ? WHERE date = ?",
                    (deduct_amount, date)
                )

                if current_lb_amount > 0:
                    deduct_lb_amount = min(deduct_amount, current_lb_amount)
                    cursor.execute(
                        f"UPDATE [{user_id}] SET {lb_column} = {lb_column} - ? WHERE date = ?",
                        (deduct_lb_amount, date)
                    )

                remaining_amount -= deduct_amount

        if remaining_amount > 0:
            await ctx.send(f"Could not deduct the full amount. Remaining: {remaining_amount}$.")
        else:
            await ctx.send(f"Successfully deducted {amount}$ from {trans_type} and {lb_column} for {user.name}.")

        conn.commit()
    except Exception as e:
        await ctx.send(f"An error occurred: {e}")
    finally:
        conn.close()
@bot.command()
async def removepending(ctx, user: discord.Member, amount: float):
    if ctx.author.id not in admin_users:
        await ctx.send("You do not have permission to use this command.")
        return

    if not await whitelist_check(ctx):
        return

    if amount <= 0:
        await ctx.send("Please enter a valid amount greater than 0.")
        return

    user_id = f"user_{user.id}"
    conn = sqlite3.connect(data_db)
    cursor = conn.cursor()

    try:
        cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name = ?", (user_id,))
        if not cursor.fetchone():
            await ctx.send(f"No data found for {user.name}.")
            return

        cursor.execute(f"SELECT SUM(PENDING) FROM [{user_id}]")
        total_pending = cursor.fetchone()[0] or 0

        if total_pending <= 0:
            await ctx.send(f"{user.name} has no pending amount.")
            return

        cursor.execute(f"SELECT date, PENDING FROM [{user_id}] WHERE PENDING > 0 ORDER BY date")
        records = cursor.fetchall()

        for record in records:
            date, pending = record
            if amount <= 0:
                break

            deduct_amount = min(amount, pending)
            cursor.execute(f"UPDATE [{user_id}] SET PENDING = PENDING - ? WHERE date = ?", (deduct_amount, date))
            amount -= deduct_amount

        conn.commit()

        remaining_amount = max(0, total_pending - amount)
        await ctx.send(
            f"Removed {total_pending - remaining_amount:.2f}$ from {user.name}'s pending tax. Remaining pending: {remaining_amount:.2f}$."
        )
    except Exception as e:
        await ctx.send(f"An error occurred while subtracting pending amount: {e}")
    finally:
        conn.close()


async def jish():
    await bot.load_extension("jishaku")

async def load_cogs():
    extensions = [
        "cogs.warn",
        "cogs.payment"
    ]
    for ext in extensions:
        await bot.load_extension(ext)


async def main():
    await jish()
    await load_cogs()
    await bot.start("")

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
