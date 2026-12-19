import evdev, mido, glob, time, threading
out = mido.open_output("JamMidi", virtual=True)
devs = glob.glob("/dev/input/by-id/*-event-kbd")
if not devs: exit(1)
dev = evdev.InputDevice(devs[0])
KEY_MAP = {evdev.ecodes.KEY_A:0, evdev.ecodes.KEY_W:1, evdev.ecodes.KEY_S:2, evdev.ecodes.KEY_E:3, evdev.ecodes.KEY_D:4, evdev.ecodes.KEY_F:5, evdev.ecodes.KEY_T:6, evdev.ecodes.KEY_G:7, evdev.ecodes.KEY_Y:8, evdev.ecodes.KEY_H:9, evdev.ecodes.KEY_U:10, evdev.ecodes.KEY_J:11, evdev.ecodes.KEY_K:12}
DRUM_PADS = {evdev.ecodes.KEY_1:36, evdev.ecodes.KEY_2:38, evdev.ecodes.KEY_3:42, evdev.ecodes.KEY_4:39}
PRESETS = [(80, "8-Bit Square Lead"), (81, "Distorted Saw"), (38, "Heavy Synth Bass"), (87, "Chiptune Pluck")]
preset_idx, octave = 0, 60
out.send(mido.Message("program_change", channel=0, program=PRESETS[preset_idx][0]))
beat_running = False
def drum_loop():
    global beat_running
    step = 0
    while beat_running:
        out.send(mido.Message("note_on", channel=9, note=42, velocity=85))
        if step in (0, 8):
            out.send(mido.Message("note_on", channel=9, note=36, velocity=115))
        if step in (4, 12):
            out.send(mido.Message("note_on", channel=9, note=38, velocity=110))
            out.send(mido.Message("note_on", channel=9, note=39, velocity=90))
        time.sleep(0.115)
        step = (step + 1) % 16
print("="*50)
print("      PI INSTAGRAM JAM STATION")
print("="*50)
print("[SPACEBAR]  = Drop the Electro Drum Beat")
print("[A-K]       = Synth Melody")
print("[1, 2, 3, 4] = Manual Drums (Kick, Snare, Hat, Clap)")
print("[TAB]       = Switch Synth Sound")
print("[Z] / [X]   = Octave Down / Up")
print("="*50)
for ev in dev.read_loop():
    if ev.type == evdev.ecodes.EV_KEY:
        if ev.code in KEY_MAP:
            n = octave + KEY_MAP[ev.code]
            if ev.value == 1: out.send(mido.Message("note_on", channel=0, note=n, velocity=105))
            elif ev.value == 0: out.send(mido.Message("note_off", channel=0, note=n, velocity=0))
        elif ev.code in DRUM_PADS and ev.value == 1:
            out.send(mido.Message("note_on", channel=9, note=DRUM_PADS[ev.code], velocity=115))
        elif ev.code == evdev.ecodes.KEY_SPACE and ev.value == 1:
            beat_running = not beat_running
            if beat_running: threading.Thread(target=drum_loop, daemon=True).start(); print("🔥 [BEAT DROPPED]")
            else: print("⏹️ [BEAT STOPPED]")
        elif ev.code == evdev.ecodes.KEY_TAB and ev.value == 1:
            preset_idx = (preset_idx + 1) % len(PRESETS)
            prog, name = PRESETS[preset_idx]
            out.send(mido.Message("program_change", channel=0, program=prog))
            print(f"🔊 Sound: {name}")
        elif ev.code == evdev.ecodes.KEY_Z and ev.value == 1: octave = max(24, octave - 12); print(f"Octave: {octave}")
        elif ev.code == evdev.ecodes.KEY_X and ev.value == 1: octave = min(84, octave + 12); print(f"Octave: {octave}")
