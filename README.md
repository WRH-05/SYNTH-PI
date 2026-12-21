# SYNTH-PI

A keyboard-driven synth and live groovebox for Linux and Raspberry Pi. Python
turns keyboard input into MIDI; Pure Data or FluidSynth turns that MIDI into
sound. The project currently has three ways to play:

| Start with | Mode | What it offers |
| --- | --- | --- |
| `run.sh` | Synth workstation | Play notes, hold/drone, change synth parameters, and run a built-in sequence. |
| `run_techno.sh` | Techno groovebox | Control a 16-step riff and drum groove, change tempo feel, and perform live variations. |
| `jam.sh` | MIDI keyboard jam | Play notes and drum pads through FluidSynth, switch sounds, and toggle a drum beat. |

## Listen

[Play the techno_live.wav recording](https://wrh-05.github.io/SYNTH-PI/)

The player is hosted on GitHub Pages. In the repository's **Settings → Pages**,
set the build and deployment source to **GitHub Actions**; the player deploys
when changes are pushed to `main`.

## What you need

- Linux (including Raspberry Pi OS), a keyboard, and working ALSA audio/MIDI.
- Python 3 with `evdev`, `mido`, and a MIDI backend such as `python-rtmidi`.
- Pure Data for the workstation and techno modes.
- FluidSynth and a General MIDI SoundFont for the MIDI keyboard jam mode.

The launch scripts currently expect the project to be located at `~/synth`.
From that directory, start a mode with `bash run.sh`, `bash run_techno.sh`, or
`bash jam.sh`. Connect the virtual MIDI output to the audio engine if it does
not connect automatically.

## Controls

### Synth workstation (`run.sh`)

- `A`–`K`: play notes; `Z` / `X`: move down / up an octave.
- `Space`: toggle hold mode; `P`: start / stop the built-in sequence.
- `1`–`6`: select a sound preset; arrow keys adjust filter and drive.
- `R`: start / stop recording.

### Techno groovebox (`run_techno.sh`)

- Starts in Phrygian with eight original, low-register industrial acid riffs.
- `1`–`8`: choose a riff; `,` / `.`: transpose; the terminal shows the
  transpose amount and resulting key.
- `N`: cycle minor pentatonic, natural minor, Dorian, Phrygian, and blues
  scales. `G` generates and `M` mutates a riff within the selected scale.
- `-` / `=`: lower / raise tempo by 2 BPM (60–200 BPM).
- `Space`, `C`, `H`, `S`, `E`, `A`: toggle kick, clap, hat, ride, gritty
  808 hit, and acid. `J` cycles five kick grooves; `Z` cycles Industrial,
  Half-Time, and Sparse patterns for the other drum parts; `Y` changes swing.
- `K` toggles acid and the other non-kick parts together.
- Arrow keys adjust cutoff and drive; `D` cycles echo send through
  0/30/60/80/100/120; `[` / `]` adjust the DJ bass cut. `R` records;
  `Q` exits.
- `B` holds a stutter roll, `T` holds the tape-stop effect, and `X` triggers
  an automatic build.
- `F1`–`F4`: queue Intro, Groove, Break, or Drop; the scene switches at the
  next four-bar boundary.
- `V` triggers the numbers-station sample; `I`, `P`, and `U` trigger the
  shortwave scan, your original Signalis-inspired recording, and steel impact.

Pure Data loads the `P` sample from `/home/wrh/synth/signalis_inspo.wav`;
keep the recording alongside the project in that installation directory. The
generated scan, beacon, and steel effects can be regenerated with
`python3 generate_techno_samples.py`.

### MIDI keyboard jam (`jam.sh`)

- `A`–`K`: play notes; `Z` / `X`: move down / up an octave.
- `1`–`4`: trigger kick, snare, hi-hat, and clap; `Space`: toggle the beat.
- `Tab`: switch sound.

## Growing the musical range

The techno mode now has scale-aware riff generation and mutation, selectable
scales, visible transposition, adjustable tempo, and four-bar scene changes.
The next musical upgrades worth exploring are:

1. **Harmony:** add chord beds or progressions that work with the selected
   scale, then let the acid line play against them.
2. **More rhythmic feels:** add editable subdivisions and patterns for
   breakbeat, half-time, and odd-meter experiments.
3. **Phrase building:** let players create variations, arrange scenes into
   longer sets, and save their own patterns.
4. **A synced visualizer:** build visuals from the sequencer's beat, step,
   pitch, and scene state so the visuals stay in time without analyzing the
   audio after the fact.
