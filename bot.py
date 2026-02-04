import os
import discord
from discord.ext import commands
from discord import app_commands
from discord.utils import utcnow

# ========= الإعدادات =========
SUGGESTIONS_CHANNEL_ID = 1429240482583678998  # ايدي روم الاقتراحات
ADMIN_ROLE_ID = 1466102368356798801          # ايدي رتبة الادارة
BOT_PREFIX = "!"
# =============================

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix=BOT_PREFIX, intents=intents)

class SuggestionView(discord.ui.View):
    def __init__(self, author_id: int):
        super().__init__(timeout=None)
        self.author_id = author_id
        self.up = 0
        self.down = 0

    def is_admin(self, interaction: discord.Interaction) -> bool:
        if not interaction.user or not interaction.guild:
            return False
        role = interaction.guild.get_role(ADMIN_ROLE_ID)
        return role in interaction.user.roles if role else False

    @discord.ui.button(label="👍 Agree", style=discord.ButtonStyle.success)
    async def agree(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.up += 1
        embed = interaction.message.embeds[0]
        embed.set_field_at(0, name="Votes", value=f"👍 {self.up} | 👎 {self.down}", inline=False)
        await interaction.message.edit(embed=embed, view=self)
        await interaction.response.defer()

    @discord.ui.button(label="👎 Disagree", style=discord.ButtonStyle.danger)
    async def disagree(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.down += 1
        embed = interaction.message.embeds[0]
        embed.set_field_at(0, name="Votes", value=f"👍 {self.up} | 👎 {self.down}", inline=False)
        await interaction.message.edit(embed=embed, view=self)
        await interaction.response.defer()

    @discord.ui.button(label="✅ Accept", style=discord.ButtonStyle.primary)
    async def accept(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not self.is_admin(interaction):
            return await interaction.response.send_message("❌ This button is for admins only.", ephemeral=True)

        embed = interaction.message.embeds[0]
        embed.color = 0x57F287
        embed.add_field(name="Status", value="✅ Accepted by الإدارة", inline=False)
        await interaction.message.edit(embed=embed, view=None)
        await interaction.response.send_message("✅ تم قبول الاقتراح.", ephemeral=True)

    @discord.ui.button(label="❌ Reject", style=discord.ButtonStyle.secondary)
    async def reject(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not self.is_admin(interaction):
            return await interaction.response.send_message("❌ This button is for admins only.", ephemeral=True)

        embed = interaction.message.embeds[0]
        embed.color = 0xED4245
        embed.add_field(name="Status", value="❌ Rejected by الإدارة", inline=False)
        await interaction.message.edit(embed=embed, view=None)
        await interaction.response.send_message("❌ تم رفض الاقتراح.", ephemeral=True)

@bot.event
async def on_ready():
    print(f"Bot is online | Logged in as {bot.user}")

@bot.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return

    if message.channel.id != SUGGESTIONS_CHANNEL_ID:
        return

    content = message.content.strip()
    if not content:
        return

    # احذف رسالة العضو
    try:
        await message.delete()
    except:
        pass

    # أنشئ الإمبد
    embed = discord.Embed(
        title="💡 New Suggestion",
        description=content,
        color=0xFFC513,
        timestamp=utcnow()
    )
    embed.set_footer(text=f"Suggested by: {message.author} | ID: {message.author.id}")
    embed.add_field(name="Votes", value="👍 0 | 👎 0", inline=False)

    view = SuggestionView(author_id=message.author.id)
    await message.channel.send(embed=embed, view=view)

# ===== تشغيل البوت =====
TOKEN = os.getenv("DISCORD_TOKEN")
if not TOKEN:
    raise RuntimeError("DISCORD_TOKEN is not set! Add it in Railway Variables.")
bot.run(TOKEN)
