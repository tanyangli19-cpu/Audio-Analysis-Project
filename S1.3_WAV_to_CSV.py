import os           # for file and directory operations
import glob         # for finding files matching a pattern
import soundfile as sf  # for reading WAV files
import pandas as pd     # for CSV formatting
import numpy as np      # for numerical operations


# WAV file input directory
WAV_FOLDER = 'Audio_origin' 
# CSV file output directory
CSV_FOLDER = 'csv_data'     

def create_csv_and_get_sr(wav_dir=WAV_FOLDER, csv_dir=CSV_FOLDER):
    # Passing WAV_FOLDER as the default parameter to the function improves code usability.
    print(f"starting WAV to CSV conversion from '{wav_dir}' to '{csv_dir}'")
    
    sr_config = {} 

    os.makedirs(csv_dir, exist_ok=True)
    wav_files = glob.glob(os.path.join(wav_dir, '*.wav'))

    if not wav_files:
        print(f"can not find any .wav files in '{wav_dir}'")
        return sr_config

    for audio_path in wav_files:
        try:
            base_name = os.path.splitext(os.path.basename(audio_path))[0] 
            #[0] Excludes file extensions (.wav)
            csv_path = os.path.join(csv_dir, f'{base_name}.csv')
            
            # Core Read Operation: Use soundfile
            data, samplerate = sf.read(audio_path, dtype='float32')
            # 32-bit floating-point format is the standard format for scientific computing.
            
            # Store the Sampling Rate in the dictionary
            sr_config[base_name] = samplerate
            
            # Handle Multichannel (if any), take only the first channel
            if data.ndim > 1:
                data = data[:, 0]
            
            # Convert to Pandas DataFrame and Export
            Am = pd.DataFrame({'amplitude': data})
            Am.to_csv(csv_path, index=False)
            
            print(f"successfully converted: '{audio_path}' to '{csv_path}' with SR={samplerate}")
            
        except Exception as e:
            print(f"Error processing file {audio_path}. Details: {e}")        
    return sr_config

if __name__ == "__main__":
    
    # Run WAV -> CSV conversion and capture the Sampling Rate configuration
    sr_config_data = create_csv_and_get_sr()
    
    if sr_config_data:
        print(sr_config_data)

# The printed results showed a consistent sampling rate of 44100 across all files.
# I realized it was because I forcibly changed the sampling rate during format conversion.
# Therefore, I decided to revert to the original WAV format for further processing.
# Latest results: 48000 for all files.
# That should mean the sampling on iPhones is consistent
