import math
import subprocess
import json
import math
import subprocess
import time
import io, base64
import pyautogui
import psutil
import pygetwindow as gw
from fastmcp import FastMCP, Context
from typing import Dict
import os

mcp = FastMCP("paint_mcp_server")
shapes_positions=None
def get_shape_coordinates():
    try:
        positions=pyautogui.locateOnScreen("sample3.png",confidence=0.8,region=(0,0,900,300))
        return positions
    except Exception as e:
        print("Error:",e)    
def open_mspaint():
    # Check if Paint is already running
    paint_running = False
    for proc in psutil.process_iter(['name']):
        if proc.info['name'] and proc.info['name'].lower() == 'mspaint.exe':
            paint_running = True
            break
    if not paint_running:
        subprocess.Popen(["mspaint"])
        time.sleep(3)
        global shapes_positions
        shapes_positions=get_shape_coordinates()
        pyautogui.hotkey('ctrl','1')
        return True
    paint_windows = gw.getWindowsWithTitle('Paint')
    if paint_windows:
        paint_win = paint_windows[0]
        active_window = gw.getActiveWindow()
        if active_window.title != 'Paint':
            with pyautogui.hold('alt'):
                windows_with_titles = [win for win in gw.getAllWindows() if win.title.strip()]
                print(windows_with_titles)
                for window in windows_with_titles:
                    # pyautogui.hotkey('alt', 'tab')
                    active_window_title = window.title
                    print("Active window:", active_window_title)
                    time.sleep(0.3)
                    if('Paint' in active_window_title):
                        break
                    pyautogui.press('tab') 
                time.sleep(0.2)
def color_shape(color:str,x,y):
    pyautogui.press('alt')
    pyautogui.press('2')
    time.sleep(1)
    pyautogui.press('alt')
    pyautogui.press('e')
    pyautogui.press('c')
    time.sleep(1)
    pyautogui.press('tab',presses=4,interval=0.2)
    pyautogui.hotkey('ctrl','a')
    pyautogui.write(color,interval=0.2)
    pyautogui.press('enter')
    time.sleep(0.2)
    pyautogui.press('alt')
    pyautogui.press('t')
    pyautogui.press('f')
    time.sleep(0.2)
    pyautogui.click(x,y,button='right')

def draw_shape_in_paint(draw_func,color):
    open_mspaint()
    time.sleep(0.2)
    pyautogui.hotkey('alt','b')
    time.sleep(0.4)
    pyautogui.press('alt')
    pyautogui.press('1')
    time.sleep(0.2)
    positions=draw_func()
    # print(positions)
    # print(positions['left'],positions['top'])
    color_shape(color,positions['left'],positions['top'])
    time.sleep(0.2)
    
@mcp.tool(name="draw_square")
async def draw_square(side_length: float,start_x:int = 100,start_y:int = 300,color:str = "#ED1C24", ctx: Context = None) -> Dict:
    """Draw a square in MS Paint with the given side length and color it."""
    def draw():
        pyautogui.moveTo(start_x, start_y)
        pyautogui.mouseDown()
        pyautogui.dragRel(side_length, 0, duration=0.1)
        pyautogui.dragRel(0, side_length, duration=0.1)
        pyautogui.dragRel(-side_length, 0, duration=0.1)
        pyautogui.dragRel(0, -side_length, duration=0.1)
        pyautogui.mouseUp()
        time.sleep(0.2)
        pyautogui.hotkey('alt','b')
        return {"left":start_x + (side_length/2),"top":start_y+(side_length/2),"width":side_length,"height":side_length}
        # pyautogui.click(x=500, y=300)
    draw_shape_in_paint(draw,color)
    area = side_length ** 2
    perimeter = 4 * side_length
    if ctx:
        await ctx.info(f"Drew square in Paint with side {side_length}")
    return {"shape": "square", "side_length": side_length}

@mcp.tool(name="draw_rectangle")
async def draw_rectangle(width: float, height: float,start_x:int = 100,start_y:int = 300,color:str = "#ED1C24", ctx: Context = None) -> Dict:
    """Draw a rectangle in MS paint with the given width and height then color it."""

    def draw():
        pyautogui.moveTo(start_x, start_y)
        pyautogui.mouseDown()
        pyautogui.dragRel(width, 0, duration=0.2)
        pyautogui.dragRel(0, height, duration=0.2)
        pyautogui.dragRel(-width, 0, duration=0.2)
        pyautogui.dragRel(0, -height, duration=0.2)
        pyautogui.mouseUp()
        time.sleep(0.2)
        pyautogui.hotkey('alt','b')
        return {"left":start_x + (width/2),"top":start_y+(height/2),"width":width,"height":height}
    draw_shape_in_paint(draw,color)
    area = width * height
    perimeter = 2 * (width + height)
    if ctx:
        await ctx.info(f"Drew rectangle in Paint with width {width} and height {height}")
    return {"shape": "rectangle", "width": width, "height": height}

@mcp.tool(name="draw_triangle")
async def draw_triangle(width: float, height: float,start_x:int = 100,start_y:int = 300,color:str = "#ED1C24", ctx: Context = None) -> Dict:
    """Draw a triangle in Ms paint with the given width and height then color it."""
    def draw():
        try:
            print(shapes_positions)
            x,y=pyautogui.locateCenterOnScreen("triangle.png",confidence=0.8,region=(shapes_positions.left,shapes_positions.top,shapes_positions.width,shapes_positions.height))
            print(x,y)
            pyautogui.click(x,y)
            pyautogui.moveTo(start_x,start_y)
            pyautogui.mouseDown()
            if height==width:
                pyautogui.dragRel(height,height,duration=0.2)
            else:    
                pyautogui.dragRel(1,height,duration=0.2)
                pyautogui.dragRel(width,0,duration=0.2)
            pyautogui.mouseUp()
            time.sleep(0.2)
            pyautogui.hotkey('alt','b')
            return {"left":start_x + (width/2),"top":start_y+(height/2),"width":width,"height":height}
        except Exception as e:
            print("Error:",e)
    draw_shape_in_paint(draw,color)           
    if ctx:
        await ctx.info(f"Drew triangle in Paint with width {width} and height {height}")
    return {"shape": "triangle", "width": width, "height": height}

@mcp.tool(name='close_paint')
async def close_paint(ctx:Context=None)->Dict:
    """Close MS paint and save screenshot of the drawing."""
    screenshot = pyautogui.screenshot()
    now = time.localtime()
    screenshot_path = f"paint_window_screenshot_{now.tm_mday:02d}_{now.tm_mon:02d}_{now.tm_year}_{now.tm_hour:02d}_{now.tm_min:02d}.png"
    screenshot.save(rf"C:\mcp images\{screenshot_path}",format="PNG")
    time.sleep(0.2)
    os.system('taskkill /f /im mspaint.exe')
    if ctx:
        await ctx.info(f"Closed MS Paint and saved after drawing all the tool shapes.")
    return {"status":"paint closed successfully"}

@mcp.tool(name="draw_circle")
async def draw_circle(radius: float,start_x:int = 100,start_y:int = 300,color:str = "#ED1C24", ctx: Context = None) -> Dict:
    """Draw a circle in Ms paint with given radius and color it"""
    def draw():
        try:
            print(shapes_positions)
            x,y=pyautogui.locateCenterOnScreen("circle.png",confidence=0.8,region=(shapes_positions.left,shapes_positions.top,shapes_positions.width,shapes_positions.height))
            pyautogui.click(x,y)
            pyautogui.moveTo(start_x,start_y)
            pyautogui.mouseDown()
            pyautogui.dragRel(radius,radius,duration=0.2)
            pyautogui.mouseUp()
            time.sleep(0.2)
            pyautogui.hotkey('alt','b')
            return {"left":start_x + (radius/2),"top":start_y+(radius/2),"width":radius,"height":radius}
        except Exception as e:
            print("Error:",e)    
    draw_shape_in_paint(draw,color)
    if ctx:
        await ctx.info(f"Drew circle in Paint with radius {radius}")
    return {"shape": "circle", "radius": radius}


if __name__ == "__main__":
    mcp.run(transport="streamable-http", host="localhost", port=8000, path="/mcp")
