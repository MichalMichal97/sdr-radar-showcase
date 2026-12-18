# What the lab computes

Each frame is a new synthetic complex beat signal. For sample n and frame i, the phase is 2π(53 − 0.35i)n/64. A deterministic generator adds independent draws for the real and imaginary noise components. Frames 59 through 65 contain noise alone. One bin represents one metre by design. Ten frames per second give a nominal slope of −3.5 m/s.

1. Apply a periodic Hann window and compute a 64-point complex DFT. Divide magnitudes by the window sum and convert to dB relative to a unit-amplitude tone centred on a bin.
2. Keep the strongest bin if it reaches the selected threshold. White points include candidates rejected by the tracker.
3. Accept the first candidate. Subsequently require a distance of at most three bins from the predicted range. Smooth speed in bins per frame with 25% weight on the latest observed slope.
4. Predict from the last accepted observation while the missed frame count stays within the hold setting. Expiry clears the track. The updates counter counts accepted measurements across all tracks through the cursor.

The full timeline stays visible. Each estimate uses only current and earlier frames. Changing settings recomputes the timeline from frame zero.

## Limits

The one-target exercise omits RF calibration, hardware timing, range–Doppler CFAR, clustering, multi-target association and antenna processing. Lower thresholds can turn a noise peak into a candidate. A long hold can prolong a false prediction. The display is unsuitable for estimating field detection probability or hardware latency.

## Regression checks

Run `node test.js` with Node.js 18 or later. At −10 dB with a 0.9 s hold, expect TRACK at 5.8 s, COAST for seven frames and TRACK again at 6.6 s. At 6.2 s a 0.3 s hold yields LOST. Verify that switching to the measured view pauses playback and that Reset returns to the initial settings.
