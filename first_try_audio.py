import csv
from datetime import datetime

import librosa as lib
import numpy as np
import pyaudio as pa
import pyvisa as pv
import scipy as sp
import sounddevice as sd  #This one records audio from microphone, and we set our microphone to stereo mix so that it plays whatever our laptop plays

sample_rate = 44100 #Hz
block_size = 1024 #number of samples per block, higher = better frequency resolution, lower = better time resolution
device_id = sd.default.device[0] #default input device, set to stereo-mix in sound settings
output_file = "audio_data.csv" #Save audio date

with open(output_file, mode='w', newline='') as file:
    writer = csv.writer(file)
    writer.writerow(["Timestamp", "Dominant Frequency (Hz)", "Magnitude"])  # Write header

def audio_callback(indata, frames, time, status):
    """Callback function for audio input."""
    if status:
        print(status)

    #Convert stereo to mono by taking the first channel
    mono_audio = indata[:,0]

    #Reduce spectral leakage
    windowed_audio = mono_audio * np.hanning(len(mono_audio))

    #Compute Fast Fourier Transform (FFT)
    fft_magnitudes = np.abs(np.fft.rfft(windowed_audio))
    fft_frequencies = np.fft.rfftfreq(len(windowed_audio), 1/sample_rate)

    #Find dominant frequency
    peak_index = np.argmax(fft_magnitudes)
    dominant_frequency = fft_frequencies[peak_index]

    #Filter out background noise
    if fft_magnitudes[peak_index] > 1:
        print(f"Dominant frequency: {dominant_frequency:.2f} Hz, Magnitude: {fft_magnitudes[peak_index]:.2f}. Press CTRL+C to stop.")

#Stream audio from laptop
with sd.InputStream(device=device_id, channels = 1, samplerate=sample_rate, blocksize=block_size, callback=audio_callback):
    print("Listening for audio. Press CTRL+C to stop.")
    while True:
        sd.sleep(1000) #Keep stream open