from turtle import Turtle
import time
import os

class Overlay:
    def __init__(self, max_levels=2):
        self.max_levels = max_levels
        self.score = 0
        self.lives = 3
        self.current_level = 1
        self.filename = "highscore.txt"
        self.highscore = self.load_highscore() 
        self.hud = None
        self.screen_text = None
        self.reinit_hud()

    def reset_stats(self):
        self.score = 0
        self.lives = 3
        self.current_level = 1
        self.highscore = self.load_highscore() 

    def load_highscore(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, "r", encoding="utf-8") as f:
                    content = f.read().strip()
                    if content:
                        return float(content)
            except:
                pass
        return None

    def save_highscore(self, new_time):
        try:
            with open(self.filename, "w", encoding="utf-8") as f:
                f.write(str(new_time))
            self.highscore = new_time
        except:
            pass

    def reinit_hud(self):
        self.hud = Turtle()
        self.hud.hideturtle()
        self.hud.penup()
        self.hud.speed(0)
        self.screen_text = Turtle()
        self.screen_text.hideturtle()
        self.screen_text.penup()
        self.screen_text.speed(0)
        self.update_hud()

    def draw_text_with_shadow(self, text, x, y, text_color, font_size=16, align="left"):
        if not self.hud:
            return
        self.hud.goto(x, y)
        self.hud.color("black")
        self.hud.goto(x + 2, y - 2)
        self.hud.write(text, align=align, font=("Trebuchet MS", font_size, "bold"))
        self.hud.goto(x, y)
        self.hud.color(text_color)
        self.hud.write(text, align=align, font=("Trebuchet MS", font_size, "bold"))

    def format_time(self, elapsed_seconds):
        if elapsed_seconds is None:
            return "--:--.--"
        minutes = int(elapsed_seconds // 60)
        seconds = int(elapsed_seconds % 60)
        milliseconds = int((elapsed_seconds % 1) * 100)
        return f"{minutes:02d}:{seconds:02d}.{milliseconds:02d}"

    def update_hud(self):
        if not self.hud:
            return
        self.draw_text_with_shadow(f"УРОВЕНЬ: {self.current_level}/{self.max_levels}", -880, 440, "#FF8C00")
        self.draw_text_with_shadow(f"МОНЕТЫ:  {self.score}", -660, 440, "#FFD700")
        if self.lives > 10:
            hearts = "БЕСКОНЕЧНО"
        else:
            hearts = "♥ " * self.lives if self.lives > 0 else "МЕРТВ"
        self.draw_text_with_shadow(f"ЖИЗНИ: {hearts}", -480, 440, "#FF2400")
        highscore_str = self.format_time(self.highscore)
        self.draw_text_with_shadow(f"РЕКОРД: {highscore_str}", -180, 440, "#DA70D6")

    def update_timer(self, elapsed_seconds):
        if not self.hud:
            return
        time_str = self.format_time(elapsed_seconds)
        self.draw_text_with_shadow(f"ВРЕМЯ: {time_str}", 880, 440, "#00FFFF", align="right")

    def add_score(self):
        self.score += 1

    def lose_life(self):
        self.lives -= 1
        return self.lives <= 0

    def next_level(self, actual_level):
        self.current_level = actual_level

    def show_game_over_menu(self, screen_obj, final_time):
        screen_obj.clear()
        screen_obj.bgcolor("#1a0000") 
        time_str = self.format_time(final_time)
        self.screen_text.goto(0, 100)
        self.screen_text.color("#FF2400")
        self.screen_text.write("ИГРА ОКОНЧЕНА", align="center", font=("Impact", 54, "bold"))
        self.screen_text.goto(0, 20)
        self.screen_text.color("#FFD700")
        self.screen_text.write(f"Собрано монет: {self.score}", align="center", font=("Trebuchet MS", 22, "bold"))
        self.screen_text.goto(0, -30)
        self.screen_text.color("#00FFFF")
        self.screen_text.write(f"Время выживания: {time_str}", align="center", font=("Trebuchet MS", 22, "bold"))
        self.screen_text.goto(0, -110)
        self.screen_text.color("white")
        self.screen_text.write("Нажмите [ R ] для повторной попытки", align="center", font=("Trebuchet MS", 18, "normal"))
        self.screen_text.goto(0, -160)
        self.screen_text.color("#aaaaaa")
        self.screen_text.write("Нажмите [ Q ] для выхода из игры", align="center", font=("Trebuchet MS", 16, "normal"))
        screen_obj.update()

    def show_victory(self, screen_obj, final_time):
        screen_obj.clear()
        screen_obj.bgcolor("#0B2F11")  
        is_new_record = False
        if self.highscore is None or final_time < self.highscore:
            is_new_record = True
            self.save_highscore(final_time)
        time_str = self.format_time(final_time)
        self.screen_text.goto(0, 80)
        if is_new_record:
            self.screen_text.color("#FFD700")
            self.screen_text.write("НОВЫЙ РЕКОРД!", align="center", font=("Impact", 48, "bold"))
        else:
            self.screen_text.color("#FFD700")
            self.screen_text.write("ПОБЕДА! ЧЕМПИОН!", align="center", font=("Impact", 48, "bold"))
        self.screen_text.goto(0, 0)
        self.screen_text.color("#00FFFF")
        self.screen_text.write(f"Ваше время: {time_str}", align="center", font=("Trebuchet MS", 24, "bold"))
        if not is_new_record and self.highscore is not None:
            self.screen_text.goto(0, -50)
            self.screen_text.color("#DA70D6")
            self.screen_text.write(f"Лучший рекорд: {self.format_time(self.highscore)}", align="center", font=("Trebuchet MS", 18, "bold"))
        self.screen_text.goto(0, -110)
        self.screen_text.color("white")
        self.screen_text.write("Все монеты Turtle Coin собраны!", align="center", font=("Trebuchet MS", 18, "normal"))
        screen_obj.update()
        time.sleep(5)
