import evdev, mido, glob, time, threading
outport = mido.open_output("PiKeyboardMidi", virtual=True)
KEY_MAP = {evdev.ecodes.KEY_A:0, evdev.ecodes.KEY_W:1, evdev.ecodes.KEY_S:2, evdev.ecodes.KEY_E:3, evdev.ecodes.KEY_D:4, evdev.ecodes.KEY_F:5, evdev.ecodes.KEY_T:6, evdev.ecodes.KEY_G:7, evdev.ecodes.KEY_Y:8, evdev.ecodes.KEY_H:9, evdev.ecodes.KEY_U:10, evdev.ecodes.KEY_J:11, evdev.ecodes.KEY_K:12}
devs = glob.glob("/dev/input/by-id/*-event-kbd")
if not devs: exit(1)
dev = evdev.InputDevice(devs[0])
octave, filter_cutoff, drive = 48, 90, 60
held_notes = set()
hold_mode, recording, seq_running = False, False, False
outport.send(mido.Message("control_change", control=1, value=filter_cutoff))
outport.send(mido.Message("control_change", control=2, value=drive))
AIR_WAR = [52, 55, 59, 64, 62, 59, 55, 52, 50, 53, 57, 62, 60, 57, 53, 50, 48, 52, 55, 60, 59, 55, 52, 48, 47, 50, 55, 59, 57, 55, 50, 47]
def sequencer_loop():
    global seq_running
    step = 0
    while seq_running:
        n = AIR_WAR[step % len(AIR_WAR)]
        outport.send(mido.Message("note_on", note=n, velocity=100))
        time.sleep(0.117)
        outport.send(mido.Message("note_off", note=n, velocity=0))
        step += 1
print("="*60)
print("      CRYSTAL CASTLES WORKSTATION")
print("="*60)
print("PLAYING:     [A-K] Keys | [Z]/[X] Octave Down/Up")
print("SEQUENCER:   [P] = Play/Stop AIR WAR sequence")
print("DRONE/HOLD:  [SPACE] = Hold sound (Hands-free mixing!)")
print("RECORDING:   [R] = Start/Stop Recording to WAV")
print("FILTERS:     [UP]/[DOWN] Filter | [RIGHT]/[LEFT] Fuzz")
print("PRESETS:     [1] Air War | [2] Crimewave | [3] Untrust Us")
print("             [4] Alice Practice | [5] Baptism | [6] Glitch")
print("="*60)
for ev in dev.read_loop():
    if ev.type == evdev.ecodes.EV_KEY:
        if ev.code in KEY_MAP:
            n = octave + KEY_MAP[ev.code]
            if ev.value == 1:
                held_notes.add(n)
                outport.send(mido.Message("note_on", note=n, velocity=100))
                print(f"🎵 ON: {n}")
            elif ev.value == 0 and not hold_mode:
                if n in held_notes: held_notes.remove(n)
                outport.send(mido.Message("note_off", note=n, velocity=0))
        elif ev.code == evdev.ecodes.KEY_SPACE and ev.value == 1:
            hold_mode = not hold_mode
            if hold_mode: print("🔒 [HOLD/DRONE ACTIVATED] Keys will sustain forever!")
            else:
                for n in list(held_notes): outport.send(mido.Message("note_off", note=n, velocity=0))
                held_notes.clear(); print("🔓 [HOLD RELEASED] Silence.")
        elif ev.code == evdev.ecodes.KEY_P and ev.value == 1:
            seq_running = not seq_running
            if seq_running:
                threading.Thread(target=sequencer_loop, daemon=True).start()
                print("▶️ [AIR WAR SEQUENCE STARTED]")
            else: print("⏹️ [AIR WAR SEQUENCE STOPPED]")
        elif ev.code == evdev.ecodes.KEY_R and ev.value == 1:
            recording = not recording
            outport.send(mido.Message("control_change", control=3, value=127 if recording else 0))
            print("🔴 [RECORDING STARTED -> ~/synth/recording.wav]" if recording else "⏹️ [RECORDING SAVED!]")
        elif ev.code == evdev.ecodes.KEY_Z and ev.value == 1: octave = max(24, octave - 12); print(f"Octave Down: {octave}")
        elif ev.code == evdev.ecodes.KEY_X and ev.value == 1: octave = min(84, octave + 12); print(f"Octave Up: {octave}")
        elif ev.code == evdev.ecodes.KEY_UP and ev.value in (1,2): filter_cutoff = min(127, filter_cutoff + 6); outport.send(mido.Message("control_change", control=1, value=filter_cutoff)); print(f"Filter: {filter_cutoff}")
        elif ev.code == evdev.ecodes.KEY_DOWN and ev.value in (1,2): filter_cutoff = max(5, filter_cutoff - 6); outport.send(mido.Message("control_change", control=1, value=filter_cutoff)); print(f"Filter: {filter_cutoff}")
        elif ev.code == evdev.ecodes.KEY_RIGHT and ev.value in (1,2): drive = min(127, drive + 8); outport.send(mido.Message("control_change", control=2, value=drive)); print(f"Drive: {drive}")
        elif ev.code == evdev.ecodes.KEY_LEFT and ev.value in (1,2): drive = max(0, drive - 8); outport.send(mido.Message("control_change", control=2, value=drive)); print(f"Drive: {drive}")
        elif ev.code == evdev.ecodes.KEY_1 and ev.value == 1: drive, filter_cutoff = 30, 95; outport.send(mido.Message("control_change", control=1, value=filter_cutoff)); outport.send(mido.Message("control_change", control=2, value=drive)); print(">> Preset 1: Air War Lead")
        elif ev.code == evdev.ecodes.KEY_2 and ev.value == 1: drive, filter_cutoff = 50, 120; outport.send(mido.Message("control_change", control=1, value=filter_cutoff)); outport.send(mido.Message("control_change", control=2, value=drive)); print(">> Preset 2: Crimewave Saw")
        elif ev.code == evdev.ecodes.KEY_3 and ev.value == 1: drive, filter_cutoff = 10, 45; outport.send(mido.Message("control_change", control=1, value=filter_cutoff)); outport.send(mido.Message("control_change", control=2, value=drive)); print(">> Preset 3: Untrust Us Lo-Fi")
        elif ev.code == evdev.ecodes.KEY_4 and ev.value == 1: drive, filter_cutoff = 120, 110; outport.send(mido.Message("control_change", control=1, value=filter_cutoff)); outport.send(mido.Message("control_change", control=2, value=drive)); print(">> Preset 4: Alice Practice Fuzz")
        elif ev.code == evdev.ecodes.KEY_5 and ev.value == 1: drive, filter_cutoff, octave = 80, 50, 24; outport.send(mido.Message("control_change", control=1, value=filter_cutoff)); outport.send(mido.Message("control_change", control=2, value=drive)); print(">> Preset 5: Baptism Sub-Bass")
        elif ev.code == evdev.ecodes.KEY_6 and ev.value == 1: drive, filter_cutoff, octave = 127, 127, 72; outport.send(mido.Message("control_change", control=1, value=filter_cutoff)); outport.send(mido.Message("control_change", control=2, value=drive)); print(">> Preset 6: Glitch Laser")
