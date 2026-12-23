# coding=utf-8
import discord
from discord import app_commands
from discord.ext import commands
from discord import ui
import random
import traceback
import re
import urllib, json
import TenGiphPy
import datetime
import asyncio
import pytz
import re
import os
from bs4 import BeautifulSoup
from dotenv import load_dotenv

load_dotenv()
tenor = TenGiphPy.Tenor(token=os.environ["TENOR_TOK"])

class GeneralSlash(commands.Cog,name='General'):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="help", description="List of commands",extras={"cat":"general"})
    @app_commands.describe(commande="Command name")
    async def help(self,ctx,commande: str = None):
        try :
            if not commande:
                embed = discord.Embed(
                    title="List of commands",
                    color = ctx.user.color,        
                )
                embed.add_field(
                    name="General commands",
                    value=", ".join([f'`{c.name}`' for c in self.bot.tree.get_commands() if c.extras['cat'] == 'general']),
                    inline=False
                )
                embed.add_field(
                    name="BTS",
                    value=", ".join([f'`{c.name}`' for c in self.bot.tree.get_commands() if c.extras['cat'] == 'bts']),
                    inline=False
                )
                embed.add_field(
                    name="Latest music releases on Melon",
                    value=", ".join([f'`{c.name}`' for c in self.bot.tree.get_commands() if c.extras['cat'] == 'melon']),
                    inline=False
                )
                await ctx.response.send_message(embed=embed)
            else :
                cmd = self.bot.tree.get_command(commande)
                if cmd:
                    await ctx.response.send_message(f"Command `{cmd.name}`: {cmd.description}")
                else : await ctx.response.send_message("Unknown command")
        except BaseException as e : 
            print("[help] "+str(e))
            traceback.print_exc() 

    @app_commands.command(name="cat",description="cat GIFs",extras={"cat":"general"})
    async def cat(self,ctx):
        embed = discord.Embed(
            title="",
            description="A cute cat for {}".format(ctx.user.mention),
            color = ctx.user.color        
        )
        url = tenor.random('cat cute')
        embed.set_image(url=url)
        await ctx.response.send_message(embed=embed)
        
    @app_commands.command(name="dog",description="dog GIFs",extras={"cat":"general"})
    async def dog(self,ctx):
        embed = discord.Embed(
            title="",
            description="A cute dog for {}".format(ctx.user.mention),
            color = ctx.user.color        
        )
        url = tenor.random('dog cute')
        embed.set_image(url=url)
        await ctx.response.send_message(embed=embed)
            
    @app_commands.command(name="panda",description="panda GIFs",extras={"cat":"general"})
    async def panda(self,ctx):
        embed = discord.Embed(
            title="",
            description="A cute panda for {}".format(ctx.user.mention),
            color = ctx.user.color        
        )
        url = tenor.random('panda cute')
        embed.set_image(url=url)
        await ctx.response.send_message(embed=embed)
            
    @app_commands.command(name="hug",description="hug GIFs",extras={"cat":"general"})
    @app_commands.describe(user="User")
    async def hug(self,ctx,user: discord.Member):
        members=ctx.guild.members
        h1 = ctx.user.mention
        h2 = user.mention if user else random.choice(members).mention
        embed = discord.Embed(
            title="",
            description="{} gives {} a hug".format(h1,h2),
            color = ctx.user.color        
        )
        url = tenor.random('cat hug')
        embed.set_image(url=url)
        await ctx.response.send_message(embed=embed)
      
    async def melonkhh_background(self,ctx): 
        try :
            url_khh = 'https://www.melon.com/genre/album_list.htm?gnrCode=GN0300'
            url_rnb = 'https://www.melon.com/genre/album_list.htm?gnrCode=GN0400'          
            url_indie = 'https://www.melon.com/genre/album_list.htm?gnrCode=GN0500'
            hrts = 'https://www.melon.com/commonlike/getAlbumLike.json?contsIds='
            urls = [url_khh,url_rnb,url_indie]
            trad = {'정규':'Album','싱글':'Single','OST':'OST','EP':'EP','옴니버스':'Compilation','스페셜':'Special Album','라이브':'Live'}
            
            headers = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_10_1) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/39.0.2171.95 Safari/537.36'}
            l_khh,l_rnb,l_indie = [],[],[]
            ids = []
            
            await ctx.response.send_message("<a:loadinggreenloading:1512450404888219770> *Loading data from Melon ...*")
            
            for i,u in enumerate(urls) :
                # Scraping contents from each URL
                req = urllib.request.Request(u,headers=headers)
                response = urllib.request.urlopen(req)
                html = response.read().decode(response.headers.get_content_charset())
                soup = BeautifulSoup(html, 'html.parser')
                l = soup.select('form > div.service_list_album.d_album_list > ul >li > div.entry') # Target component     
                for e in l :
                    # Collecting fields [album_name,artist_name,release_date,id,translated_type]
                    release_date = e.select_one('div.meta > span.reg_date',first=True).text
                    type = e.select_one('div.info > span.vdo_name',first=True).text
                    album_name = e.select_one('div.info > a.ellipsis.album_name',first=True).text
                    a1,a2 = e.select_one('div.info > span.ellipsis.artist > a',first=True), e.select_one('div.info > span.ellipsis.artist > span',first=True)
                    artist_name = a1.text if a1 else a2.text if a2 else e.text
                    id = re.search(r'\(\'(.*)\'\);',e.select_one('div.info > a.ellipsis.album_name').attrs['href']).group(1)    
                    ids.append(id)
                    if i==0 : l_khh.append((album_name,artist_name,release_date,id,trad[type[1:-1]]))
                    elif i==1 :  l_rnb.append((album_name,artist_name,release_date,id,trad[type[1:-1]]))
                    else :  l_indie.append((album_name,artist_name,release_date,id,trad[type[1:-1]]))

            # Sort items by latest datetime
            tz = pytz.timezone("Europe/Paris")    
            l_khh.sort(key=lambda x : tz.localize(datetime.datetime.strptime(x[2],"%Y.%m.%d")),reverse=True)
            l_rnb.sort(key=lambda x : tz.localize(datetime.datetime.strptime(x[2],"%Y.%m.%d")),reverse=True)
            l_indie.sort(key=lambda x : tz.localize(datetime.datetime.strptime(x[2],"%Y.%m.%d")),reverse=True)

            # Load all likes
            req2 = urllib.request.Request(hrts+"%2C".join(ids),headers=headers)
            response2 = urllib.request.urlopen(req2)
            likes = json.loads(response2.read())['contsLike']
            dict_likes = {str(l['CONTSID']) : l['SUMMCNT'] for l in likes}

            # Preparing embeds
            embed1 = discord.Embed(
                title="K-HIPHOP",
                description="",
                color = ctx.user.color        
            )
            embed1.set_footer(text="Live data via \U0001F7E2 www.melon.com")
            embed2 = discord.Embed(
                title="K-R&B",
                description="",
                color = ctx.user.color        
            )  
            embed2.set_footer(text="Live data via \U0001F7E2 www.melon.com")
            embed3 = discord.Embed(
                title="K-INDIE",
                description="",
                color = ctx.user.color        
            )  
            embed3.set_footer(text="Live data via \U0001F7E2 www.melon.com")
            for x in l_khh :
                embed1.add_field(name="\U0001F4BF {}".format(x[0]),value="de **`{}`**\n`{} • {}`\n`\U0001F49A{:,}`".format(x[1],x[4],x[2],dict_likes[x[3]]))
            for x in l_rnb :
                embed2.add_field(name="\U0001F4BF {}".format(x[0]),value="de **`{}`**\n`{} • {}`\n`\U0001F49A{:,}`".format(x[1],x[4],x[2],dict_likes[x[3]]))                             
            for x in l_indie :
                embed3.add_field(name="\U0001F4BF {}".format(x[0]),value="de **`{}`**\n`{} • {}`\n`\U0001F49A{:,}`".format(x[1],x[4],x[2],dict_likes[x[3]])) 

            # Preparing UI
            class myButton(ui.Button):
                def __init__(self,label,style,row=None):
                    super().__init__(label=label,style=style,row=row)
                            
                async def callback(self,interaction):
                    await interaction.response.defer()
                    self.disabled = True
                    for b in self.view.children :
                        if b.label!=self.label : b.disabled = False
                    if self.label=="K-HIPHOP" : 
                        await interaction.followup.edit_message(interaction.message.id,embed=embed1,view=self.view)
                    elif self.label=="K-R&B" : 
                        await interaction.followup.edit_message(interaction.message.id,embed=embed2,view=self.view)                
                    elif self.label=="K-INDIE" : 
                        await interaction.followup.edit_message(interaction.message.id,embed=embed3,view=self.view)                                 
            class myView(ui.View):   
                def __init__(self):
                    super().__init__(timeout=120)   
                    self.add_item(myButton("K-HIPHOP",style=discord.ButtonStyle.primary))
                    self.children[0].disabled = True
                    self.add_item(myButton("K-R&B",style=discord.ButtonStyle.primary))
                    self.add_item(myButton("K-INDIE",style=discord.ButtonStyle.primary))
                    self.msg = None
                                      
                async def on_timeout(self):
                    if self.msg : 
                        self.clear_items()
                        await self.msg.edit(view=self)
                
                async def on_error(self,error, item, interaction) :
                    print(" [Melon KHH] "+str(error))  
                    traceback.print_exc()
                        
            v = myView()  
            tmp = await ctx.original_response()
            await tmp.edit(content='',embed=embed1,view=v)
            v.msg = tmp
         
        except BaseException as e : 
            print("[Melon KHH] "+str(e))
            traceback.print_exc() 

    @app_commands.command(name="melonkhh",description="Latest K-HipHop/K-RnB/K-Indie music releases from Melon",extras={"cat":"melon"})
    async def melonkhh(self,ctx): 
        asyncio.create_task(self.melonkhh_background(ctx))    
