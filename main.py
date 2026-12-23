# coding=utf-8
import discord
from discord.ext import commands
import traceback
import asyncio
import os
from general_slash import GeneralSlash
from dotenv import load_dotenv

load_dotenv()

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

TOKEN = os.environ["BOT_TOK"]
bot = commands.Bot(command_prefix=";", description="A bot just fell from the sky",intents=intents)
bot.remove_command("help")

@bot.event
async def on_ready():
    await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.listening, name='/help'))
    await bot.add_cog(GeneralSlash(bot))

    sync_comm = await bot.tree.sync()
    print(f'Synced {len(sync_comm)} commands')
    print([c.name for c in sync_comm])
    print("Bot ready to use")

def main():
    try :
        print("Launching bot")
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(bot.start(TOKEN))
    except KeyboardInterrupt :
        print("Bot shut down")
    except BaseException as e : 
        print("Lauching error : "+str(e))
        traceback.print_exc()

if __name__ == "__main__":
    main()
