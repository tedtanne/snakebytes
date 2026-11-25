# Snake_Byte[15]: Fourier, Discrete and Fast Transformers
# House keeping library imports
import matplotlib.pyplot as plt
import numpy as np
from scipy import fftpack

# frequency in cycles per second or Hertz
Frequency = 20
# Sampling rate or the number of measurements per second
Sampling_Frequency = 100

# set up the signal space:
time = np.linspace(0, 2, 2 * Sampling_Frequency, endpoint=False)
signal = np.sin(Frequency * 2 * np.pi * time)

# plot the signal:
fig, ax = plt.subplots()
ax.plot(time, signal)
ax.set_xlabel('Time [seconds]')
ax.set_ylabel('Signal Amplitude')
fig.savefig("signal.png", dpi=120)

X_Hat = fftpack.fft(signal)
Frequency_Component = fftpack.fftfreq(len(signal)) * Sampling_Frequency

# plot frequency components of the signal:
fig, ax = plt.subplots()
ax.stem(Frequency_Component, np.abs(X_Hat))  # absolute value of spectrum
ax.set_xlabel('Frequency in Hertz [HZ] Of Transformed Signal')
ax.set_ylabel('Frequency Domain (Spectrum) Magnitude')
ax.set_xlim(-Sampling_Frequency / 2, Sampling_Frequency / 2)
ax.set_ylim(-5, 110)
fig.savefig("spectrum.png", dpi=120)

peak = abs(Frequency_Component[np.argmax(np.abs(X_Hat))])
print(f"spectral peak at {peak:.1f} Hz (signal was {Frequency} Hz)")
plt.show()
