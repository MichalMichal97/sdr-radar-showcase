# How a radar sees a person walking

I built an FMCW radar on a USRP X410 and recorded five field trials. In the first replay, a pedestrian approaches the radar from roughly 60 m to 31 m in 23 seconds. Follow the bright diagonal return to see how the range changes, then check the Doppler sign.

**[Open the live radar replay](https://michalmichal97.github.io/sdr-radar-showcase/)** · [Download the offline viewer (HTML, 8.1 MB)](https://raw.githubusercontent.com/MichalMichal97/sdr-radar-showcase/main/docs/index.html) · [Processing and tests](ENGINEERING.md) · [Polski opis](article-pl.md)

For offline use, save the HTML file as `index.html` and open it in a browser. If your browser displays source text, use **Save link as**. The Polish interface works offline on desktop and mobile. No radio, package installation or server is required.

[![X410 replay showing the approach at 8.88 seconds](docs/preview.png)](https://michalmichal97.github.io/sdr-radar-showcase/)

## Three things to try

1. **Podejście / approach.** Press Odtwórz or drag the time slider. The white circle links a range–time trace to a range–Doppler observation. Range rate is negative when the target approaches. This receiver convention gives positive Doppler.
2. **Odejście / departure.** Compare the opposite signs. Switch on Pozostałe ID to see competing tracks.
3. **Marsz z postojem / walk with a stop.** Select Cała scena around 20 seconds. Mean subtraction attenuates stationary echoes. An expired track can reappear under a different ID.

The other trials cover a distant walk and an empty reference scene. The latter was used to estimate background, so it is not an independent false-alarm test.

## From samples to replay

The measurement chain uses FMCW dechirping, range and Doppler transforms, 2D CA-CFAR, clustering and Kalman tracking. Each frame spans 80 ms. The viewer contains quantized RX0 magnitude maps (±150 Hz) and precomputed track estimates. The lower plot shows Doppler in a moving three-bin range gate when an ID is selected.

Distances are nominal. Track IDs are algorithm hypotheses. A continuous ID alone does not establish a person's identity. The replay contains no raw IQ or live connection to the radio.

## Explore the code

- [Build the viewer](showcase.py) and [run browser checks](test_showcase.py)
- [Read the processing and tracking code](operator_x410.py)
- [Try the synthetic example](index.html) after downloading the repository ZIP
- [Reproduction notes and input formats](ENGINEERING.md)

The browser viewer is self-contained. Rebuilding the field processing from scratch requires the original recordings, which are excluded from this repository.
