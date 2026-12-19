import evdev, mido, glob, time, threading, sys, random

out = mido.open_output("TechnoMidi", virtual=True)
devs = glob.glob("/dev/input/by-id/*-event-kbd")
if not devs: exit(1)
dev = evdev.InputDevice(devs[0])

bpm = 140.0
step = 0
cutoff = 75
drive = 85
delay_send = 80
dj_hpf = 0

kick_on = True
acid_on = True
hat_on = True
clap_on = True
ride_on = True
stutter_roll = False
recording = False
running = True

# Patterns
PATTERNS = [
    [36, 0, 36, 48, 0, 39, 36, 0, 41, 0, 36, 48, 39, 0, 43, 36],
    [36, 36, 48, 36, 0, 41, 36, 48, 36, 39, 36, 0, 48, 46, 43, 39],
    [36, 0, 0, 48, 36, 0, 41, 0, 36, 0, 0, 48, 36, 43, 0, 39],
    [36, 48, 39, 41, 36, 48, 43, 41, 36, 48, 39, 41, 48, 46, 43, 39]
]
pat_idx = 0
active_pat = list(PATTERNS[0])

out.send(mido.Message("control_change", control=1, value=cutoff))
out.send(mido.Message("control_change", control=2, value=drive))
out.send(mido.Message("control_change", control=4, value=delay_send))
out.send(mido.Message("control_change", control=5, value=dj_hpf))

def draw_ui():
    sys.stdout.write("\033[H\033[J")
    pat_str = ""
    for s in range(16):
        if s == step: pat_str += "\033[92m●\033[0m "
        elif s in (0, 4, 8, 12): pat_str += "▮ "
        else: pat_str += "· "
    
    c_bars = "█" * int(cutoff / 6) + "░" * (21 - int(cutoff / 6))
    d_bars = "█" * int(drive / 6) + "░" * (21 - int(drive / 6))
    hpf_bars = "█" * int(dj_hpf / 6) + "░" * (21 - int(dj_hpf / 6))
    
    print("==================================================================")
    print("       [SYS.03] BERGHAIN COMPLETE RIG // INDUSTRIAL ENGINE        ")
    print(f"       TEMPO: {bpm} BPM   |   ACID PATTERN: #{pat_idx + 1} (Live)            ")
    print("==================================================================")
    print(f" STEP:   [ {pat_str}]")
    print("------------------------------------------------------------------")
    print(" [SPACE] KICK 909:    [" + ("\033[92mON\033[0m" if kick_on else "\033[90mOFF\033[0m") + "]   | [C] CLAP:    [" + ("\033[92mON\033[0m" if clap_on else "\033[90mOFF\033[0m") + "]")
    print(" [H]     OFFBEAT HAT: [" + ("\033[92mON\033[0m" if hat_on else "\033[90mOFF\033[0m") + "]   | [S] 16th RIDE:[" + ("\033[92mON\033[0m" if ride_on else "\033[90mOFF\033[0m") + "]")
    print(" [A]     ACID 303:    [" + ("\033[92mON\033[0m" if acid_on else "\033[90mOFF\033[0m") + "]   | [F] DUB CHORD STAB")
    print("------------------------------------------------------------------")
    print(f" [UP/DN] ACID CUTOFF:        [{c_bars}] {cutoff * 45 + 90} Hz")
    print(f" [LF/RT] MASTER DISTORTION:  [{d_bars}] {drive}%")
    print(f" [[ / ]] DJ BASS-KILL SWEEP: [{hpf_bars}] " + ("\033[91mBASS CUT!\033[0m" if dj_hpf > 30 else "FULL SUB"))
    print("------------------------------------------------------------------")
    print(" [B] HOLD FOR DROP ROLL      | [K] SOLO KICK BREAKDOWN")
    print(" [M] MUTATE ACID PATTERN     | [P] CYCLE PATTERN PRESETS")
    print(" [R] RECORD TO WAV           | [Q] EXIT SYSTEM")
    print("==================================================================")

def clock_loop():
    global step
    while running:
        s_time = time.time()
        
        if stutter_roll:
            out.send(mido.Message("note_on", channel=9, note=38, velocity=115))
            if step % 2 == 0:
                out.send(mido.Message("note_on", channel=9, note=36, velocity=125))
        else:
            if kick_on and step in (0, 4, 8, 12):
                out.send(mido.Message("note_on", channel=9, note=36, velocity=120))
            if clap_on and step in (4, 12):
                out.send(mido.Message("note_on", channel=9, note=38, velocity=115))
            if hat_on and step in (2, 6, 10, 14):
                out.send(mido.Message("note_on", channel=9, note=42, velocity=100))
            if ride_on and step % 2 == 1:
                out.send(mido.Message("note_on", channel=9, note=51, velocity=90))
            if acid_on:
                note = active_pat[step]
                if note > 0:
                    out.send(mido.Message("note_on", channel=0, note=note, velocity=115))
        
        draw_ui()
        step = (step + 1) % 16
        delay = (60.0 / (bpm * 4)) - (time.time() - s_time)
        if delay > 0: time.sleep(delay)

threading.Thread(target=clock_loop, daemon=True).start()

for ev in dev.read_loop():
    if ev.type == evdev.ecodes.EV_KEY:
        if ev.code == evdev.ecodes.KEY_B:
            stutter_roll = (ev.value in (1, 2))
        elif ev.value == 1:
            if ev.code == evdev.ecodes.KEY_SPACE: kick_on = not kick_on
            elif ev.code == evdev.ecodes.KEY_C: clap_on = not clap_on
            elif ev.code == evdev.ecodes.KEY_H: hat_on = not hat_on
            elif ev.code == evdev.ecodes.KEY_S: ride_on = not ride_on
            elif ev.code == evdev.ecodes.KEY_A: acid_on = not acid_on
            elif ev.code == evdev.ecodes.KEY_F:
                out.send(mido.Message("note_on", channel=9, note=60, velocity=120))
            elif ev.code == evdev.ecodes.KEY_K:
                acid_on = not acid_on
                hat_on = acid_on
                clap_on = acid_on
                ride_on = acid_on
            elif ev.code == evdev.ecodes.KEY_M:
                pool = [0, 36, 36, 39, 41, 43, 46, 48]
                active_pat = [random.choice(pool) for _ in range(16)]
            elif ev.code == evdev.ecodes.KEY_P:
                pat_idx = (pat_idx + 1) % len(PATTERNS)
                active_pat = list(PATTERNS[pat_idx])
            elif ev.code == evdev.ecodes.KEY_RIGHTBRACE:
                dj_hpf = min(120, dj_hpf + 15)
                out.send(mido.Message("control_change", control=5, value=dj_hpf))
            elif ev.code == evdev.ecodes.KEY_LEFTBRACE:
                dj_hpf = max(0, dj_hpf - 15)
                out.send(mido.Message("control_change", control=5, value=dj_hpf))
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
