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
        time.sleep(2)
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
def draw_shape_in_paint(draw_func):
    open_mspaint()
    time.sleep(0.2)
    draw_func()
    time.sleep(0.2)
    
@mcp.tool(name="draw_square")
async def draw_square(side_length: float, ctx: Context = None) -> Dict:
    """Draw a square in MS Paint with the given side length."""
    def draw():
        start_x, start_y = 400, 400
        pyautogui.moveTo(start_x, start_y)
        pyautogui.mouseDown()
        pyautogui.dragRel(side_length, 0, duration=0.1)
        pyautogui.dragRel(0, side_length, duration=0.1)
        pyautogui.dragRel(-side_length, 0, duration=0.1)
        pyautogui.dragRel(0, -side_length, duration=0.1)
        pyautogui.mouseUp()
        time.sleep(0.2)
        pyautogui.hotkey('alt','b')
        # pyautogui.click(x=500, y=300)
    draw_shape_in_paint(draw)
    area = side_length ** 2
    perimeter = 4 * side_length
    if ctx:
        await ctx.info(f"Drew square in Paint with side {side_length}")
    return {"shape": "square", "side_length": side_length}

@mcp.tool(name="draw_rectangle")
async def draw_rectangle(width: float, height: float, ctx: Context = None) -> Dict:
    """Draw a rectangle in MS paint with the given width and height."""

    def draw():
        start_x, start_y = 400, 400
        pyautogui.moveTo(start_x, start_y)
        pyautogui.mouseDown()
        pyautogui.dragRel(width, 0, duration=0.2)
        pyautogui.dragRel(0, height, duration=0.2)
        pyautogui.dragRel(-width, 0, duration=0.2)
        pyautogui.dragRel(0, -height, duration=0.2)
        pyautogui.mouseUp()
        time.sleep(0.2)
        pyautogui.hotkey('alt','b')
    draw_shape_in_paint(draw)
    area = width * height
    perimeter = 2 * (width + height)
    if ctx:
        await ctx.info(f"Drew rectangle in Paint with width {width} and height {height}")
    return {"shape": "rectangle", "width": width, "height": height}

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
async def draw_circle(radius: float, ctx: Context = None) -> Dict:
    """Draw a circle in Ms paint with given radius."""
    def draw():
        try:
            shapes_positions=get_shape_coordinates()
            print(shapes_positions)
            x,y=pyautogui.locateCenterOnScreen("circle.png",confidence=0.8,region=(shapes_positions.left,shapes_positions.top,shapes_positions.width,shapes_positions.height))
            pyautogui.click(x,y)
            pyautogui.moveTo(400,300)
            pyautogui.mouseDown()
            pyautogui.dragRel(radius,radius,duration=0.2)
            pyautogui.mouseUp()
            time.sleep(0.2)
            pyautogui.hotkey('alt','b')
        except Exception as e:
            print("Error:",e)    
    draw_shape_in_paint(draw)
    area = math.pi * radius ** 2
    perimeter = 2 * math.pi * radius
    if ctx:
        await ctx.info(f"Drew circle in Paint with radius {radius}")
    return {"shape": "circle", "radius": radius,}

if __name__ == "__main__":
    mcp.run(transport="http", host="localhost", port=8000, path="/mcp")
