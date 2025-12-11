import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import lfilter
from scipy.io import wavfile
import os  # Added for directory handling

# Hamming window function
def hamming(N):
    n = np.arange(N)
    return 0.54 - 0.46 * np.cos(2 * np.pi * n / (N - 1))

def extract_formants_lpc(audio, sr, lpc_order=12):
    
    # Step 1: Pre-emphasis (boost high frequencies)
    pre_emphasis = 0.97
    emphasized = np.append(audio[0], audio[1:] - pre_emphasis * audio[:-1])
    
    # Step 2: Apply Hamming window to reduce edge effects
    windowed = emphasized * hamming(len(emphasized))
    
    # Step 3: Calculate autocorrelation
    autocorr = np.correlate(windowed, windowed, mode='full')
    autocorr = autocorr[len(autocorr)//2:]
    
    # Step 4: Solve Levinson-Durbin to get LPC coefficients
    lpc_coeffs = levinson_durbin(autocorr, lpc_order)
    
    # Step 5: Find roots of LPC polynomial
    roots = np.roots(lpc_coeffs)
    
    # Step 6: Keep only roots inside unit circle (stable poles)
    roots = roots[np.abs(roots) < 1]
    
    # Step 7: Convert roots to angles and then to frequencies
    angles = np.arctan2(np.imag(roots), np.real(roots))
    
    # Step 8: Convert angles to Hz and keep positive frequencies
    formants = sorted(angles[angles > 0] * sr / (2 * np.pi))
    
    return formants[:4]  # Return first 4 formants

def levinson_durbin(r, order):
    a = np.zeros(order + 1)
    a[0] = 1.0
    e = r[0]
    
    for i in range(1, order + 1):
        lambda_val = -np.sum(a[:i] * r[i:0:-1]) / e
        a[1:i+1] += lambda_val * a[i-1::-1]
        a[i] = lambda_val
        e *= (1 - lambda_val**2)
    
    return a

def record_and_analyze_vowel(vowel_name, audio_data, sr):
    print(f"\n{'='*50}")
    print(f"Analyzing vowel: /{vowel_name}/")
    print(f"{'='*50}")
    
    # Extract a stable segment (middle portion)
    start = len(audio_data) // 3
    end = 2 * len(audio_data) // 3
    segment = audio_data[start:end]
    
    # Extract formants
    formants = extract_formants_lpc(segment, sr, lpc_order=12)
    
    # Display results
    print(f"Detected Formants (Hz):")
    for i, f in enumerate(formants[:3], 1):
        print(f"  F{i}: {f:.1f} Hz")
    
    # Plot
    plt.figure(figsize=(12, 4))
    
    # Plot waveform
    plt.subplot(1, 2, 1)
    time = np.arange(len(segment)) / sr
    plt.plot(time, segment)
    plt.title(f'Vowel /{vowel_name}/ Waveform')
    plt.xlabel('Time (s)')
    plt.ylabel('Amplitude')
    plt.grid(True, alpha=0.3)
    
    # Plot formants on spectrum
    plt.subplot(1, 2, 2)
    from scipy.signal import welch
    freqs, psd = welch(segment, sr, nperseg=1024)
    plt.plot(freqs, 10*np.log10(psd))
    for i, f in enumerate(formants[:3], 1):
        plt.axvline(f, color='red', linestyle='--', label=f'F{i}={f:.0f}Hz')
    plt.title(f'Spectrum with Formants')
    plt.xlabel('Frequency (Hz)')
    plt.ylabel('Power (dB)')
    plt.xlim(0, 4000)
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.show()
    
    return formants

# Main execution
if __name__ == "__main__":
    print("FORMANT EXTRACTION USING LPC")

 # AUTO-CHANGE to script's directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    print(f"Working directory: {script_dir}")
    
    # DEBUG: Show files in directory
    print(f"\nWAV files in current directory:")
    wav_files = [f for f in os.listdir('.') if f.endswith('.wav')]
    if wav_files:
        for file in wav_files:
            print(f"  ✓ {file}")
    else:
        print("  ⚠ No .wav files found!")
    print()
    
    # Define vowels to analyze
    vowels = ['a', 'i', 'u']
    
    # Analyze each vowel
    for vowel in vowels:
        try:
            # Load WAV file
            filename = f'vowel_{vowel}.wav'
            sr, audio = wavfile.read(filename)
            
            # Convert to mono if stereo
            if len(audio.shape) > 1:
                audio = audio[:, 0]
            
            # Normalize audio to range [-1, 1]
            audio = audio.astype(float)
            audio = audio / np.max(np.abs(audio))
            
            # Analyze the vowel
            record_and_analyze_vowel(vowel, audio, sr)
            
        except FileNotFoundError:
            print(f"\nError: File '{filename}' not found!")
            print(f"Please record vowel /{vowel}/ and save it as '{filename}'")
        except Exception as e:
            print(f"\nError processing vowel /{vowel}/: {str(e)}")
    print("Analysis Complete!")