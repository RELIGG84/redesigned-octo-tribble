import discord
import requests
import json
import random
import os
import asyncio
from discord.ui import Button, View
from datetime import datetime, timedelta

# Importimi i librarive të nevojshme
try:
    import youtube_dl
    import nacl
except ImportError:
    print("Nuk u gjetën libraritë e nevojshme. Po instaloj...")
    os.system('pip install youtube_dl PyNaCl')
    print("Instalimi përfundoi. Ju lutem, ridizni botin.")
    exit()

#----------------------------------------------------
# TË DHËNAT TUAJA PERSONALE (PLOTËSOJINI TË GJITHA!)
#----------------------------------------------------
# Këtu duhet të vendosni token-in tuaj personal të botit
# Përdorim variablat e ambientit për siguri
TOKEN = os.getenv('MTQxMDc0MzU0OTAxNTg4ODA2NA.Gf863W.zJrIJDnLy7Sf5NWdz5PMvdfqUzU9picB7evv5I')
FORTNITE_API_KEY = os.getenv('dfbfdebe733620f0487096e642d1a899b939e999')

# ID-të e kanaleve në serverin tënd
WELCOME_CHANNEL_ID = 1073356064164155515
LOGGING_CHANNEL_ID = 1411378530918469682
ROLE_SELECTION_CHANNEL_ID = 1411378306519007323
ANNOUNCEMENT_CHANNEL_ID = 1411378530918469682
VERIFICATION_CHANNEL_ID = 1411378306519007323
PROMOTIONS_CHANNEL_ID = 1411378530918469682

# ID-të e roleve në serverin tënd
MEMBER_ROLE_ID = 1411378530918469682
STAFF_ROLE_ID = 1411378530918469682
TRUSTED_ROLE_ID = 1411378530918469682
HELPER_ROLE_ID = 1411378530918469682
FRIEND_ROLE_ID = 1411378530918469682
# VENDOS KETU ROLIN E STAFF-IT TEND
STAFF_ROLE = 1411378530918469682
# VENDOS KETU ROLIN E VERIFIKUAR
VERIFIED_ROLE = 1411378530918469682

# Krijimi i një instance të botit me qëllimet (intents) e nevojshme
intents = discord.Intents.default()
intents.members = True
intents.message_content = True
intents.guilds = True
intents.guild_messages = True
client = discord.Client(intents=intents)

# Lista e fjalëve të ndaluara
bad_words = ["fjalë1", "fjalë2", "fjalë3"]

# Dictionary për të ruajtur kohën e promovimit të fundit
last_promotion_time = {}

@client.event
async def on_ready():
    print(f'Jemi kyçur si {client.user}')

@client.event
async def on_member_join(member):
    welcome_channel = client.get_channel(WELCOME_CHANNEL_ID)
    if welcome_channel:
        await welcome_channel.send(f'Mirëseerdhe në server, {member.mention}! Lexo rregullat dhe verifikoje llogarinë tënde në {client.get_channel(VERIFICATION_CHANNEL_ID).mention}!')
    logging_channel = client.get_channel(LOGGING_CHANNEL_ID)
    if logging_channel:
        await logging_channel.send(f'{member.mention} u bashkua me serverin.')

@client.event
async def on_member_remove(member):
    logging_channel = client.get_channel(LOGGING_CHANNEL_ID)
    if logging_channel:
        await logging_channel.send(f'{member.name} u largua nga serveri.')

@client.event
async def on_message(message):
    if message.author == client.user:
        return

    # Moderimi i fjalëve të ndaluara
    message_content = message.content.lower()
    for word in bad_words:
        if word in message_content:
            await message.delete()
            await message.channel.send(f'Përdoruesi {message.author.mention} u ndalua të thotë fjalë të ndaluara.', delete_after=5)
            logging_channel = client.get_channel(LOGGING_CHANNEL_ID)
            if logging_channel:
                await logging_channel.send(f'Përdoruesi {message.author.mention} përdori një fjalë të ndaluar në {message.channel.mention}.')
            return

    if message.content.startswith('!hello'):
        await message.channel.send(f'Përshëndetje, {message.author.mention}!')

    # Kontrolli për komandat e moderimit
    if message.content.startswith('!clear'):
        if STAFF_ROLE not in [role.id for role in message.author.roles]:
            await message.channel.send("Nuk keni leje për të përdorur këtë komandë.", delete_after=5)
            return
        
        try:
            amount = int(message.content.split()[1])
            await message.channel.purge(limit=amount + 1)
            await message.channel.send(f'U fshinë {amount} mesazhe.', delete_after=5)
        except (IndexError, ValueError):
            await message.channel.send("Përdorimi i saktë: !clear <numri>", delete_after=5)
    
    if message.content.startswith('!kick'):
        if STAFF_ROLE not in [role.id for role in message.author.roles]:
            await message.channel.send("Nuk keni leje për të përdorur këtë komandë.", delete_after=5)
            return
        
        try:
            member = message.mentions[0]
            await member.kick()
            await message.channel.send(f'Përdoruesi {member.name} u largua nga serveri.')
        except IndexError:
            await message.channel.send("Përdorimi i saktë: !kick <@përdoruesi>", delete_after=5)
            
    if message.content.startswith('!ban'):
        if STAFF_ROLE not in [role.id for role in message.author.roles]:
            await message.channel.send("Nuk keni leje për të përdorur këtë komandë.", delete_after=5)
            return

        try:
            member = message.mentions[0]
            await member.ban()
            await message.channel.send(f'Përdoruesi {member.name} u ndalua nga serveri.')
        except IndexError:
            await message.channel.send("Përdorimi i saktë: !ban <@përdoruesi>", delete_after=5)

    if message.content.startswith('!unban'):
        if STAFF_ROLE not in [role.id for role in message.author.roles]:
            await message.channel.send("Nuk keni leje për të përdorur këtë komandë.", delete_after=5)
            return

        try:
            user_name = message.content.split(' ')[1]
            banned_users = await message.guild.bans()
            for ban_entry in banned_users:
                user = ban_entry.user
                if user.name == user_name:
                    await message.guild.unban(user)
                    await message.channel.send(f'{user.name} u zhbllokua.')
                    return
            await message.channel.send("Përdoruesi nuk u gjet ose nuk është i ndaluar.")
        except IndexError:
            await message.channel.send("Përdorimi i saktë: !unban <emri>", delete_after=5)

@client.event
async def on_message(message):
    if message.author == client.user:
        return

    # Komanda Fortnite shop
    if message.content.startswith('!fortnite-shop'):
        try:
            response = requests.get(f'https://fortniteapi.io/v2/shop?lang=en&key={FORTNITE_API_KEY}')
            response.raise_for_status()
            data = response.json()
            shop_data = data.get('shop')
            if not shop_data:
                await message.channel.send("Dyqani i Fortnite nuk u gjet. Ju lutem kontaktoni administratorin.")
                return

            embed = discord.Embed(
                title="Dyqani i Fortnite Sot!",
                description="Këtu janë artikujt e dyqanit të sotëm:",
                color=discord.Color.blue()
            )

            for item in shop_data:
                if item['section']['name'] not in [sec['name'] for sec in embed.fields]:
                    embed.add_field(name=item['section']['name'], value="*Seksion i ri*", inline=False)
                
                name = item['displayName']
                vbucks = item['price']['regularPrice']
                embed.add_field(name=name, value=f"{vbucks} V-Bucks", inline=True)
            
            await message.channel.send(embed=embed)
        except requests.exceptions.HTTPError as http_err:
            await message.channel.send(f"Gabim HTTP: {http_err}. Ju lutem, kontrolloni çelësin e API-së.")
        except Exception as e:
            await message.channel.send(f"Një gabim ndodhi: {e}")

@client.slash_command(name="map-code", description="Shton një kod të ri të hartës.")
async def map_code(interaction: discord.Interaction, title: str, description: str, code: str):
    await interaction.response.send_message(
        f"Kodi i hartës u shtua me sukses:\n**Titulli:** {title}\n**Përshkrimi:** {description}\n**Kodi:** {code}"
    )

@client.slash_command(name="promo", description="Bën një promovim të serverit.")
async def promote(interaction: discord.Interaction, link: str, description: str):
    user_id = interaction.user.id
    current_time = datetime.now()

    if user_id in last_promotion_time:
        time_since_last_promo = current_time - last_promotion_time[user_id]
        if time_since_last_promo < timedelta(hours=24):
            remaining_time = timedelta(hours=24) - time_since_last_promo
            hours = int(remaining_time.total_seconds() // 3600)
            minutes = int((remaining_time.total_seconds() % 3600) // 60)
            await interaction.response.send_message(f"Ju lutemi prisni! Mund të bëni një tjetër promovim pas **{hours} orësh** dhe **{minutes} minutash**.", ephemeral=True)
            return

    promotions_channel = client.get_channel(PROMOTIONS_CHANNEL_ID)
    if not promotions_channel:
        await interaction.response.send_message("Kanali i promocioneve nuk u gjet. Ju lutem kontaktoni administratorin.", ephemeral=True)
        return
        
    embed = discord.Embed(
        title="Promovim i Ri!",
        description=f"**Dërguar nga:** {interaction.user.mention}\n\n"
                      f"**Përshkrimi:**\n{description}\n\n"
                      f"**Linku:** {link}",
        color=discord.Color.red()
    )
    embed.set_thumbnail(url=interaction.user.avatar.url)
    embed.set_footer(text="Promovimi i radhës është i mundur pas 24 orësh.")
    
    await promotions_channel.send(embed=embed)
    last_promotion_time[user_id] = current_time
    await interaction.response.send_message("Promovimi juaj u dërgua me sukses!", ephemeral=True)


try:
    client.run(MTQxMDc0MzU0OTAxNTg4ODA2NA.Gf863W.zJrIJDnLy7Sf5NWdz5PMvdfqUzU9picB7evv5I)
except discord.errors.LoginFailure as e:
    print(f"Gabim i kyçjes: {e}")
    print("Ju lutem, kontrolloni që token-i juaj i botit është i saktë.")
except Exception as e:
    print(f"Gabim tjetër: {e}")