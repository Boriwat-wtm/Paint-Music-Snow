import pyautogui
from PIL import Image
import time
import sys
import os
import tkinter as tk

# =========================================================================================
# CONFIGURATION
# =========================================================================================
# Screen coordinates of the top-left pixel where drawing should start.
# To find these: 
# 1. Open a terminal/command prompt.
# 2. Run python and execute:
#    import pyautogui
#    pyautogui.displayMousePosition()
# 3. Hover your mouse over the top-left starting point in the game and note the X, Y.
START_X = 500  
START_Y = 300  

# Distance in pixels between each drawing location on screen.
# If your game's grid is zoomed out, this might be small (e.g., 5).
# If zoomed in, it might be larger (e.g., 20).
# You can measure this by finding the coordinate difference between two adjacent pixels.
PIXEL_SIZE = 10 

# Scale factor for the drawing size (1.0 = original size, 2.0 = double size, 0.5 = half size)
# This multiplies the image dimensions. Useful when you want to make the logo bigger or smaller.
SCALE_FACTOR = 1.0

# Show preview rectangle before drawing (True/False)
# When True, displays a red boundary box showing where the art will be drawn
SHOW_PREVIEW = True

# Preview display duration in seconds
PREVIEW_DURATION = 3

# The name of your pixel art image file. 
# Make sure this image is in the same folder as this script, or provide a full path.
IMAGE_FILENAME = "pixel_art.png" 

# Delay between clicks to prevent the game from missing inputs
CLICK_DELAY = 0.01

# =========================================================================================
# FAILSAFE
# =========================================================================================
# Move the mouse to any corner of the screen to abort the script instantly.
pyautogui.FAILSAFE = True

def draw_preview_rectangle(start_x, start_y, width, height, pixel_size, scale_factor, duration):
    """
    Draws a semi-transparent red rectangle on screen to show where the art will be drawn.
    """
    # Calculate actual drawing dimensions
    draw_width = int(width * pixel_size * scale_factor)
    draw_height = int(height * pixel_size * scale_factor)
    
    # Create a transparent overlay window
    root = tk.Tk()
    root.attributes('-alpha', 0.3)  # Semi-transparent
    root.attributes('-topmost', True)  # Always on top
    root.overrideredirect(True)  # No window decorations
    
    # Position and size the window
    root.geometry(f"{draw_width}x{draw_height}+{start_x}+{start_y}")
    root.configure(bg='red')
    
    # Add a label to show dimensions
    label = tk.Label(root, 
                     text=f"Drawing Area Preview\n{width}x{height} pixels\nScale: {scale_factor}x\nActual: {draw_width}x{draw_height}px",
                     bg='red', fg='white', font=('Arial', 14, 'bold'))
    label.pack(expand=True)
    
    print(f"\n{'='*60}")
    print(f"PREVIEW: Red rectangle showing drawing area")
    print(f"Original image size: {width}x{height} pixels")
    print(f"Scale factor: {scale_factor}x")
    print(f"Drawing area on screen: {draw_width}x{draw_height} pixels")
    print(f"Top-left corner: ({start_x}, {start_y})")
    print(f"Bottom-right corner: ({start_x + draw_width}, {start_y + draw_height})")
    print(f"{'='*60}\n")
    
    # Close after duration
    root.after(int(duration * 1000), root.destroy)
    root.mainloop()

def main():
    try:
        # Load the image
        img_path = os.path.join(os.path.dirname(__file__), IMAGE_FILENAME)
        try:
            img = Image.open(img_path)
        except (FileNotFoundError, AttributeError): 
            # AttributeError handles case where __file__ might ideally not define dir correctly in some envs, 
            # generally fallback to simple relative open or absolute path is needed.
            # But let's try direct open if path join ok.
            try:
                img = Image.open(IMAGE_FILENAME)
            except FileNotFoundError:
                print(f"Error: Could not find image file '{IMAGE_FILENAME}'")
                print("Make sure the image is in the same folder or update IMAGE_FILENAME with the full path.")
                return

        # Ensure image is in RGB mode
        img = img.convert('RGB')
        original_width, original_height = img.size
        
        # Apply scaling if needed
        if SCALE_FACTOR != 1.0:
            new_width = max(1, int(original_width * SCALE_FACTOR))
            new_height = max(1, int(original_height * SCALE_FACTOR))
            img = img.resize((new_width, new_height), Image.NEAREST)  # NEAREST to preserve pixel art style
            print(f"Loaded image '{IMAGE_FILENAME}' with original size: {original_width}x{original_height}")
            print(f"Scaled to: {new_width}x{new_height} (Scale factor: {SCALE_FACTOR}x)")
        else:
            print(f"Loaded image '{IMAGE_FILENAME}' with size: {original_width}x{original_height}")
        
        width, height = img.size
        
        # Show preview rectangle if enabled
        if SHOW_PREVIEW:
            print("\nShowing preview rectangle...")
            print("Check if the position and size are correct!")
            try:
                draw_preview_rectangle(START_X, START_Y, width, height, PIXEL_SIZE, 1.0, PREVIEW_DURATION)
            except Exception as e:
                print(f"Could not show preview: {e}")
            
            response = input("\nIs the position and size OK? (y/n, or enter new START_X,START_Y): ").strip().lower()
            if response and response != 'y' and response != '':
                if ',' in response:
                    try:
                        new_x, new_y = response.split(',')
                        global START_X, START_Y
                        START_X = int(new_x.strip())
                        START_Y = int(new_y.strip())
                        print(f"Updated position to: ({START_X}, {START_Y})")
                        # Show preview again with new position
                        draw_preview_rectangle(START_X, START_Y, width, height, PIXEL_SIZE, 1.0, PREVIEW_DURATION)
                    except:
                        print("Invalid input, using original position")
                elif response == 'n':
                    print("Drawing cancelled by user")
                    return

        # Group coordinates by color
        # Structure: { (r,g,b): [(screen_x, screen_y), ...], ... }
        color_map = {}

        print("\nProcessing image pixels...")
        for y in range(height):
            for x in range(width):
                # Get pixel color
                r, g, b = img.getpixel((x, y))
                
                # Filter out transparent or background colors if needed
                # For now, we process everything. If you are using a transparent PNG,
                # you might want to skip pixels with alpha=0 (requires converting to RGBA above).
                
                color_key = (r, g, b)
                
                # Calculate screen position
                screen_x = START_X + (x * PIXEL_SIZE)
                screen_y = START_Y + (y * PIXEL_SIZE)
                
                if color_key not in color_map:
                    color_map[color_key] = []
                
                color_map[color_key].append((screen_x, screen_y))

        print(f"Found {len(color_map)} unique colors to draw.")
        print("--------------------------------------------------")

        # Sort colors to keep order consistent? (Optional, but nice to have deterministic order)
        # We'll just iterate through the dictionary.
        
        color_count = 1
        total_colors = len(color_map)

        for color_rgb, coordinates in color_map.items():
            r, g, b = color_rgb
            
            print(f"\nColor {color_count}/{total_colors}")
            print(f"RGB: ({r}, {g}, {b})")
            print(f"Pixels to draw: {len(coordinates)}")
            
            # Show a colored preview block in the terminal using ANSI escape codes (if supported)
            # This helps visually identify the color.
            print(f"\033[48;2;{r};{g};{b}m    COLOR PREVIEW    \033[0m")
            
            input(">>> Please switch your in-game brush to this color and press ENTER to start drawing...")

            print("Drawing...", end="", flush=True)
            
            # Perform the clicks
            for coord in coordinates:
                x, y = coord
                pyautogui.click(x, y)
                time.sleep(CLICK_DELAY)
            
            print(" Done!")
            color_count += 1

        print("\nAll colors finished! Drawing complete.")

    except KeyboardInterrupt:
        print("\nScript stopped by user.")
    except pyautogui.FailSafeException:
        print("\nFAILSAFE TRIGGERED: Mouse moved to corner. Script aborted.")

if __name__ == "__main__":
    main()
