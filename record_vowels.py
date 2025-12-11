import sounddevice as sd
import scipy.io.wavfile as wavfile
import numpy as np

def record_vowel(vowel_name, duration=2, sample_rate=16000):
    """
    Record a vowel sound and save as WAV file
    
    Parameters:
    - vowel_name: name of vowel ('a', 'i', 'u')
    - duration: recording duration in seconds
    - sample_rate: sampling rate in Hz
    """
    print(f"\n{'='*50}")
    print(f"Recording vowel: /{vowel_name}/")
    print(f"{'='*50}")
    
    # Countdown
    print("Get ready...")
    for i in range(3, 0, -1):
        print(f"{i}...")
        sd.sleep(1000)  # Sleep for 1 second
    
    print(f"🎤 RECORDING NOW! Say '/{vowel_name}/' for {duration} seconds...")
    
    # Record audio
    recording = sd.rec(int(duration * sample_rate), 
                       samplerate=sample_rate, 
                       channels=1,  # Mono
                       dtype='float32')
    sd.wait()  # Wait until recording is finished
    
    print("✓ Recording finished!")
    
    # Convert to 16-bit PCM format
    recording = np.int16(recording * 32767)
    
    # Save to file
    filename = f'vowel_{vowel_name}.wav'
    wavfile.write(filename, sample_rate, recording)
    print(f"✓ Saved as '{filename}'")
    
    return filename

# Main execution
if __name__ == "__main__":
    print("\n" + "="*50)
    print("VOWEL RECORDING TOOL")
    print("="*50)
    print("\nInstructions:")
    print("- Speak clearly into your microphone")
    print("- Hold the vowel sound steady")
    print("- /a/ - like 'ahhh' in 'father'")
    print("- /i/ - like 'eee' in 'see'")
    print("- /u/ - like 'ooo' in 'boot'")
    
    # Record each vowel
    vowels = ['a', 'i', 'u']
    
    for vowel in vowels:
        
        input(f"\nPress ENTER when ready to record /{vowel}/...")
        record_vowel(vowel, duration=2, sample_rate=16000)
    
    print("\n" + "="*50)
    print("✓ All vowels recorded successfully!")
    print("You can now run the formant extraction script.")
    print("="*50)