import evdev, mido, glob, time, threading, sys, random

out = mido.open_output("TechnoMidi", virtual=True)
devs = glob.glob("/dev/input/by-id/*-event-kbd")
if not devs: exit(1)
dev = evdev.InputDevice(devs[0])

# Piano Keys for Live Solo Shredding
SOLO_KEYS = {
    evdev.ecodes.KEY_A: 60, evdev.ecodes.KEY_W: 61, evdev.ecodes.KEY_S: 62,
    evdev.ecodes.KEY_E: 63, evdev.ecodes.KEY_D: 64, evdev.ecodes.KEY_F: 65,
    evdev.ecodes.KEY_T: 66, evdev.ecodes.KEY_G: 67, evdev.ecodes.KEY_Y: 68,
    evdev.ecodes.KEY_H: 69, evdev.ecodes.KEY_U: 70, evdev.ecodes.KEY_J: 71,
    evdev.ecodes.KEY_K: 72
}

# Banks Definition
BANKS = {
    1: {"name": "DEEP MINIMAL SUB",  "bpm": 136.0, "cutoff": 45,  "drive": 50,  "delay": 40, "kick": True,  "clap": False, "hat": False, "ride": False, "euclid": True,  "acid": True},
    2: {"name": "PEAK ACID (4 AM)",  "bpm": 140.0, "cutoff": 85,  "drive": 85,  "delay": 85, "kick": True,  "clap": True,  "hat": True,  "ride": True,  "euclid": True,  "acid": True},
    3: {"name": "INDUSTRIAL RAVE",   "bpm": 145.0, "cutoff": 120, "drive": 120, "delay": 70, "kick": True,  "clap": True,  "hat": True,  "ride": True,  "euclid": True,  "acid": True},
    4: {"name": "ATMOSPHERIC DROP",  "bpm": 138.0, "cutoff": 65,  "drive": 40,  "delay": 95, "kick": False, "clap": False, "hat": False, "ride": False, "euclid": False, "acid": True}
}

active_bank = 2
cfg = BANKS[active_bank]
bpm = cfg["bpm"]
cutoff = cfg["cutoff"]
drive = cfg["drive"]
delay_send = cfg["delay"]
kick_on = cfg["kick"]
clap_on = cfg["clap"]
hat_on = cfg["hat"]
ride_on = cfg["ride"]
euclid_on = cfg["euclid"]
acid_on = cfg["acid"]

dj_hpf = 0
step = 0
stutter_roll = False
tape_stop = False
tape_drag = 1.0
recording = False
running = True

PATTERNS = [
    [36, 0, 36, 48, 0, 39, 36, 0, 41, 0, 36, 48, 39, 0, 43, 36],
    [36, 36, 48, 36, 0, 41, 36, 48, 36, 39, 36, 0, 48, 46, 43, 39],
    [36, 0, 0, 48, 36, 0, 41, 0, 36, 0, 0, 48, 36, 43, 0, 39],
    [36, 48, 39, 41, 36, 48, 43, 41, 36, 48, 39, 41, 48, 46, 43, 39]
]
pat_idx = 0
active_pat = list(PATTERNS[0])

def apply_bank(b):
    global active_bank, bpm, cutoff, drive, delay_send, kick_on, clap_on, hat_on, ride_on, euclid_on, acid_on, dj_hpf
    active_bank = b
    c = BANKS[b]
    bpm, cutoff, drive, delay_send = c["bpm"], c["cutoff"], c["drive"], c["delay"]
    kick_on, clap_on, hat_on, ride_on, euclid_on, acid_on = c["kick"], c["clap"], c["hat"], c["ride"], c["euclid"], c["acid"]
    dj_hpf = 0
    out.send(mido.Message("control_change", control=1, value=cutoff))
    out.send(mido.Message("control_change", control=2, value=drive))
    out.send(mido.Message("control_change", control=4, value=delay_send))
    out.send(mido.Message("control_change", control=5, value=dj_hpf))

apply_bank(2)

def draw_ui():
    sys.stdout.write("\033[H\033[J")
    pat_str = ""
    for s in range(16):
        if s == step: pat_str += "\033[92m●\033[0m "
        elif s in (0, 4, 8, 12): pat_str += "▮ "
        else: pat_str += "· "
    
    c_b = "█" * int(cutoff / 6) + "░" * (21 - int(cutoff / 6))
    d_b = "█" * int(drive / 6) + "░" * (21 - int(drive / 6))
    h_b = "█" * int(dj_hpf / 6) + "░" * (21 - int(dj_hpf / 6))
    
    print("==========================================================================")
    print(f"  [SYS.04] BERGHAIN COMPLETE RIG // BANK #{active_bank}: {BANKS[active_bank]["name"]} ")
    print(f"  TEMPO: {bpm} BPM   |   ACID PATTERN: #{pat_idx + 1}   |   EUCLID PERC: " + ("\033[92m7-STEP\033[0m" if euclid_on else "\033[90mOFF\033[0m"))
    print("==========================================================================")
    print(f" STEP:  [ {pat_str}]")
    print("--------------------------------------------------------------------------")
    status_drums = f"KICK:[" + ("ON" if kick_on else "·") + f"] CLAP:[" + ("ON" if clap_on else "·") + f"] HAT:[" + ("ON" if hat_on else "·") + f"] RIDE:[" + ("ON" if ride_on else "·") + f"] ANVIL:[" + ("ON" if euclid_on else "·") + "]"
    print(f" DRUMS:  {status_drums}")
    tape_status = "\033[91m● BRAKE ACTIVE!\033[0m" if tape_stop else "\033[92mRUNNING\033[0m"
    print(f" ENGINE: {tape_status}   |   STUTTER: " + ("\033[91m● ROLL\033[0m" if stutter_roll else "IDLE"))
    print("--------------------------------------------------------------------------")
    print(f" [UP/DN] ACID CUTOFF:        [{c_b}] {cutoff * 45 + 90} Hz")
    print(f" [LF/RT] MASTER OVERDRIVE:   [{d_b}] {drive}% DRIVE")
    print(f" [[ / ]] DJ BASS-KILL SWEEP: [{h_b}] " + ("\033[91mBASS CUT!\033[0m" if dj_hpf > 30 else "SUB FULL"))
    print("--------------------------------------------------------------------------")
    print(" SCENES: [1] Minimal  [2] Peak Acid  [3] Industrial Rave  [4] Breakdown")
    print(" WEAPONS:[SPACE] Tape Stop Brake  | [TAB] Stutter Roll  | [ENTER] Dub Chord")
    print(" LIVE:   [A-K] Play Live Lead Solos Directly Over The Beat!")
    print(" TOOLS:  [M] Mutate Acid | [P] Cycle Presets | [R] Record WAV | [Q] Exit")
    print("==========================================================================")

def clock_loop():
    global step, tape_drag
    while running:
        s_time = time.time()
        
        # Tape Stop Brake Engine
        if tape_stop:
            tape_drag = min(5.0, tape_drag + 0.6)
            out.send(mido.Message("pitchwheel", channel=0, pitch=-8192))
            out.send(mido.Message("pitchwheel", channel=1, pitch=-8192))
        else:
            if tape_drag > 1.0:
                tape_drag = 1.0
                out.send(mido.Message("pitchwheel", channel=0, pitch=0))
                out.send(mido.Message("pitchwheel", channel=1, pitch=0))

        if stutter_roll:
            out.send(mido.Message("note_on", channel=9, note=38, velocity=115))
            if step % 2 == 0: out.send(mido.Message("note_on", channel=9, note=36, velocity=125))
        elif not tape_stop:
            if kick_on and step in (0, 4, 8, 12):
                out.send(mido.Message("note_on", channel=9, note=36, velocity=120))
            if clap_on and step in (4, 12):
                out.send(mido.Message("note_on", channel=9, note=38, velocity=115))
            if hat_on and step in (2, 6, 10, 14):
                out.send(mido.Message("note_on", channel=9, note=42, velocity=100))
            if ride_on and step % 2 == 1:
                out.send(mido.Message("note_on", channel=9, note=51, velocity=90))
            if euclid_on and step % 7 == 0:
                out.send(mido.Message("note_on", channel=9, note=56, velocity=85))
            if acid_on:
                note = active_pat[step]
                if note > 0: out.send(mido.Message("note_on", channel=0, note=note, velocity=115))
        
        draw_ui()
        step = (step + 1) % 16
        step_duration = (60.0 / (bpm * 4)) * tape_drag
        delay = step_duration - (time.time() - s_time)
        if delay > 0: time.sleep(delay)

threading.Thread(target=clock_loop, daemon=True).start()

for ev in dev.read_loop():
    if ev.type == evdev.ecodes.EV_KEY:
        # Live Lead Soloing (A-K)
        if ev.code in SOLO_KEYS:
            n = SOLO_KEYS[ev.code]
            if ev.value == 1: out.send(mido.Message("note_on", channel=1, note=n, velocity=120))
            elif ev.value == 0: out.send(mido.Message("note_off", channel=1, note=n, velocity=0))
        # Tape Stop Brake (Hold Spacebar)
        elif ev.code == evdev.ecodes.KEY_SPACE:
            tape_stop = (ev.value in (1, 2))
        # Stutter Roll (Hold Tab)
        elif ev.code == evdev.ecodes.KEY_TAB:
            stutter_roll = (ev.value in (1, 2))
        elif ev.value == 1:
            # Bank Switching
            if ev.code == evdev.ecodes.KEY_1: apply_bank(1)
            elif ev.code == evdev.ecodes.KEY_2: apply_bank(2)
            elif ev.code == evdev.ecodes.KEY_3: apply_bank(3)
            elif ev.code == evdev.ecodes.KEY_4: apply_bank(4)
            # Dub Chord
            elif ev.code == evdev.ecodes.KEY_ENTER:
                out.send(mido.Message("note_on", channel=9, note=60, velocity=120))
            # Mutate Acid
            elif ev.code == evdev.ecodes.KEY_M:
                pool = [0, 36, 36, 39, 41, 43, 46, 48]
                active_pat = [random.choice(pool) for _ in range(16)]
            # Cycle Presets
            elif ev.code == evdev.ecodes.KEY_P:
                pat_idx = (pat_idx + 1) % len(PATTERNS)
                active_pat = list(PATTERNS[pat_idx])
            # DJ HPF Sweep
            elif ev.code == evdev.ecodes.KEY_RIGHTBRACE:
                dj_hpf = min(120, dj_hpf + 15)
                out.send(mido.Message("control_change", control=5, value=dj_hpf))
            elif ev.code == evdev.ecodes.KEY_LEFTBRACE:
                dj_hpf = max(0, dj_hpf - 15)
                out.send(mido.Message("control_change", control=5, value=dj_hpf))
            # Knobs
            elif ev.code == evdev.ecodes.KEY_UP:
                cutoff = min(127, cutoff + 7)
                out.send(mido.Message("control_change", control=1, value=cutoff))
            elif ev.code == evdev.ecodes.KEY_DOWN:
                cutoff = max(5, cutoff - 7)
                out.send(mido.Message("control_change", control=1, value=cutoff))
            elif ev.code == evdev.ecodes.KEY_RIGHT:
                drive = min(127, drive + 8)
                out.send(mido.Message("control_change", control=2, value=drive))
            elif ev.code == evdev.ecodes.KEY_LEFT:
                drive = max(0, drive - 8)
                out.send(mido.Message("control_change", control=2, value=drive))
            elif ev.code == evdev.ecodes.KEY_R:
                recording = not recording
                out.send(mido.Message("control_change", control=3, value=127 if recording else 0))
            elif ev.code == evdev.ecodes.KEY_Q:
                running = False
                break
