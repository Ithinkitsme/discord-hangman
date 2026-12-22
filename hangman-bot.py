###############################################
#
# Hangman Discord Bot
# Authors: Caitlin L., Dr. Rocko T. B. (Puppy)
#
###############################################

import os

##Libraries for leaderboard
import hangman_leaderboard

#Libraries for discord implementation
import discord
from discord.ext import commands
from dotenv import load_dotenv

#Library for random words
from wonderwords import RandomWord


load_dotenv(override=True) ##Ensure any new tokens are overridden
TOKEN = (os.getenv("DISCORD_TOKEN") or "").strip() ##Ensure no whitespace

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

##Different ascii images for hangman
STAGES = [
    "```\n  +---+\n  |   |\n      |\n      |\n      |\n      |\n=========```",
    "```\n  +---+\n  |   |\n  O   |\n      |\n      |\n      |\n=========```",
    "```\n  +---+\n  |   |\n  O   |\n  |   |\n      |\n      |\n=========```",
    "```\n  +---+\n  |   |\n  O   |\n /|   |\n      |\n      |\n=========```",
    "```\n  +---+\n  |   |\n  O   |\n /|\\  |\n      |\n      |\n=========```",
    "```\n  +---+\n  |   |\n  O   |\n /|\\  |\n /    |\n      |\n=========```",
    "```\n  +---+\n  |   |\n  O   |\n /|\\  |\n / \\  |\n      |\n=========```",
]

active_games = {}
rw = RandomWord() #Generates random word for games


##Function to format and print game board
def format_board(game: dict) -> str:
    display_word = " ".join([letter if letter in game["guessed"] else "_" for letter in game["word"]])
    guessed_letters = ", ".join(sorted(game["guessed"])) or "None"
    stage = STAGES[game["wrong"]]
    return(
        f"{stage}\n"
        f"**Word:** `{display_word}`\n"
        f"*Guessed:* {guessed_letters}\n"
        f"Lives Left: {6 - game['wrong']}"
    )


##For terminal conformation of connection and db init
@bot.event
async def on_ready():
    hangman_leaderboard.init_leaderboard()
    print(f"Logged in as {bot.user} (ID: {bot.user.id})")


##Start game function
@bot.command(name="hangman") 
async def start_hangman(ctx: commands.Context):
    #Check for active game in chennel
    if ctx.channel.id in active_games:
        await ctx.send("A game is already running in this channel! Use !guess <letter> or !stop")
        return

    #Convert Random word to word
    word = rw.word(word_min_length = 4, word_max_length = 10).upper()
    active_games[ctx.channel.id] = {
        "word": word,
        "guessed": set(),
        "wrong": 0,
    }
    await ctx.send(f"Hangman Started! Type !guess <letter> to play.\n{format_board(active_games[ctx.channel.id])}")


##Handling of guess comman
@bot.command(name="guess")
async def guess_letter(ctx: commands.Context, letter: str = None):
    game = active_games.get(ctx.channel.id) ##Check channel for active game

    #No game handling
    if not game:
        await ctx.send("No active game. Type !hangman to start one.")
        return

    #Improper input handling
    if not letter or not letter.isalpha():
        await ctx.send("Please provide a letter or word.")
        return

    guess = letter.upper() #Sets guess to upper

    ##Full word guesses
    if len(guess) > 1:
        if guess == game["word"]:
            del active_games[ctx.channel.id]
            hangman_leaderboard.lb_win(ctx.author.id)
            await ctx.send(f"🎉 {ctx.author.display_name} guessed the word, {guess}! 🎉")
            return
        else:
            game["wrong"] += 1
            if game["wrong"] >= 6:
                word = game["word"]
                hangman_leaderboard.lb_loss(ctx.author.id)
                del active_games[ctx.channel.id]
                await ctx.send(f"Game Over... The word was {word}.")
                return
            else:
                await ctx.send(f"{guess} is not the word\n{format_board(game)}")
                return

    ##Single letter guesses
    if guess in game["guessed"]:
        await ctx.send(f"The letter {guess} has already been guessed! Try another letter.")
        return

    game["guessed"].add(guess)

    if guess in game["word"]:
        if all(char in game["guessed"] for char in game["word"]):
            word = game["word"]
            hangman_leaderboard.lb_win(ctx.author.id)
            del active_games[ctx.channel.id]
            await ctx.send(f"All correct letters have been guessed! The word was {word}.")
            return
        await ctx.send(f" Good Guess!\n{format_board(game)}")

    else:
        game["wrong"] += 1
        #Check game over
        if game["wrong"] >= 6:
            word = game["word"]
            hangman_leaderboard.lb_loss(ctx.author.id)
            del active_games[ctx.channel.id]
            await ctx.send(f"Game Over... The word was {word}")
            return
        await ctx.send(f"The letter {guess} is wrong.\n{format_board(game)}")


##Handle stop command
@bot.command(name='stop')
async def stop_hangman(ctx: commands.Context):
    if ctx.channel.id in active_games:
        word = active_games.pop(ctx.channel.id)["word"]
        await ctx.send(f"Game Stopped. The word was {word}.")
    else:
        await ctx.send("There is no active game.")


##Leaderboard Functions
@bot.command(name='leaderboard')
async def hangman_lb(ctx: commands.Context):
    bestest_guys = hangman_leaderboard.get_top_lb(5)

    if not bestest_guys:
        await ctx.send("No wins recorded yet. Play a game with !hangman.")
        return

    embed = discord.Embed(title="Leaderboard")
    lines = [
        f"{rank}. <@{user_id}> ---- {wins} wins / {losses} losses --- {win_percent}"
        for rank, (user_id, wins, losses, win_percent) in enumerate(bestest_guys, start=1)
    ]
    embed.description = "\n".join(lines)
    await ctx.send(embed=embed)


##### IDEAS ######

##Add a difficulty command
##Add a board/status command
##Add categories
##Add hints
##Add leaderboards???
##Add a custom word function?

##################



##Handle token errors
if __name__ == "__main__":
    if not TOKEN:
        raise ValueError(f"DISCORD_TOKEN not found. Check .env file.")

    bot.run(TOKEN)