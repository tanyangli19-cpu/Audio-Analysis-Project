import os           # for file and directory operations
import glob         # for finding files matching a pattern

# Ensure this path is where your converted WAV files are located
WAV_FOLDER = 'Audio_origin'

# The prefix I want to add
NEW_PREFIX = 'NatureSound_' 

def rename_wav_files():
    print(f"Rename WAV files in folder: {WAV_FOLDER}")
    
    # Find all .wav files
    wav_files = glob.glob(os.path.join(WAV_FOLDER, '*.wav'))

    if not wav_files:
        print("Warning: No .wav files found.")
        return 
    
    for old_path in wav_files:
        try:
            #Separate path, filename, and extension
            directory = os.path.dirname(old_path)

            # The original filename
            base_name = os.path.basename(old_path)    
            
            # Separates the name from the extension
            name_without_ext, extension = os.path.splitext(base_name) 
            
            # Construct the new filename
            new_name = NEW_PREFIX + name_without_ext + extension 
            
            new_path = os.path.join(directory, new_name)
            
            # Execute the rename operation
            os.rename(old_path, new_path)
            
            print(f"Renamed successfully: {base_name} -> {new_name}")
            
        except Exception as e:
            print(f"Error: Failed to process file {old_path}. Details: {e}")

    print("completed")

if __name__ == "__main__":
    rename_wav_files()

