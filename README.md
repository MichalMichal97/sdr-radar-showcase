# SDR radar on a USRP X410

I built an FMCW radar experiment around a software-defined radio. The operator display below shows why detecting motion and following one object over time are separate engineering problems.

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
