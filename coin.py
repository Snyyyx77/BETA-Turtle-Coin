from turtle import *
import os
import sys

def get_data_path(relative_path):
    if getattr(sys, 'frozen', False):
        base_path = os.path.dirname(sys.executable)
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, "data", relative_path)

COIN_TEXTURE_PATH = get_data_path("coin.gif")

try:
    Screen().addshape(COIN_TEXTURE_PATH)
except:
    pass

coins = []

class Coin(Turtle):
    def __init__(self, x, y):
        super().__init__()
        self.penup()
        self.hideturtle()
        
        try:
            self.shape(COIN_TEXTURE_PATH)
        except:
            self.shape("circle")
            self.color("gold")
            
        self.goto(x, y)
        self.showturtle()

    def collect(self, overlay):
        self.hideturtle()
        if self in coins:
            coins.remove(self)
        overlay.add_score()

    def collect_silently(self):
        self.hideturtle()
        if self in coins:
            coins.remove(self)

def addcoin(x, y):
    coin = Coin(x, y)
    coins.append(coin)

def coinlevel(level):
    coins.clear()
    
    if level == 1:
        addcoin(-850, 450)
        addcoin(150, 450)
        addcoin(50, 150)
        addcoin(-350, 50)
        addcoin(-250, -250)
        addcoin(-550, 150)
        addcoin(-650, 150)
        addcoin(-750, -150)
        addcoin(-750, -350)
        addcoin(150, -250)
        addcoin(450, -250)
        addcoin(750, -350)
        addcoin(750, 350)
        addcoin(750, 50)
    elif level == 2:
        addcoin(0, 0)
        addcoin(200, 200)
        addcoin(-200, -200)

def all_coins_collected():
    return len(coins) == 0

def check_coin_collision(player_obj, overlay_obj):
    for coin in list(coins):
        if player_obj.distance(coin) < 25:
            from sfx import play_sfx
            play_sfx("coin")
            coin.collect(overlay_obj)
            break
