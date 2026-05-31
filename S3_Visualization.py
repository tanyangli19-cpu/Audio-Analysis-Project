import os           # for file and directory operations
import json         # for loading feature data
import numpy as np      # for numerical computations
import matplotlib.pyplot as plt # for Matplotlib plotting
import matplotlib.animation as animation # for Matplotlib animation
# ==============================================================================

# Core Objective:
# I want to achieve what's described by the ancient Chinese saying:
# "Who possesses thunder in his heart yet remains calm on the surface is worthy of being a great general."
# 胸有惊雷而面如平湖者，可拜上将军
# This highlights the contrast between inner passion and outward composure.
# This saying is often used to describe Carlo Ancelotti, who is my favorite coach.
# Whether it's a game-winning goal or a comeback victory, he's always remarkably calm on the sidelines.
# Even though he must be incredibly excited inside, haha.
# The audio recorded comes from his coaching of the Brazilian national team during a match in London
# I am very fortunate to watch that game live in the stadium.

# In visualization
# RMS controls the ripple generation and expansion speed.
# Bass power controls the decay rate of the ripples.
# Choose bass because bass often represents the "heart" or "core" of music

# ==============================================================================

## Constants Definition

FEATURES_FILE = 'analysis_features.json' # from S2_Data_analysis.py

# Visualization Parameters
# Achieving ripple diffusion within a single window
BACKGROUND_COLOR = 'black'    
MAX_RIPPLE_RADIUS = 1.0      
RIPPLE_EXPANSION_RATE = 0.05  
RIPPLE_THRESHOLD = 0.05   # RMS threshold to generate a new ripple

# Unified SR and FFT Window Size - from S2_Data_analysis.py)
# SR = 48000, CHUNK_SIZE = 2048
# Original speed = (CHUNK_SIZE / SR) * 1000 ms = 42.67 ms
INTERVAL = 42.67 # 42.67*2 ≈ 86 ms, 2x slow motion

# ==============================================================================

# Loading feature data function form analysis features JSON file

def load_features(file_path=FEATURES_FILE):
    try:
        # Open the JSON file in read mode
        with open(file_path, 'r') as file:
            project_features = json.load(file)
        
        print(f"Successfully loaded feature data: {file_path}")
        return project_features
        
    except FileNotFoundError:
        print(f"Can not find the file: {file_path}. Please check the path.")
        return None
    
# ==============================================================================

## Ripple Mapping Function

# Aim to map bass power to ripple decay rate
def map_bass_to_decay(bass_power): 
    
    # Version 01: Direct mapping without RMS
    # For this version, the stronger the bass, the faster the decay.
    # It is a little strange because stronger bass usually means more persistence.
    # final_decay = bass_power*0.0001
    
    # Version 02: the stronger the bass, the slower the decay.
    # Uncomment below to use this version.
    BASE_DECAY_RATE = 0.04
    bass_persistence = bass_power * 0.15 
    final_decay = BASE_DECAY_RATE - bass_persistence
    
    # Ensure decay rate is safe and positive
    # The program crashed if this line was not added
    return np.clip(final_decay, 0.005, 0.1)

# ==============================================================================

## Animation Core

active_ripples = []     # Stores all active ripple objects
current_frame_index = 0
feature_list = []       # Stores all frame features for one file
fig = None              # Stores the Matplotlib figure object
ax = None               # Stores the Matplotlib axes object
ani = None              # Stores the animation object

def update_ripple_agent(i):
    
    global current_frame_index, active_ripples, ax, fig, ani

    def safe_stop_animation():
        if ani is not None and ani.event_source is not None:
            ani.event_source.stop()
        print("Animation finished. (Please close window manually)")
        return []
    
    # Check if we have run out of frames
    try:
        frame_features = feature_list[current_frame_index]
    except IndexError:
        return safe_stop_animation() # Stop animation safely when out of frames
        
    # Get current frame features
    visual_features = feature_list[current_frame_index] # Get features for the current frame
    rms = visual_features.get('rms', 0) 
    bass_power = visual_features.get('bass_power', 0)
    
    # Create new ripple if RMS exceeds threshold
    if rms > RIPPLE_THRESHOLD:
        
        color_fixed = 'white'  # Fixed color for ripples
        alpha_start = np.clip(rms * 2, 0.2, 0.8) # Starting alpha based on RMS
        
        circle = plt.Circle((0, 0), radius=0.001, color=color_fixed, alpha=alpha_start, 
                            fill=False, linewidth=2)  # Create ripple circle
        ax.add_patch(circle) 
        
        decay_rate = map_bass_to_decay(bass_power)  # Get decay rate from bass power
        
        active_ripples.append({
            'obj': circle, 
            'birth_rms': rms, # Use RMS to control expansion speed
            'alpha_decay_rate': decay_rate 
        })

    # The decay and propagation of existing ripples
    dead_ripples = [] 
    
    for ripple in list(active_ripples): # Iterate over a copy of the list
        
        # Next radius calculation
        # Expansion: Speed controlled by RMS
        current_radius = ripple['obj'].get_radius()
        new_radius = current_radius + RIPPLE_EXPANSION_RATE * ripple['birth_rms'] * 1.5
        ripple['obj'].set_radius(new_radius)
        
        # Decay: Speed controlled by bass_power
        current_alpha = ripple['obj'].get_alpha()
        new_alpha = current_alpha - ripple['alpha_decay_rate'] 
        ripple['obj'].set_alpha(new_alpha)

        # Center fixed at 0, 0, surface like a calm lake)
        ripple['obj'].center = (0, 0) 
        
        # Death check
        # Remove ripple if fully transparent or too large
        if new_alpha <= 0.01 or new_radius > MAX_RIPPLE_RADIUS*1.4: 
            dead_ripples.append(ripple)
            
    # Remove dead ripple objects
    for ripple in dead_ripples:
        ripple['obj'].remove() 
        active_ripples.remove(ripple)

    current_frame_index += 1
    return ax.patches

# ==============================================================================

## Visualization Launcher

def visualize_ripples(filename, feature_aim_file):

    global feature_list, current_frame_index, active_ripples, ax, fig, ani
    
    feature_list = feature_aim_file 
    current_frame_index = 0
    active_ripples = []
    
    # Set Figure
    fig, ax = plt.subplots(figsize=(8, 8)) 
    fig.patch.set_facecolor(BACKGROUND_COLOR) 

    # Set Axes
    ax.set_facecolor(BACKGROUND_COLOR) 
    ax.set_xlim(-MAX_RIPPLE_RADIUS*1.5, MAX_RIPPLE_RADIUS*1.5)
    ax.set_ylim(-MAX_RIPPLE_RADIUS*1.5, MAX_RIPPLE_RADIUS*1.5)
    ax.axis('off') # Turn off axes for cleaner look

    # Else settings
    ax.set_aspect('equal') # Keep circular aspect
    ax.set_title(f"Digital Agent: {filename}", color='white', fontsize=10) # Title

    # Start Animation
    # Adjust the interval for slow motion effect
    ani = animation.FuncAnimation(
        fig, 
        update_ripple_agent, 
        frames=len(feature_list) + 100, # Run enough frames for decay
        interval=INTERVAL, # Adjusted for slow motion
        repeat=False, # Run only once
    )
    
    
    plt.show() # Ohhhh yes
# ==============================================================================

## Main execution part

if __name__ == '__main__':
    
    all_features = load_features()
    
    # Select features for the aim file
    all_filenames = list(all_features.keys()) # Get all filenames

# ==============================================================================
    aim_filename = all_filenames[10] 
    # [?] Select the aim file for visualization, from 0 to 11
# ==============================================================================
    
    final_visualize = all_features[aim_filename] # Get its features
    visualize_ripples(aim_filename, final_visualize) # Launch visualization

# The end.
# The visualization did not use parameters from all four records.
# It only used RMS and bass power.
# Next, I will try to integrate all four audio features into the visualization.