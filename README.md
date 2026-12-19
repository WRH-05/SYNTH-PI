# SYNTH-PI

A keyboard-driven synth and live groovebox for Linux and Raspberry Pi. Python
turns keyboard input into MIDI; Pure Data or FluidSynth turns that MIDI into
sound. The project currently has three ways to play:

| Start with | Mode | What it offers |
| --- | --- | --- |
| `run.sh` | Synth workstation | Play notes, hold/drone, change synth parameters, and run a built-in sequence. |
| `run_techno.sh` | Techno groovebox | Control a 16-step riff and drum groove, change tempo feel, and perform live variations. |
| `jam.sh` | MIDI keyboard jam | Play notes and drum pads through FluidSynth, switch sounds, and toggle a drum beat. |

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

- `1`–`8`: choose a riff; `,` / `.`: transpose; `G`: generate a riff;
  `M`: mutate the current riff.
- `Space`, `C`, `H`, `S`, `E`, `A`: toggle drum and acid parts; `J` changes
  the kick groove and `Y` changes swing.
- Arrow keys adjust cutoff and drive; `D` changes delay; `R` records;
  `Q` exits.
- `B` holds a stutter roll, `T` holds the tape-stop effect, and `X` triggers
  an automatic build.

### MIDI keyboard jam (`jam.sh`)

- `A`–`K`: play notes; `Z` / `X`: move down / up an octave.
- `1`–`4`: trigger kick, snare, hi-hat, and clap; `Space`: toggle the beat.
- `Tab`: switch sound.

## Growing the musical range

The controllers already offer several riffs, grooves, presets, and live
effects. The most useful next step is to make them support more kinds of
musical ideas, not just add more sound effects:

1. **Scales and keys:** add selectable major, minor, pentatonic, blues, and
   modal scales, with a root-note control. Quantize generated notes to the
   chosen scale so riffs remain musically coherent.
2. **Harmony:** add chord modes and progressions, plus an arpeggiator. Make
   the same controls work across the workstation and groovebox.
3. **More rhythmic feels:** offer different meters and subdivisions, and
   provide reusable rhythm patterns beyond the current four-on-the-floor
   techno grooves.
4. **More ways to shape a phrase:** add sequence length, note duration,
   rests, accents, and phrase variation. Let players save and recall their
   own patterns instead of relying only on built-in riffs.
5. **More musical styles:** grow the preset patterns and grooves toward
   contrasting styles—such as breakbeat, ambient, synth-pop, and odd-meter
   experiments—while keeping them editable and mixable.

These are ideas for future development; the current controls and sounds are
described above.
