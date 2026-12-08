import csv
from datetime import datetime

from eindfeest.diode_experiment import DiodeExperiment
from eindfeest.arduino_device import ArduinoVISADevice, list_resources


import librosa as lib
import matplotlib.pyplot as plt
import numpy as np
import pyaudio as pa
import pyvisa as pv
import keyboard as kb
import scipy as sp
import sounddevice as sd  #This one records audio from microphone, and we set our microphone to stereo mix so that it plays whatever our laptop plays

sample_rate = 44100 #Hz
block_size = 1024 #number of samples per block, higher = better frequency resolution, lower = better time resolution
device_id = sd.default.device[0] #default input device, set to stereo-mix in sound settings
output_file = "audio_data.csv" #Save audio date


def audio_callback(indata, frames, time, status):
    """Callback function for audio input."""
    global latest_spectrum, latest_dominant_frequency

    if status:
        print(status)

    #Convert stereo to mono by taking the first channel
    mono_audio = indata[:,0]

    #Reduce spectral leakage
    windowed_audio = mono_audio * np.hanning(len(mono_audio))

    #Compute Fast Fourier Transform (FFT)
    fft_magnitudes = np.abs(np.fft.rfft(windowed_audio))
    fft_frequencies = np.fft.rfftfreq(len(windowed_audio), 1/sample_rate)
    latest_spectrum = (fft_frequencies, fft_magnitudes)

    #Find dominant frequency
    peak_index = np.argmax(fft_magnitudes)
    dominant_frequency = fft_frequencies[peak_index]
    latest_dominant_frequency = dominant_frequency
    dominant_magnitude = fft_magnitudes[peak_index]
    global latest_dominant_magnitude
    latest_dominant_magnitude = int(1023 * dominant_magnitude)

    #Filter out background noise
    if fft_magnitudes[peak_index] > 1:
        print(f"Dominant frequency: {dominant_frequency:.2f} Hz, Magnitude: {fft_magnitudes[peak_index]:.2f}. Press 'q' to stop.")

    #Reset frequencies
    with open(output_file, 'w') as file:
        pass

    with open(output_file, mode='a', newline='') as file:
        writer = csv.writer(file)
        if file.tell() == 0:
            writer.writerow(["Timestamp", "Dominant Frequency (Hz)", "Magnitude"])
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        writer.writerow([timestamp, dominant_frequency, fft_magnitudes[peak_index]])


    #Stream audio from laptop
with sd.InputStream(device=device_id, channels = 1, samplerate=sample_rate, blocksize=block_size, callback=audio_callback):
    print("Listening for audio. 'q' to stop.")
    device1 = ArduinoVISADevice('ASRL5::INSTR')
    while True:
            sd.sleep(100) #Keep stream open
            if kb.is_pressed("q"):
                print("Stopping stream.")
                break
            if latest_dominant_frequency is None:
                continue


            
            if latest_dominant_frequency > 200 and latest_dominant_frequency < 3000:
                print(device1.set_output_value(latest_dominant_magnitude, verbose=False))