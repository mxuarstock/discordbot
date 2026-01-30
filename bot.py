import discord
from discord.ext import commands

# ================= CONFIG =================
TOKEN = "MTQ2NjU0NTExOTAxNTczNTU3Mw.GVsSSr.m3jfDXHJG4gT3QJmTMf-rAVbsUUvaQJLWgX4Ow"

TICKET_CATEGORY_NAME = "🛍️ Cashout & Purchase"

STAFF_ROLE_NAME = "support-stock"

# ================= INTENTS =================
intents = discord.Intents.default()
intents.guilds = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

# ================= READY =================
@bot.event
async def on_ready():
    bot.add_view(TicketView())
    bot.add_view(CloseView())
    print(f"✅ Logged in as {bot.user}")

# ================= MODAL =================
class PurchaseModal(discord.ui.Modal):
    def __init__(self, category):
        super().__init__(title=f"{category} Ticket")
        self.category = category

        self.items = discord.ui.TextInput(
            label="What are you buying or selling?",
            placeholder="Items / amount"
        )
        self.trade_type = discord.ui.TextInput(
            label="Buying or Selling?"
        )
        self.payment = discord.ui.TextInput(
            label="Payment Method",
            placeholder="CashApp, PayPal, Crypto, etc."
        )
        self.roblox = discord.ui.TextInput(
            label="Roblox Username"
        )

        self.add_item(self.items)
        self.add_item(self.trade_type)
        self.add_item(self.payment)
        self.add_item(self.roblox)

    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)

        print("📝 Modal submitted")

        data = {
            "Items": self.items.value,
            "Type": self.trade_type.value,
            "Payment": self.payment.value,
            "Roblox Username": self.roblox.value
        }

        await create_ticket(interaction, self.category, data)

# ================= DROPDOWN =================
class TicketSelect(discord.ui.Select):
    def __init__(self):
        super().__init__(
            placeholder="Select a category",
            custom_id="ticket_dropdown",
            options=[
                discord.SelectOption(label="Limiteds", emoji="💎"),
                discord.SelectOption(label="Steal a Brainrot", emoji="🧠"),
                discord.SelectOption(label="Blade Ball", emoji="🏀"),
                discord.SelectOption(label="MM2", emoji="🔪"),
                discord.SelectOption(label="PS99", emoji="🌱"),
                discord.SelectOption(label="Robux Stock", emoji="🪙"),
                discord.SelectOption(label="Exchanges", emoji="🔁"),
            ]
        )

    async def callback(self, interaction: discord.Interaction):
        await interaction.response.send_modal(
            PurchaseModal(self.values[0])
        )

# ================= VIEWS =================
class TicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(TicketSelect())

class CloseView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(
        label="🔒 Close Ticket",
        style=discord.ButtonStyle.danger,
        custom_id="close_ticket_button"
    )
    async def close_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        staff_role = discord.utils.get(interaction.guild.roles, name=STAFF_ROLE_NAME)

        if not staff_role or staff_role not in interaction.user.roles:
            await interaction.response.send_message(
                "❌ Only staff can close tickets.",
                ephemeral=True
            )
            return

        await interaction.response.send_message("🔒 Closing ticket...", ephemeral=True)
        await interaction.channel.delete()

# ================= TICKET CREATION =================
async def create_ticket(interaction, category_name, data):
    guild = interaction.guild
    user = interaction.user

    # Duplicate protection
    existing = discord.utils.get(guild.text_channels, name=f"ticket-{user.id}")
    if existing:
        await interaction.followup.send(
            f"❌ You already have an open ticket: {existing.mention}",
            ephemeral=True
        )
        return

    category = discord.utils.get(guild.categories, name=TICKET_CATEGORY_NAME)
    staff_role = discord.utils.get(guild.roles, name=STAFF_ROLE_NAME)

    overwrites = {
        guild.default_role: discord.PermissionOverwrite(view_channel=False),
        user: discord.PermissionOverwrite(view_channel=True, send_messages=True)
    }

    if staff_role:
        overwrites[staff_role] = discord.PermissionOverwrite(view_channel=True)

    try:
        channel = await guild.create_text_channel(
            name=f"ticket-{user.id}",
            category=category,
            overwrites=overwrites
        )
    except Exception as e:
        print(f"❌ CHANNEL CREATE FAILED: {e}")
        await interaction.followup.send(
            "❌ I couldn't create your ticket. Please contact staff.",
            ephemeral=True
        )
        return

    embed = discord.Embed(
        title=f"{category_name} Ticket",
        color=discord.Color.dark_grey()
    )

    for key, value in data.items():
        embed.add_field(name=key, value=value, inline=False)

    await channel.send(
        content=user.mention,
        embed=embed,
        view=CloseView()
    )

    await interaction.followup.send(
        f"✅ Ticket created: {channel.mention}",
        ephemeral=True
    )

# ================= SETUP COMMAND =================
@bot.command()
@commands.has_permissions(administrator=True)
async def setup_purchase(ctx):
    embed = discord.Embed(
        title="🎫 Make a Purchase",
        description="Choose a category below to open a ticket.",
        color=discord.Color.dark_grey()
    )

    await ctx.send(embed=embed, view=TicketView())

# ================= RUN =================
bot.run(TOKEN)

