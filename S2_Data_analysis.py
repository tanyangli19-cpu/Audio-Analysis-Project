import os               # for file and directory operations
import pandas as pd     # for data manipulation and CSV handling
import numpy as np      # for numerical computations
import glob             # for file pattern matching
import soundfile as sf  # for audio file writing
import json             # for saving features as JSON
# ==============================================================================

## Core constants for the DSP analysis.

# FFT size
SAMPLES_SIZE = 2048
# Amplitude threshold for trimming silence
SILENCE_THRESHOLD = 0.0001
# Sampling Rate Constant (48000 Hertz)from previous stage S1.3
SR = 48000
# CSV file input directory from previous stage S1.3
CSV_INPUT_FOLDER = 'csv_data'
# Synthetic audio output directory
SYNTH_OUTPUT_FOLDER = 'synth_audio_output'

# Features obtained from initial definition
# This can be subsequently applied to image mapping.
BANDS = {
    'bass': (60, 250),           
    'mid': (250, 4000),          
    'high': (4000, 20000)        
}
# ==============================================================================

## Data process part

def load_and_clean(filename, csv_dir1): # Clean 0
    file_path = os.path.join(csv_dir1, f'{filename}.csv')
    
    # Load amplitude from CSV
    audio_data = pd.read_csv(file_path)['amplitude'].values
    
    # Direct Current Offset Removal
    # New array = Original array - Average of the original array
    # This ensured that the average value of the new array is 0.
    audio_data = audio_data - np.mean(audio_data)
    
    # Normalization
    # Scale the audio data to the range [-1, 1]
    max_data = np.max(np.abs(audio_data))
    if max_data != 0:
        audio_data = audio_data / max_data
        
    # Trim Leading Silence
    valid_data = np.where(np.abs(audio_data) > SILENCE_THRESHOLD)
    
    if valid_data and valid_data[0].size > 0: # Check if there is any valid data
        start_index = valid_data[0][0]        # First index above threshold
        audio_data = audio_data[start_index:] # Trim leading silence
        print(f"successfully loaded and trimmed: {filename}.csv")
    else:
        print("Can not trim silence, data may be silent throughout.")
        
    return audio_data


def calculate_band_power(psd, freqs, band_range): 
    # psd: power spectral density, freqs: frequency bins, band: (low, high)
    # Within the upper and lower limits
    index_band = np.logical_and(freqs >= band_range[0], freqs <= band_range[1])
    return np.mean(psd[index_band])

# I want to say this part is really difficult; don't get bogged down in the mathematical calculations.
# Imagine it as an assembly line processing sound as a product.
def get_features_and_synth(chunk, fs): 
    # chunk: audio data block
    # fs: sampling frequency
    
    # Spectrum: The representation of a time-domain signal in the frequency domain
    # Obtain detailed sound data
    spectrum = np.fft.fft(chunk) # np.fft.fft: Fast Fourier Transform
    
    frequencies = np.fft.fftfreq(SAMPLES_SIZE, d=1/fs) # Obtain frequency bins
    styled_spectrum = spectrum.copy() # Create a copy for styling
    
    ## Option 01: Calm Sound 
    # Remove frequencies above 15 kHz
    # The following content can be used without comments (remove #)
    # Remeber to comment Option 02 if you want to use Option 01
    Remove_high = np.where(np.abs(frequencies) > 15000)
    styled_spectrum[Remove_high] = 0 # Boolean assignment

    #--------------------------------------------------------------
    ## Option 02: Clear vocals
    # Keep 1 kHz to 5 kHz frequencies, remove others
    # keep_low_limit = 1000
    # keep_high_limit = 5000
    
    # find out all indices of frequencies to keep
    #keep_indices = np.logical_and(
        #np.abs(frequencies) >= keep_low_limit, 
        #np.abs(frequencies) <= keep_high_limit
    #)
    
    # np.invert: Same like ! operator
    # Remove_indices = np.invert(keep_indices)
    # styled_spectrum[Remove_indices] = 0
    #--------------------------------------------------------------
    
    # IFFT inverse transform to get the stylized chunk
    synthetic_chunk = np.fft.ifft(styled_spectrum).real # np.fft.ifft: Inverse Fast Fourier Transform
    
    # Feature Extraction
    # RMS：Root Mean Square
    # mean： Average value， sqrt： Square root
    rms = np.sqrt(np.mean(synthetic_chunk**2)) 
    
    # The result of FFT is symmetrical
    # Only need to take the absolute value of the first half.
    magnitude_spectrum = np.abs(styled_spectrum[:SAMPLES_SIZE // 2])
    freqs = np.fft.fftfreq(SAMPLES_SIZE, d=1/fs)[:SAMPLES_SIZE // 2]  # freqs: frequency bins
    
    band_powers = {} # Dictionary to store band powers
    for band_name, band_range in BANDS.items(): 
        power = calculate_band_power(magnitude_spectrum, freqs, band_range)
        band_powers[band_name] = power
    
    # Return feature dictionary and synthetic chunk
    return {
        'rms': rms, 
        'bass_power': band_powers.get('bass', 0), # Default to 0 if not found
        'mid_power': band_powers.get('mid', 0),
        'high_power': band_powers.get('high', 0), 
    }, synthetic_chunk
# ==============================================================================


## Main runner part !!!!!!!!!!

def run_project(csv_dir=CSV_INPUT_FOLDER, fs=SR):

    all_features = {} # Initialize master feature dictionary
    
    # Ensure synthetic audio output directory exists
    os.makedirs(SYNTH_OUTPUT_FOLDER, exist_ok=True)
    
    # Find all CSV files
    csv_files = glob.glob(os.path.join(csv_dir, '*.csv'))
    
    if not csv_files:
        print(f"Wrong: No CSV files found in directory {csv_dir}.")
        return all_features

    for csv_path in csv_files:
        # Extract filename from path
        filename = os.path.splitext(os.path.basename(csv_path))[0]
        # 1. basename 2. splitext 3. [0]
        
        print(f"processing file: {filename}.csv") # Process each file
        
        feature_history = [] # Store all frame features for current file
        synthetic_audio = [] # Collect all synthetic chunks

        try:
            # Load and remove silence
            audio_data = load_and_clean(filename, csv_dir)
            
            if audio_data.size < SAMPLES_SIZE: # Special case: audio data too short
                 print("The audio data is too short for processing. Skipping this file.") 
                 continue
            
            # Chunk processing of audio data)
            frame_count = 0
            for i in range(0, len(audio_data)-SAMPLES_SIZE, SAMPLES_SIZE): 
                # len(audio_data) - SAMPLES_SIZE to avoid incomplete chunk at the end
                chunk = audio_data[i: i+SAMPLES_SIZE] # Extract chunk
                
                # Get features and synth chunk
                features, synth_chunk = get_features_and_synth(chunk, fs)
                
                # Store features and synthetic audio
                features['frame'] = frame_count
                feature_history.append(features)
                synthetic_audio.append(synth_chunk)
                frame_count += 1
                
            # Saving Results
            # Concatenate and save synthetic audio file
            finally_synthetic_audio = np.concatenate(synthetic_audio) 
            synth_path = os.path.join(SYNTH_OUTPUT_FOLDER, f'{filename}_synth.wav')
              # import soundfile as sf
            sf.write(synth_path, finally_synthetic_audio, fs)  # WAV file output
            print(f"successfully saved synthetic audio: {synth_path}")
            
            # Store feature history
            all_features[filename] = feature_history
            print(f"successfully processed file: {filename}.csv")
            
        except FileNotFoundError:
            print(f"Wrong: File {filename}.csv not found in directory {csv_dir}.")
        except Exception as e:
            print(f"Wrong: An error occurred while processing {filename}.csv: {e}")
            
    return all_features
# ==============================================================================

##  Main execution part

if __name__ == '__main__':
    
    print("Active Stage: S2_Data_analysis.py")

    # Run all file analysis and get the feature dictionary
    project_features = run_project()
    print("All files processed. Feature extraction complete.")

# Save features to JSON file for future use
if project_features:
    FEATURES_FILE = 'analysis_features.json'
    
    try:
        with open(FEATURES_FILE, 'w') as f:
            json.dump(project_features, f, indent=4)
        
        print(f"successfully saved features to {FEATURES_FILE}")
        
    except Exception as e:
        print(f"wrong: An error occurred while saving features to {FEATURES_FILE}: {e}")

# Next steps is visualization in S3.
# The current result is still cheers; I'm trying to adjust the timbre in the chunk_process.
# The option 02 focuses on vocal clarity, while option 01 aims for a calmer sound.
# Can switch between them by commenting/uncommenting the respective sections