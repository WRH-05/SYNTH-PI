# SYNTH-PI agent and contributor guide

## What this project is

SYNTH-PI is a keyboard-controlled synth and groovebox for Linux and Raspberry
Pi. Python programs read keyboard events and send MIDI. Pure Data or
FluidSynth receives that MIDI and generates audio. The project has three
separate modes:

| Launcher | Controller | Sound engine |
| --- | --- | --- |
| `run.sh` | `keys.py` | `synth.pd` |
| `run_techno.sh` | `techno.py` | `techno.pd` |
| `jam.sh` | `jam.py` | FluidSynth and a General MIDI SoundFont |

The launch scripts currently assume the project is installed at `~/synth`.
They use Linux-specific ALSA tools and keyboard input via `evdev`; they are not
Windows launchers.

## Files and responsibilities

- `keys.py`: workstation keyboard-to-MIDI mapping, playable notes, hold mode,
  built-in sequence, sound-control messages, and recording controls.
- `synth.pd`: workstation MIDI receiver and basic polyphonic synth, filter,
  drive, and recording patch.
- `techno.py`: techno keyboard input, 16-step clock, drum parts, riff/scale
  selection, transpose, scenes, performance effects, and MIDI output.
- `music.py`: scale definitions, drum-feel patterns, reusable scale building,
  quantization, random riff generation, mutation, and the built-in techno riffs.
- `techno.pd`: techno MIDI receiver, acid voice with a separate sub-bass layer,
  gritty synthesized 808 hit, drum synthesis, samples, effects, master output,
  and WAV recording.
- `jam.py`: keyboard notes, drum pads, sound selection, and a simple drum loop.
- `jam.sh`: starts the FluidSynth-based jam mode.
- `run.sh` and `run_techno.sh`: start Pure Data and their corresponding
  controller, connect MIDI, and clean up those child processes on exit.
- `generate_techno_samples.py`: deterministically generates the three original
  scan, beacon, and steel-impact WAV samples used in techno mode.
- `signalis_inspo.wav`: original broadcast-style recording triggered by `P` in
  techno mode; the Pd patch expects it at `/home/wrh/synth/signalis_inspo.wav`.
- `tests/test_music.py`: unit tests for scale-aware musical pattern helpers
  and built-in techno riff invariants.
- `eurorack.md`: hardware-controller ideas and MIDI/CV safety guidance; the
  ESP32 controller described there is a proposal, not an implemented feature.
- `README.md`: installation requirements and user-facing mode/control
  overview.

`numbers.wav` is the numbers-station sample. The other checked-in WAV files
include generated effects and example recordings (`recording.wav` and
`techno_live.wav`). Do not overwrite recordings as part of routine validation.

## Running the project

On a configured Linux or Raspberry Pi system, install Python 3, `evdev`,
`mido`, a Mido MIDI backend such as `python-rtmidi`, Pure Data, ALSA utilities,
and (for jam mode) FluidSynth plus a General MIDI SoundFont. From the expected
`~/synth` directory, launch with:

```sh
bash run.sh
bash run_techno.sh
bash jam.sh
```

The scripts expect a keyboard accessible through `/dev/input/by-id/*-event-kbd`
and may select the first matching device. Pure Data and the controller use
virtual MIDI ports; the scripts try to connect them with `aconnect`.

## Techno groovebox controls

- `1`–`8`: load one of the eight built-in riffs.
- `N`: move through Minor Pentatonic, Natural Minor, Dorian, Phrygian, and
  Blues; changing scale re-quantizes the active riff and preserves rests.
- `G` / `M`: generate a riff or mutate the active one in the current scale.
- `,` / `.`: transpose down/up by one semitone, bounded to ±12 semitones.
- `-` / `=`: change tempo by 2 BPM, bounded to 60–200 BPM.
- `Space`, `C`, `H`, `S`, `E`, `A`: toggle kick, clap, hat, ride, gritty
  808 hit, and acid. `K` toggles acid and the other non-kick parts together.
- `J`: cycle Straight 4/4, Half-Time Stomp, Double Rave, Industrial March,
  and Half-Time Pickup kick grooves. `Z`: cycle Industrial, Half-Time, and
  Sparse patterns for clap, hat, ride, and gritty 808. `Y`: cycle swing presets.
- Up/down arrows: raise/lower filter cutoff. Left/right arrows:
  lower/raise drive. `D`: cycle delay/echo send through
  0/30/60/80/100/120. `[` / `]`: lower/raise the DJ high-pass (bass cut).
- Hold `B` for a stutter roll; hold `T` for tape stop; `X` starts an automatic
  build. `O` flips the active riff's octave.
- `F1`–`F4`: queue Intro, Groove, Break, or Drop; apply at the next
  four-bar boundary.
- `F`: trigger the chord stab. `V`, `I`, `P`, and `U`: trigger the numbers,
  scan, beacon, and steel samples. `W`: toggle the siren.
- `R`: start/stop recording; `Q`: exit.

The techno mode starts with the Phrygian scale and a low-register riff. The
built-in riffs use C as their base root (MIDI note 36) and are original
patterns designed around sparse repetition and dark, close-interval tension.
Riffs 2, 6, and 8 retain their earlier versions. The notes are MIDI pitch
values; `0` means a rest.

## MIDI contract in techno mode

`techno.py` sends control changes to `techno.pd`:

| MIDI CC | Meaning |
| --- | --- |
| CC1 | Acid filter cutoff |
| CC2 | Overdrive |
| CC3 | Recording toggle (`127` starts, `0` stops) |
| CC4 | Delay / echo send |
| CC5 | DJ bass cut / high-pass |

Drum and effect triggers are sent on MIDI channel index 9 (MIDI channel 10):
note 36 kick, 38 clap, 42 hat, 51 ride, 56 gritty 808 hit, 60 chord stab, 62 siren,
and notes 64–67 for the sample triggers. Acid notes are sent on channel index
0. Keep the controller and Pure Data mappings synchronized when changing this
contract.

The Pure Data patches embed absolute sample and recording paths under
`/home/wrh/synth`. Update those paths if the installation location changes.
The Python launch scripts also assume ALSA devices and a connected MIDI
backend; merely starting the controller does not guarantee audible output.

## Development and validation

Run the focused Python unit tests from the project root:

```sh
python3 -m unittest discover -s tests
```

Regenerate the original techno effect samples only when changing their
generator:

```sh
python3 generate_techno_samples.py
```

That command overwrites `shortwave_scan.wav`, `transmitter_beacon.wav`, and
`steel_impact.wav`; do not run it if preserving local versions is important.
There is no dependency manifest or automated full audio-engine test suite in
the current project. Hardware/audio smoke tests require Linux, ALSA, a MIDI
backend, and Pure Data or FluidSynth.

When modifying music behavior, keep pattern lengths, rests, scale membership,
and root behavior explicit in tests. Avoid importing `techno.py` from tests:
it opens hardware and starts its clock as soon as the module is imported.
Prefer putting pure musical data/helpers in `music.py`.

## Change guidelines

- Keep changes focused on the relevant mode; workstation, techno, and jam
  mode have different controllers and sound engines.
- Preserve existing MIDI channels, CC assignments, and note mappings unless
  the change updates both sender, receiver, documentation, and tests.
- Keep keyboard input behavior compatible with Linux `evdev`.
- Treat generated riffs as new musical material. Use broad sound/genre
  descriptors for references; do not reproduce a named recording's melody.
- Use original or properly licensed sample assets; do not include audio copied
  from copyrighted games or recordings.
- Do not add hardware or Eurorack CV features based on `eurorack.md` without
  implementing and documenting the host-side MIDI/input path and electrical
  protection needed for that feature.
- Keep examples and documentation aligned with the actual scripts and patch.
