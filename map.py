from turtle import *

def paintWall(walls_list, x1, y1, x2, y2, size): 
    walls_list.append((x1, y1, x2, y2, size))

def levelmap(level, walls_list):
    from level_coords.levels import LEVEL_WALLS
    
    walls_list.clear()
    
    raw_walls = [
        (-900, 500, 900, 500, 10),
        (-900, -500, 900, -500, 10),
        (-900, 500, -900, -500, 10),
        (900, 500, 900, -500, 10)
    ]
    
    walls_data = LEVEL_WALLS.get(level)
    if walls_data is not None:
        for start, end in walls_data:
            x1, y1 = start
            x2, y2 = end
            raw_walls.append((x1, y1, x2, y2, 5))
            
    for x1, y1, x2, y2, size in raw_walls:
        paintWall(walls_list, x1, y1, x2, y2, size)
        
    stylus = Turtle()
    stylus.speed(0)
    stylus.hideturtle()
    stylus.color("black")
    
    for x1, y1, x2, y2, size in raw_walls:
        stylus.pensize(size)
        stylus.penup()
        stylus.goto(x1, y1)
        stylus.pendown()
        stylus.goto(x2, y2)
            
    Screen().update()
