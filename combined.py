import discord
from discord.ext import commands

# -----------------------------
# CONFIGURATION
# -----------------------------
TOKEN = "MTQzOTYyOTczNTEyOTc4MDM0NQ.GE367Q.LGP79MoV4SnCDu_t-frVnLeElIt-BL46mynlF4"  # Replace with your bot token
GUILD_ID = 1374859097026854983  # Your server ID

FTO_ROLE_ID = 1374859897300193320        # Role allowed to run /training
PING_ROLE_ID = 1374859898889834546       # Role to ping for training

PATIENT_CHANNEL_ID = 1379678281485254726  # Channel lock for /patient
# -----------------------------

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)


# ============================================================
#  /training modal
# ============================================================
class TrainingModal(discord.ui.Modal, title="📣 Training Session"):
    time = discord.ui.TextInput(label="🕒 Time of Training", placeholder="7:00 PM EST")
    date = discord.ui.TextInput(label="📅 Date of Training", placeholder="05/28/25")
    location = discord.ui.TextInput(label="📍 Location", placeholder="Pillbox")
    requirements = discord.ui.TextInput(label="📘 Requirements", placeholder="Radio, Uniform, etc.")

    async def on_submit(self, interaction: discord.Interaction):
        # Permission check
        if FTO_ROLE_ID not in [role.id for role in interaction.user.roles]:
            await interaction.response.send_message(
                "❌ You do not have permission to submit a training.",
                ephemeral=True
            )
            return

        embed = discord.Embed(
            title="📣 Department Training",
            description="Mandatory training session. Mark your attendance below.",
            color=discord.Color.red()
        )
        embed.add_field(name="🕒 Time", value=self.time.value, inline=False)
        embed.add_field(name="📅 Date", value=self.date.value, inline=False)
        embed.add_field(name="📍 Location", value=self.location.value, inline=False)
        embed.add_field(name="📘 Requirements", value=self.requirements.value, inline=False)
        embed.add_field(
            name="🔗 Notes",
            value="Failure to attend may result in disciplinary action unless excused.",
            inline=False
        )
        embed.set_footer(text="Texas State EMS & Fire | Stay sharp, stay ready.")
        embed.timestamp = discord.utils.utcnow()

        role_mention = f"<@&{PING_ROLE_ID}>"

        message = await interaction.response.send_message(
            content=f"🚨 {role_mention} — Training Notice 🚨",
            embed=embed,
            allowed_mentions=discord.AllowedMentions(roles=True)
        )

        msg = await interaction.original_response()
        await msg.add_reaction("✅")
        await msg.add_reaction("❌")


@bot.tree.command(name="training", description="Start a new training session")
async def training(interaction: discord.Interaction):
    await interaction.response.send_modal(TrainingModal())


# ============================================================
#  /patient modal
# ============================================================
class PatientModal(discord.ui.Modal, title="📝 Patient Report"):
    location = discord.ui.TextInput(label="📍 Location of Pickup", placeholder="Strawberry Avenue")
    name = discord.ui.TextInput(label="👤 Patient Name", placeholder="John Doe")
    age = discord.ui.TextInput(label="🧬 Age / Gender", placeholder="32 / Male", required=False)
    incident = discord.ui.TextInput(label="📋 Nature of Incident & Injuries", style=discord.TextStyle.paragraph)
    treatment = discord.ui.TextInput(
        label="🩺 Treatment Given",
        placeholder="Morphine, Aspirin, Nitroglycerin",
        style=discord.TextStyle.paragraph,
        required=False
    )

    async def on_submit(self, interaction: discord.Interaction):
        embed = discord.Embed(
            title="📝 New Patient Report",
            color=0x3498db
        )
        embed.add_field(name="📍 Location", value=self.location.value, inline=False)
        embed.add_field(name="👤 Name", value=self.name.value, inline=False)
        embed.add_field(name="🧬 Age / Gender", value=self.age.value or "Not provided", inline=False)
        embed.add_field(name="📋 Incident & Injuries", value=self.incident.value, inline=False)
        embed.add_field(name="🩺 Treatment", value=self.treatment.value or "None provided", inline=False)

        await interaction.response.send_message(embed=embed)


@bot.tree.command(name="patient", description="Log a new patient report form")
async def patient(interaction: discord.Interaction):
    # CHANNEL LOCK CHECK
    if interaction.channel_id != PATIENT_CHANNEL_ID:
        await interaction.response.send_message(
            f"❌ This command can **only** be used in <#{PATIENT_CHANNEL_ID}>.",
            ephemeral=True
        )
        return

    await interaction.response.send_modal(PatientModal())


# ============================================================
#  ON_READY + SYNC
# ============================================================
@bot.event
async def on_ready():
    guild = discord.Object(id=GUILD_ID)

    try:
        synced = await bot.tree.sync(guild=guild)
        print(f"🔧 Synced {len(synced)} commands to guild {GUILD_ID}")
    except Exception as e:
        print(f"❌ Guild Sync Error: {e}")

    print(f"🤖 Logged in as {bot.user} (ID: {bot.user.id})")

    activity = discord.Activity(
        type=discord.ActivityType.watching,
        name="for trainings & patient reports 🩺"
    )
    await bot.change_presence(status=discord.Status.online, activity=activity)


# ============================================================
#  RUN BOT
# ============================================================
bot.run(TOKEN)
