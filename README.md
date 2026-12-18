# SDR radar on a USRP X410

I built an FMCW radar experiment around a software-defined radio. The operator display below shows why detecting motion and following one object over time are separate engineering problems.

## Portfolio viewer 1.0

Build a standalone Polish replay with Python, NumPy and Node.js 18+ using the five-trial lab export. Keep operator_x410.py and showcase.html next to showcase.py. The generator reuses the 2D Kalman code from the local operator template. It reads JSON from the input without executing the input page.

```sh
python3 showcase.py X410-Lab-v010.html X410-v1.html
python3 test_showcase.py X410-v1.html
```

Open the output locally. The test requires Playwright Chromium and optionally accepts a Chromium executable as its second argument. The viewer embeds quantized maps at ±150 Hz and precomputed track estimates. It omits IQ, source names and lab controls. It still includes measurement data and needs review before publication. Time starts at a representative frame. Select a track or use the scene view. The lower plot uses a three-bin gate and leaves prediction gaps blank.

![Measured range versus time with detections and tracks. A strong return slopes down towards the radar.](range-time.webp)

**Read from left to right.** Around 69 s, a bright return lies near 32 m. Around 73 s, the sloping feature reaches roughly 12 m. This suggests an average range rate near −5 m/s over that interval. The image alone cannot identify the object or prove continuity of a track ID.

| Layer | What it tells you |
|---|---|
| Background | How echo intensity varies with time and range |
| Points | Where the processing chain reported detections |
| Coloured lines | Which observations the tracker associated over time |
| COAST | The tracker retained a track through a missed update |

## Run the interactive lab

Download the repository ZIP, extract it and open **index.html** in a browser. Everything runs locally. No installation, server or radio is required.

![Interactive lab paused during a synthetic dropout](preview.png)

1. Start at 6.2 s. The tone has disappeared, but the predicted track continues.
2. Move **Hold time** from 0.9 to 0.3 s. The same frame now reports LOST.
3. Reset and press Play. Watch the measurement return at 6.6 s. Raise the threshold to −2 dB and compare the update count.

The X410 tab opens the original static screenshot. Only the synthetic tab processes samples. [Processing details and test cases](processing.md) · [Signal model](signal.js) · [Browser UI](view.js)

## Minimal Python example

Run `python3 demo.py` with Python 3.9+ and open `demo.svg`. The example uses a synthetic trajectory and a constant-velocity prediction. Change the missing sample or the speed to see how prediction differs from measurement. No radio or external dependencies are required.

![Synthetic measurements and predicted gap](demo.svg)

The screenshot comes from the hardware project. The demo illustrates one concept independently. It does not reproduce the acquisition software or estimate performance from the screenshot.

[Polski opis eksperymentu](article-pl.md) · [Related Python imaging simulation](https://github.com/MichalMichal97/isar-mimo-simulation)

## Replay a local G4 field recording

Open **replay.html** to compare range–time and range–Doppler maps. This viewer needs local JSON files. It does not send files to a server. The interactive synthetic example in **index.html** runs without any capture.

With Python 3.9+ and NumPy installed, run the following for separate single-channel, headerless G4 SC16 files. Choose fresh output filenames.

```sh
python3 test_g4.py
python3 export_g4.py capture_rx0.dat rx0.json
python3 export_g4.py capture_rx1.dat rx1.json
```

Select both JSON files together in the viewer. Use only a verified pair from the same run. Equal length alone cannot establish synchronisation. Neither raw recordings nor derived measurement arrays are distributed here.

**Signal contract.** Interleaved little-endian signed int16 I,Q per channel, 3.84 MS/s, 384 samples per chirp starting at sample zero, 100 µs PRI, nominal 200 MHz sweep. Check metadata externally. The program cannot infer settings from headerless samples. Dual-channel multiplexed streams and four-product FDM captures require different readers.

**Processing.** Each 100 ms block contains 1000 chirps. A Hann-windowed range FFT retains bins −1 through −96 in increasing absolute order. The left panel shows RMS magnitude over chirps. The right panel subtracts the complex mean per bin before a Hann-windowed slow-time FFT and retains −250 to +250 Hz. Both FFTs use coherent gain correction. Values reference a full-scale complex tone and are rounded to 1 dB. The panels use separate colour scales. No path delay correction or target classification is applied.

The exporter omits an incomplete final block, accepts up to 600 full frames and stores magnitudes only. Derived maps still contain measurement information. Keep them local unless cleared for release.

## Walking trials · September 2026

Run `python3 walk.py` from a writable directory with NumPy installed. It looks in ~/x410_recordings/field_truth_v0 for the September 22 radial and static trials. Use `python3 walk.py --all --out gallery.html` to include nine more named X410-1000 walks in ~/x410_recordings. An optional positional argument replaces that root. Output files are created exclusively. Open the generated HTML offline. It contains derived magnitudes and filenames. Keep it private.

This reader assumes interleaved little-endian I0,Q0,I1,Q1, 3072 samples per chirp, 3.84 MS/s and a nominal 200 MHz sweep. Filenames are a selection aid only. Verify parameters before interpreting other sessions. Only RX0 is used. Incomplete final 100-chirp blocks are omitted. Run `python3 test_walk.py` for a synthetic channel, range and Doppler check.

Each 80 ms frame uses Hann windows, negative range bins and complex slow-time mean removal. The upper map takes the maximum over nonzero Doppler bins within ±150 Hz. The lower map takes the maximum across range bins 5–147. Magnitudes are quantized to 1 dB. Brightness adapts per recording. The overlay selects up to six peaks per frame from bin 5 onward. It joins adjacent frames within one range bin without persistent IDs. It is an exploratory display, not a validated person detector. The September 22 schedule is a protocol annotation, not a time alignment measurement.

### Curated range–time comparison

After running `python3 walk.py --all`, run `python3 gallery.py X410-walk.html` in a fresh output directory with SciPy and Matplotlib installed. This writes Marsz-X410.html (five trials) and Marsz-X410.png (paired comparisons). The script requires the September trials listed in gallery.py. Treat both outputs as private measurement products.

The range-rate estimates use a Theil–Sen slope on the strongest range bin per frame in manually selected intervals (25–70, 30–75 and 65–100 m). Reported endpoints are fitted values. The slope is a range rate, not a Doppler measurement. Competing echoes can shift the selected maximum. No ground-truth speed was supplied.

## Operator replay

Run `python3 operator_x410.py` with NumPy to build X410-Operator-RD.html from five original September trials in ~/x410_recordings. Supply --root for another directory. Alternatively, `python3 operator_x410.py --gallery X410-walk.html --out X410-Operator.html` reads an existing local projection gallery. The joint range–Doppler panel is available only with raw input. No external resources are required after generation. The HTML embeds derived data and source filenames. Keep it and exported CSVs private.

The raw reader uses the same RX0 and Hann processing as walk.py. It keeps all 100 Doppler bins (−625 to +612.5 Hz, DC blanked) and 147 negative range bins. The projections use ±150 Hz. Input dimensions and filenames alone cannot validate calibration. Run `python3 test_operator.py` to check a synthetic tone at range bin 42, +37.5 Hz.

The amber profile curve combines a one-dimensional CA-CFAR threshold on mean linear power with an empirical per-range background floor. No calibrated false-alarm rate is implied. Greedy nearest-neighbour assignment within 1.2 m feeds an alpha-beta filter (0.42, 0.055), capped at ±4 m/s. Three updates confirm an ID. Missed observations use prediction until the selected hold expires. CSV includes all confirmed tracks and predictions over the complete recording, including outside the viewport. Other reflectors may receive separate IDs. Continuous IDs are not proof of correct association.

### Comparing detection modes (0.6)

Rebuild an existing operator export with `python3 operator_x410.py --gallery X410-Operator-RD.html --out replay-v06.html`. The loader reads JSON without executing input scripts. Use only your own exports. Projection-only inputs support 1D. With RD data the default 1D mode also displays the strongest Doppler bin at each detected range. This frequency does not enter 1D association.

2D tests ±150 Hz, excluding DC, with the same range limits and background floor. The CA reference is an 11 Doppler × 17 range rectangle minus a 3 × 5 guard region and the DC row. Eight-connected components contribute their strongest bin. Greedy assignment requires range error ≤1.2 m and frequency difference ≤37.5 Hz, sorting by distance in metres plus 0.015 times absolute frequency difference in Hz. Coast rows omit frequency. Range rate remains the alpha-beta state.

On the five September recordings with defaults (10 dB, 12 dB above background, 6 missed frames), the longest confirmed ID including predictions lasted 285/112, 285/285, 285/285, 122/122 and 0/0 frames respectively (1D/2D). These are continuity diagnostics, not accuracy estimates. The paired empty recording also supplies the background. The 2D approach track fragmented, so 1D remains the default.

### Tracker benchmark (0.7)

The detector and tracker selectors are independent. Default is 1D + Kalman. Select 2D for a joint range and velocity update. The previous alpha-beta path is retained for comparison. Kalman uses a constant velocity model, random interval acceleration (1.8 m/s² RMS), assumed independent errors (0.35 m and 0.55 m/s RMS) and nominal 99% innovation gates (6.635 or 9.21). Velocity observations use −c fD/(2 fc) for fc = 3.2 GHz. Confirmed tracks have assignment priority. Three hits within four initial frames confirm a candidate, two consecutive misses retire tentative tracks. Six consecutive misses are allowed after confirmation by default. These are engineering settings, not measured error distributions.

With Python Playwright and its Chromium installed, run `python3 benchmark.py X410-RD-07.html > X410-comparison.csv` using the regenerated page. Alternatively pass --chromium with a local Chromium executable. Use only a trusted local page. The benchmark checks finite estimates, covariance positivity and the coast limit. Columns count unique confirmed IDs, longest ID in frames including predictions, frames with multiple tracks, total predicted track updates, maximum consecutive misses, frames with any matched confirmed track and median velocity on matched updates of the longest ID (m/s).

In the approach trial, 2D Kalman increased longest ID length from 112 to 285 frames, with three predictions on that ID. Frames with multiple IDs increased from 220 to 233. This comparison changes the assignment and lifecycle as well as filtering. Correct identity and independent false-alarm performance remain unverified.

### Track inspection (0.8)

Select an ID from the timeline, table or list. The longest-track shortcut counts coast frames. Solo filters the displayed tracks and CSV, without changing detector output or the underlying multi-target association. The ID stays selected outside its lifetime. A recording, tracker, detector or threshold change clears the selection. Range and velocity plots use the selected lifetime. The band is one model standard deviation from the Kalman covariance, not measured error.

The nearest-range button seeks the smallest absolute difference in filtered range between the selected track and another simultaneously updated ID, excluding coast. It does not measure physical separation. Doppler highlights are suppressed during prediction. Compare runs the available configurations at current thresholds without replacing the active tracks.

Run `python3 test_inspector.py X410-RD-v08.html` with the five-trial export and Playwright Chromium. Optional second argument selects a Chromium executable.

### Track-gated Doppler (0.9)

With full RD data, choose a confirmed ID to see the scene and a moving gate on the same dBFS scale. For each of 49 frequency bins from −300 to +300 Hz the viewer takes the maximum over range bins 5–147 and separately over the nearest track bin ±0–3 cells within that domain. DC was blanked upstream. Grey columns denote missed updates in the gate. Click either map to seek. PNG includes the entire selected lifetime.

The temporal feature is the power-weighted standard deviation of nonzero Doppler frequencies after the range maximum. It can reflect other scatterers, noise and gate motion. Subtract the mean of valid samples, apply a Hann taper and leave missing samples at zero after centering. Report the strongest DFT bin from 0.5 to 4 Hz for the full lifetime and each half, requiring 50 frames and 75% coverage per segment. Peaks are exploratory, without a significance test or independent step annotations.

Run `python3 test_micro.py X410-RD-v09.html` with Playwright and an optional Chromium path. The default opens without selection. Choose 2D and the longest ID to reproduce the approach example.

### Optional lab and narrow preview (0.10)

Run from this directory with a local five-trial operator export. Use fresh output names.

```sh
python3 operator_x410.py --gallery X410-RD-v09.html --lab --out X410-Lab-v010.html
python3 operator_x410.py --gallery X410-RD-v09.html --mini --out X410-Marsz.html
```

The standard build omits the lab. The mini template is specific to the September 15 approach and embeds only the 287 × 147 range–time magnitude matrix. It still contains measurement results. Review before sharing. The optional --trial argument selects one capture for the standard or lab builds. Without the September 22 static reference, the radial trial uses the per-recording P30 background.

The lab reads a local file slice of 2,457,600 bytes per snapshot (100 chirps). It checks filename, frame count and alignment, not file identity. The browser computes selected DFT bins with coherent window normalization. Range uses negative frequency bins, Doppler uses signed indices −50 to 49. The numerical comparison uses quantized dBFS at the selected range excluding DC. The synthetic exercise contains stationary and +37.5 Hz tones in bin 42. The upper lab controls operate on a frozen frame and do not rerun downstream tracking. The remaining panels use the embedded recording.

Run python3 test_lab.py with optional Chromium executable path to exercise the browser reader against a generated two-channel fixture.
