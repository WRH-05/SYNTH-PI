# ESP32-S3 hardware controller ideas

This guide covers low-cost physical controllers for the SYNTH-PI techno
groovebox. The ESP32-S3 is a **controller**, not a Eurorack audio module: it
reads knobs and buttons and sends control data to the Linux computer running
`techno.py` and Pure Data. It does not generate Eurorack-level control voltage
(CV) or audio by itself.

## How the connection works

Use a **data-capable USB-A-to-USB-C cable** from a USB-A host port on the
computer to the USB-C connector on an ESP32-S3 development board. The
computer's USB-A port must be a host port; a USB-C connector on the board is
the device side. Some inexpensive cables carry power only and will not work
for data.

The ESP32-S3 can use its native USB peripheral for USB-MIDI, depending on the
board and firmware configuration. This is the recommended connection:

```text
pots / buttons / encoder
          |
          v
     ESP32-S3
          | USB-MIDI over USB-A-to-USB-C cable
          v
Linux: controller MIDI input -> techno.py -> TechnoMidi output -> Pure Data
```

The current `techno.py` reads a Linux keyboard through `evdev`; it does not
yet read an external MIDI controller. Its MIDI output goes to Pure Data. To
use the full controller, add a MIDI-input reader to `techno.py` and route
controller messages through the same state changes as keyboard presses. Keep
the existing keyboard as an optional input. That gives the screen/status
display and the sound engine a consistent view of the current tempo, scene,
pattern, and effects.

An alternative is USB serial (CDC): the ESP32 sends small text or binary
events and a Python serial bridge translates them into the same actions.
This can be simpler to prototype, but requires a serial parser and is less
plug-and-play than class-compliant USB-MIDI.

## Build options

Costs below are rough component-only estimates in USD; enclosure, shipping,
tools, and local prices vary. Start on a breadboard before making a panel.

### 1. Minimum-cost knob-and-button controller

**Parts:** ESP32-S3 development board, two 10 kOhm linear potentiometers,
four momentary pushbuttons, breadboard, jumper wires, and a USB data cable.
Typical extra-control cost is about $5–15, excluding the ESP32 board.

- Knob 1: tempo (map to 60–200 BPM).
- Knob 2: filter cutoff (map to the existing CC1 range).
- Buttons: kick toggle, acid toggle, generate riff, and next scene.
- Add a long press or a shift button for a second function layer.

This is the best first build: few parts, direct access to high-impact controls,
and no display or multiplexing code.

### 2. Recommended techno performance panel

**Parts:** ESP32-S3 board, six to eight 10 kOhm linear potentiometers, eight
momentary buttons, one rotary encoder with push switch, LEDs, and a small
prototype board or project enclosure. Expect roughly $12–30 in controls and
basic wiring, excluding the board and enclosure.

Suggested controls:

| Control | Function |
| --- | --- |
| Pot 1 | Tempo, 60–200 BPM |
| Pot 2 | Filter cutoff |
| Pot 3 | Drive |
| Pot 4 | Delay send |
| Pot 5 | DJ bass cut / high-pass |
| Pot 6 | Swing amount or swing preset |
| Pot 7 | Riff variation / mutation amount |
| Pot 8 | Master macro, such as a mapped combination of effect values |
| Encoder turn | Select riff or scale |
| Encoder press | Confirm selection / toggle the selected part |
| Buttons | Kick, clap, hat, ride, gritty 808, acid, generate, mutate |
| Four scene buttons | Queue Intro, Groove, Break, and Drop |
| LEDs | Part on/off, selected scene, or beat pulse |

For performance, favor dedicated buttons for part toggles and scenes; those
actions are easier to hit than menu or shift combinations. Use a button edge
to trigger an action once, and use press/release state only for momentary
effects such as stutter or tape-stop.

### 3. Step-sequencer surface

Add 16 buttons or a 4x4 button matrix to the recommended panel. Use each
button to toggle a step in the active pattern; LEDs show active steps and the
current playhead. A 4x4 matrix saves GPIO pins, but needs careful scanning and
debouncing. Add a diode per switch if the matrix may have multiple buttons
held at once. For a lower wiring count, a shift-register input such as a
74HC165 can read many buttons; a 74HC595 can drive LEDs.

This requires a new step-editing action in `techno.py` because the current
program selects and generates complete 16-step patterns but does not expose
step-by-step editing.

### 4. Keyboard-oriented controller

For piano-style input, the lowest-cost reliable option is a small passive
button matrix wired directly to GPIO, with one diode per key. A 12-key
chromatic or 8-key scale layout can send MIDI note-on/note-off messages.

A standard USB computer keyboard is a USB **host** device. Reading one means
the ESP32-S3 must run USB-host firmware and provide a separate host connector
and suitable 5 V power. This is more wiring and software than direct buttons;
it is not the recommended first build. Alternatively, leave the keyboard
connected to the computer and let the ESP32-S3 handle knobs and performance
buttons.

## Wiring and electrical safety

- Check the exact ESP32-S3 board pinout before wiring. ADC-capable and
  USB-related pins vary by board; do not assume every GPIO is available.
- Power potentiometers from **3.3 V and GND**. Connect each wiper to an
  available ADC input. A 10 kOhm linear pot is a good starting point.
- Wire simple buttons between a GPIO and GND, using the firmware's internal
  pull-up where available. Debounce in software.
- Never apply 5 V, Eurorack +12 V/-12 V, or raw modular CV to an ESP32 GPIO or
  ADC pin. ESP32-S3 pins are 3.3 V logic and are not 5 V tolerant.
- Do not connect a Eurorack signal directly to the ESP32. To add CV input,
  use a properly designed input protection, scaling, and bias circuit; to
  output CV, add a DAC and output conditioning/buffering. Verify the circuit
  with a meter before connecting it to a modular system.
- Keep USB and audio wiring separate from Eurorack power wiring. The USB
  connection powers/communicates with the dev board; it is not a modular
  audio or CV connection.

## Control mapping for the existing techno patch

The Pure Data patch already responds to these MIDI controls:

| MIDI message | Existing use |
| --- | --- |
| CC1, values 0–127 | Filter cutoff |
| CC2, values 0–127 | Drive |
| CC3, 0 or 127 | Start/stop recording |
| CC4, values 0–127 | Delay / echo send |
| CC5, values 0–127 | DJ bass cut / high-pass |
| Channel 10 notes 36, 38, 42, 51, 56, 60 | Kick, clap, hat, ride, gritty 808, chord stab |
| Channel 10 notes 64–67 | Numbers, scan, original warning, and steel samples |

Channel 10 here means MIDI channel index 9 in `techno.py`/Mido. The techno
script currently sends these messages to Pure Data; the controller should send
its input to the host app, not blindly echo them back to Pure Data. In
particular, tempo, scale, riff generation, scene queueing, and toggles are
sequencer state and need handling in `techno.py`; they are not all patch
parameters.

Recommended software mapping for the host MIDI-input handler:

| Controller input | Host action |
| --- | --- |
| CC1–CC5 | Update the matching stored parameter and forward the CC to Pure Data |
| Dedicated CC or button notes | Toggle kick/clap/hat/ride/808/acid state |
| Encoder increments | Select riff or scale, with wraparound |
| Scene buttons | Queue scene; apply at the existing four-bar boundary |
| Generate/mutate buttons | Call the existing scale-aware pattern functions |
| Tempo control | Convert to 60–200 BPM and update the sequencer clock |
| Momentary effect buttons | Set stutter/tape-stop on press and clear on release |
| Step buttons (if fitted) | Toggle a step in the active 16-step pattern |

Choose and document unique MIDI CC/note assignments for the actions not
already covered by CC1–CC5. Avoid assigning the same MIDI message to unrelated
functions. For pots, send updates only when the filtered value changes enough
to matter; do not flood the USB-MIDI input with identical messages.

## Firmware structure

Arduino-ESP32 is a convenient starting point for a small controller. Configure
the board to use native USB and a USB-MIDI device implementation supported by
the selected board package/library. Exact menu names and library APIs vary by
board package version; confirm that the computer enumerates a MIDI input
before building the full panel.

Keep the firmware divided into small responsibilities:

```text
src/
  main.cpp            setup, service loop, and initialization
  pins.h              board-specific GPIO assignments
  controls.cpp        ADC sampling, smoothing, button/encoder scanning
  controls.h          control event types and interface
  midi_output.cpp     USB-MIDI event encoding and send helpers
  midi_output.h
  mapping.cpp         physical-control-to-MIDI mapping and value scaling
  mapping.h
  leds.cpp            status, scene, and step LED updates (optional)
  leds.h
```

Suggested event flow:

1. **Initialize:** start USB-MIDI, set button inputs and ADC pins, initialize
   the last-known values, and set LED defaults.
2. **Sample controls:** read potentiometers at a steady interval (for example
   1–2 kHz total scan rate), average or smooth noisy readings, and normalize
   each knob to 0–127.
3. **Detect changes:** send a CC only after a small threshold change, and
   remember the last transmitted value. On boot, either send the physical
   knob positions once or wait for each knob to move (pickup mode) to avoid
   sudden parameter jumps.
4. **Scan buttons/encoder:** debounce buttons, detect press/release edges,
   decode encoder direction, and generate discrete control events.
5. **Map and transmit:** translate each event through one mapping table.
   Continuous controls send CC; toggles and triggers send assigned note or CC
   messages. Momentary controls send both press and release states.
6. **Refresh feedback:** update LEDs from the locally known state if the
   controller owns that state. If host-side state changes can occur from the
   keyboard, add a MIDI feedback path or use LEDs only for independent local
   indicators.
7. **Stay responsive:** avoid long `delay()` calls. Schedule sampling,
   debouncing, USB-MIDI service, and LED refresh with elapsed-time checks so
   fast controls and button releases are not missed.

Illustrative pseudocode (not tied to a particular USB-MIDI library):

```cpp
void setup() {
    initControls();
    initUsbMidi();
    initLeds();
}

void loop() {
    const uint32_t now = millis();

    if (controlsDue(now)) {
        for (const ControlEvent& event : readControlEvents(now)) {
            sendMappedMidi(event);
        }
    }

    serviceUsbMidi();
    updateLeds(now);
}
```

Keep pin assignments and the physical-control mapping in one place. This
makes it possible to rearrange the panel without changing event handling or
USB code. Validate that knobs reach both endpoints, buttons send only one
press per action, momentary controls reliably release, and the device
reconnects after USB unplug/replug.

## Recommended build order

1. Get the ESP32-S3 recognized as a USB-MIDI input with no controls attached.
2. Add one potentiometer and verify a stable CC1 value from 0 to 127.
3. Add two buttons and verify press/release or toggle messages.
4. Add the Python MIDI-input handler and test that physical controls update
   the same techno state and Pure Data parameters as the keyboard controls.
5. Expand to the recommended performance panel, then add step buttons or
   LEDs only if they improve the way you play.
