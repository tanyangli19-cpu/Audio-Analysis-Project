import os           
import glob         
import librosa # Audio processing library
import pandas as pd # Data manipulation library
import numpy as np  # Numerical operations library

# Folder name for input M4A files
M4A_FOLDER = 'Audio_from_iphone' 
CSV_FOLDER = 'csv_data'  # Folder name for output CSV files

def convert_all_m4a_to_csv():
    print(f"Starting batch conversion for M4A files in '{M4A_FOLDER}'to CSV files in '{CSV_FOLDER}'...")
    
    # Ensure the CSV output folder exists
    os.makedirs(CSV_FOLDER, exist_ok=True)
    
    # Find all .m4a files in the input folder
    audio_files = glob.glob(os.path.join(M4A_FOLDER, '*.m4a'))

    # Check if any files were found
    if not audio_files:
        print(f"No .m4a files found in '{M4A_FOLDER}'.")
        return # Exit the function if no files are found

    # Iterate through each audio file found
    for audio_path in audio_files:
        try:
            base_name = os.path.splitext(os.path.basename(audio_path))[0]
            # Construct the output CSV file path
            csv_path = os.path.join(CSV_FOLDER, f'{base_name}.csv')
            
            # Use librosa.load to decode the M4A file
            # y: amplitude samples (NumPy array)
            # sr: sampling rate
            # mono=True: converts to single channel
            y, sr = librosa.load(audio_path, mono=True, sr=None)
            
            # Convert the amplitude array to a Pandas DataFrame
            df = pd.DataFrame({'amplitude': y})
            df.to_csv(csv_path, index=False)

            print(f"SUCCESS: Converted '{audio_path}' to '{csv_path}'")
            
        except Exception as warning:
            # Handle potential errors
            print(f"ERROR processing file {audio_path}. Details: {warning}")

    print(f"\n--- Batch conversion finished. CSV files saved to '{CSV_FOLDER}'. ---")

if __name__ == "__main__":
    convert_all_m4a_to_csv()

#Although a result was successfully obtained, the content was 0, so this approach was abandoned.
#Very sadly