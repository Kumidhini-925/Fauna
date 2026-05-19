import numpy as np
import vnoise
import random

# 1. Map Dimensions
MAP_WIDTH = 50
MAP_HEIGHT = 30

# 2. Perlin Noise Parameters (The variables that shape your world)
SCALE = 15.0 

def generate_wilderness_map(seed):
    # Create an empty 2D grid
    grid = np.zeros((MAP_HEIGHT, MAP_WIDTH))
    
    # Initialize the pure-python noise generator
    # We use a hash of the seed string to give a random integer seed to the generator
    noise_generator = vnoise.Noise(seed=hash(seed) % 100000)
    
    # Introduce random offsets based on our seed so every world is unique
    random.seed(seed)
    offset_x = random.uniform(0, 10000)
    offset_y = random.uniform(0, 10000)
    
    for y in range(MAP_HEIGHT):
        for x in range(MAP_WIDTH):
            # Calculate coordinates normalized by scale and shifted by our seed offset
            nx = (x / SCALE) + offset_x
            ny = (y / SCALE) + offset_y
            
            # vnoise.noise2 returns a value between -1.0 and 1.0
            noise_val = noise_generator.noise2(nx, ny)
            
            # Normalize the value to a clean 0.0 to 1.0 range
            grid[y][x] = (noise_val + 1.0) / 2.0
            
    return grid

def render_terminal_map(grid):
    """Translates the mathematical grid into environmental visual tiles"""
    for y in range(MAP_HEIGHT):
        row_string = ""
        for x in range(MAP_WIDTH):
            val = grid[y][x]
            
            # Map thresholding rules
            if val < 0.35:
                row_string += "🟦"  # Ocean / Water
            elif val < 0.42:
                row_string += "🟨"  # Beach / Sand
            elif val < 0.65:
                row_string += "🟩"  # Plains / Grassland
            elif val < 0.80:
                row_string += "🌲"  # Deep Forest
            else:
                row_string += "⛰️"  # Mountains / Peaks
                
        print(row_string)

if __name__ == "__main__":
    # Give your world a custom text seed
    world_seed = "Adventure_Time_2026"
    
    print(f"Generating World with Seed: '{world_seed}'...\n")
    world_grid = generate_wilderness_map(world_seed)
    render_terminal_map(world_grid)