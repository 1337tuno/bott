import os
import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
TARGET_CHANNEL_ID = int(os.getenv("TARGET_CHANNEL_ID"))

# Allowed role IDs (users must have at least one of these)
ALLOWED_ROLE_IDS = [1484611926137901116, 1484612004047229028]

intents = discord.Intents.default()

class PrimeEatsBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)
        self.synced = False

    async def on_ready(self):
        await self.wait_until_ready()
        if not self.synced:
            await self.tree.sync()
            self.synced = True
        print(f"Logged in as {self.user} (ID: {self.user.id})")
        print("------")

bot = PrimeEatsBot()

# ------------------------------------------------------------
# Helper: Check if user has any allowed role
# ------------------------------------------------------------
def has_allowed_role(member: discord.Member) -> bool:
    """Return True if the member has at least one allowed role."""
    return any(role.id in ALLOWED_ROLE_IDS for role in member.roles)

# ------------------------------------------------------------
# Slash command: /order
# ------------------------------------------------------------
@bot.tree.command(name="order", description="Place a new order with Prime Eats")
@app_commands.describe(notes="Additional details (e.g., special requests)")
async def order(interaction: discord.Interaction, notes: str = None):
    """Handles the /order command and sends notification to the target channel."""

    # Check if the command is used in a server (guild) and if the user has the required roles
    if interaction.guild is None:
        await interaction.response.send_message(
            "❌ This command can only be used in a server where roles apply.",
            ephemeral=True
        )
        return

    member = interaction.user  # This is a Member object in guild context
    if not has_allowed_role(member):
        await interaction.response.send_message(
            "❌ You do not have permission to use this command. You need one of the allowed roles.",
            ephemeral=True
        )
        return

    # Get the target channel
    target_channel = bot.get_channel(TARGET_CHANNEL_ID)
    if not target_channel:
        await interaction.response.send_message(
            "❌ Order channel not found. Please check the channel ID.",
            ephemeral=True
        )
        return

    # Build the embed without "Item" and "Ordered by" fields
    embed = discord.Embed(
        title="🛒 New Order Placed",
        description="A new order was placed with **Prime Eats**.",
        color=discord.Color.green()
    )
    if notes:
        embed.add_field(name="Notes", value=notes, inline=False)

    # Send to the target channel
    try:
        await target_channel.send(embed=embed)
    except discord.Forbidden:
        await interaction.response.send_message(
            "❌ I don't have permission to send messages in the order channel.",
            ephemeral=True
        )
        return
    except discord.HTTPException as e:
        await interaction.response.send_message(
            f"❌ Failed to send order: {e}",
            ephemeral=True
        )
        return

    await interaction.response.send_message(
        "✅ Your order has been placed! A notification has been sent to the staff channel.",
        ephemeral=True
    )

# ------------------------------------------------------------
# Run the bot
# ------------------------------------------------------------
if __name__ == "__main__":
    bot.run(TOKEN)