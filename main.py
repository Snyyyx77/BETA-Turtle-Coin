from turtle import *
import time
import os
import sys
from tkinter import TclError

from map import levelmap
from coin import coinlevel, coins, all_coins_collected, check_coin_collision
from sprite import Enemy, levelsprite, Sprite
from overlay import Overlay
from sfx import init_sounds, start_bg_music, stop_bg_music, play_sfx, get_data_path

image_path = get_data_path("bg.png")

screen_destroyed = False
god_mode = False       
noclip_mode = False    
waiting_for_input = False  
total_game_time = 0.0

def on_close():
    global game_over, screen_destroyed, waiting_for_input
    stop_bg_music()
    game_over = True
    screen_destroyed = True
    waiting_for_input = False

def open_cheat_console():
    global level, game_over, god_mode, noclip_mode, waiting_for_input
    if screen_destroyed or waiting_for_input:
        return
    play_sfx("tap")
    code = screen.textinput("Консоль разработчика", "Введите чит-код:")
    if code:
        code = code.strip().lower()
        if code == "win":
            play_sfx("tap")
            stop_bg_music()
            overlay.show_victory(screen, total_game_time)
            game_over = True
        elif code == "lose":
            play_sfx("tap")
            trigger_game_over()
        elif code == "next":
            play_sfx("tap")
            for coin in coins:
                coin.collect_silently() 
        elif code == "god":
            play_sfx("tap")
            god_mode = not god_mode
            if god_mode:
                overlay.lives = 999
            else:
                overlay.lives = 3
        elif code == "noclip":
            play_sfx("tap")
            noclip_mode = not noclip_mode
            player.noclip = noclip_mode  
        else:
            play_sfx("error")
    screen.listen()

def setup_screen():
    screen = Screen()
    screen.setup(0.75, 0.75)
    screen.tracer(0)
    screen.bgcolor("#58751E")
    screen.bgpic(image_path)
    screen.title("TurtleCoin")
    
    canvas = screen.getcanvas()
    root = canvas.winfo_toplevel()
    root.protocol("WM_DELETE_WINDOW", on_close)
    return screen

screen = setup_screen()
level = 1
maxlevel = 2
walls = []

init_sounds()
start_bg_music()
overlay = Overlay(max_levels=maxlevel)

def add_outline(turtle_obj):
    if turtle_obj:
        turtle_obj.pencolor("black")
        turtle_obj.turtlesize(outline=2)

def setup_player_controls(player_obj):
    screen.onkeypress(player_obj.start_move_up, "Up")
    screen.onkeypress(player_obj.start_move_down, "Down")
    screen.onkeypress(player_obj.start_move_left, "Left")
    screen.onkeypress(player_obj.start_move_right, "Right")
    screen.onkeyrelease(player_obj.stop_move_up, "Up")
    screen.onkeyrelease(player_obj.stop_move_down, "Down")
    screen.onkeyrelease(player_obj.stop_move_left, "Left")
    screen.onkeyrelease(player_obj.stop_move_right, "Right")
    screen.onkeypress(open_cheat_console, "Insert")
    screen.listen()

def setup_game_objects(player_obj, enemies_list):
    add_outline(player_obj)
    for enemy in enemies_list:
        add_outline(enemy)
    if not screen_destroyed:
        screen.update()

def checklevel(level_num, walls_list):
    if level_num > maxlevel:
        return None, None
    levelmap(level_num, walls_list)
    coinlevel(level_num)
    player, enemies = levelsprite(level_num, walls_list)
    return player, enemies

def restart_level():
    global player, enemies, walls, game_over, fps_update_time, frame_count
    if screen_destroyed:
        return
    screen.clear()
    screen.bgcolor("#58751E")
    screen.bgpic(image_path)
    screen.tracer(0)
    screen.title("TurtleCoin")
    try:
        canvas = screen.getcanvas()
        root = canvas.winfo_toplevel()
        root.protocol("WM_DELETE_WINDOW", on_close)
    except:
        return
    overlay.reinit_hud()
    overlay.next_level(level)
    if god_mode:
        overlay.lives = 999
    walls.clear()
    coins.clear()
    player, enemies = checklevel(level, walls)
    if player is None:
        game_over = True
        return
    player.noclip = noclip_mode  
    setup_player_controls(player)
    setup_game_objects(player, enemies)
    if not screen_destroyed:
        screen.update()
    fps_update_time = time.time()
    frame_count = 0

def trigger_game_over():
    global waiting_for_input, god_mode, noclip_mode
    stop_bg_music()
    waiting_for_input = True
    god_mode = False
    noclip_mode = False
    overlay.show_game_over_menu(screen, total_game_time)
    screen.onkeypress(start_new_game, "r")
    screen.onkeypress(on_close, "q")
    screen.listen()

def start_new_game():
    global level, game_over, waiting_for_input, last_frame_time, player, enemies, total_game_time, fps_update_time, frame_count
    if screen_destroyed:
        return
    play_sfx("tap") 
    screen.onkeypress(None, "r")
    screen.onkeypress(None, "q")
    waiting_for_input = False
    level = 1
    total_game_time = 0.0  
    overlay.reset_stats()
    restart_level()
    start_bg_music()
    last_frame_time = time.time()
    fps_update_time = time.time()
    frame_count = 0

player, enemies = checklevel(level, walls)
if player is None:
    exit()

setup_player_controls(player)
setup_game_objects(player, enemies)
game_over = False

fps_update_time = time.time()
frame_count = 0
current_fps = 0

last_frame_time = time.time()

while not game_over:
    if screen_destroyed:
        break
    if waiting_for_input:
        screen.update()
        time.sleep(0.05)
        continue
        
    current_time = time.time()
    dt = current_time - last_frame_time
    last_frame_time = current_time
    
    frame_count += 1
    if current_time - fps_update_time >= 0.5:  
        current_fps = int(frame_count / (current_time - fps_update_time))
        fps_update_time = current_time
        frame_count = 0
        try:
            screen.title(f"TurtleCoin | FPS: {current_fps} | Кадр: {dt * 1000:.1f}ms")
        except:
            pass

    if dt > 0.1:
        dt = 0.1
    total_game_time += dt
    
    try:
        overlay.hud.clear()
        overlay.update_hud()
        overlay.update_timer(total_game_time)
        
        player.process_movement(dt)
        for enemy in enemies:
            if screen_destroyed or waiting_for_input: break
            enemy.move_auto(dt)
            
        if screen_destroyed or waiting_for_input: continue
        check_coin_collision(player, overlay)
        
        if all_coins_collected():
            level += 1
            if level > maxlevel:
                stop_bg_music()
                overlay.show_victory(screen, total_game_time)
                game_over = True
                break
            screen.clear()
            screen.bgcolor("#58751E")
            screen.bgpic(image_path)
            screen.tracer(0)
            canvas = screen.getcanvas()
            root = canvas.winfo_toplevel()
            root.protocol("WM_DELETE_WINDOW", on_close)
            overlay.reinit_hud()
            overlay.next_level(level)
            if god_mode:
                overlay.lives = 999
            walls.clear()
            coins.clear()
            player, enemies = checklevel(level, walls)
            if player is None:
                game_over = True
                break
            player.noclip = noclip_mode
            setup_player_controls(player)
            setup_game_objects(player, enemies)
            screen.update()
            
            last_frame_time = time.time()
            fps_update_time = time.time()
            frame_count = 0
            continue
            
        collision = False
        if not god_mode and not waiting_for_input:
            for enemy in enemies:
                if player.is_collide(enemy):
                    collision = True
                    break
        if collision:
            play_sfx("error")
            is_dead = overlay.lose_life()
            if is_dead:
                trigger_game_over()
                continue
            else:
                restart_level()
                last_frame_time = time.time()
                continue
                
        if not screen_destroyed and not waiting_for_input:
            screen.update()
    except (TclError, NameError):
        break
        
    time.sleep(0.01)

if not screen_destroyed:
    try:
        player.hideturtle()
        for enemy in enemies:
            enemy.hideturtle()
        for coin in coins:
            coin.hideturtle()
        screen.update()
        time.sleep(1)
        screen.bye()
    except:
        pass
