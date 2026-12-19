import evdev, mido, glob, time, threading, sys, random

out = mido.open_output("TechnoMidi", virtual=True)
devs = glob.glob("/dev/input/by-id/*-event-kbd")
if not devs: exit(1)
dev = evdev.InputDevice(devs[0])

bpm = 140.0
step = 0
cutoff = 80
drive = 85
delay_send = 80
dj_hpf = 0
key_shift = 0

# Drum Channels
kick_on = True
clap_on = True
hat_on = True
ride_on = True
anvil_on = True
acid_on = True

# Performance Modes
stutter_roll = False
tape_stop = False
tape_drag = 1.0
auto_build = False
build_step = 0
recording = False
running = True

# Drum Groove Modes
KICK_GROOVES = [
    ("STRAIGHT 4/4", [0, 4, 8, 12]),
    ("BROKEN BEAT",  [0, 3, 6, 10, 12]),
    ("DOUBLE RAVE",  [0, 4, 8, 12, 14, 15])
]
groove_idx = 0

# 8 Classic Techno Acid Riffs
RIFF_NAMES = [
    "Rolling Hypnotic", "4 AM Octave Squelch", "Syncopated Drive", "Industrial Dark",
    "Plastikman Minimal", "90s Rave Euphoria", "Chaotic Gabber", "Cascading Arp"
]
PATTERNS = [
    [36, 0, 36, 48, 0, 39, 36, 0, 41, 0, 36, 48, 39, 0, 43, 36],
    [36, 48, 36, 48, 39, 0, 41, 48, 36, 48, 43, 41, 48, 46, 43, 39],
    [36, 0, 39, 0, 41, 36, 0, 43, 0, 41, 39, 0, 36, 48, 46, 0],
    [36, 36, 0, 36, 0, 0, 36, 0, 36, 36, 0, 39, 36, 0, 41, 0],
    [36, 0, 0, 0, 36, 0, 0, 39, 0, 0, 36, 0, 0, 0, 41, 0],
    [48, 46, 43, 41, 39, 41, 43, 46, 48, 51, 48, 46, 43, 39, 41, 36],
    [36, 39, 36, 41, 36, 43, 36, 46, 48, 46, 43, 41, 39, 36, 48, 36],
    [36, 39, 41, 43, 48, 43, 41, 39, 36, 39, 41, 43, 48, 51, 48, 43]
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
    
    c_b = "█" * int(cutoff / 6) + "░" * (21 - int(cutoff / 6))
    d_b = "█" * int(drive / 6) + "░" * (21 - int(drive / 6))
    h_b = "█" * int(dj_hpf / 6) + "░" * (21 - int(dj_hpf / 6))
    
    print("==========================================================================")
    print(f" [SYS.06] BERGHAIN SUITE // RIFF: #{pat_idx + 1} ({RIFF_NAMES[pat_idx]})")
    print(f" TEMPO: {bpm} BPM | GROOVE: {KICK_GROOVES[groove_idx][0]} | KEY: " + (f"+{key_shift}" if key_shift >= 0 else str(key_shift)) + " ST")
    print("==========================================================================")
    print(f" STEP:  [ {pat_str}]")
    print("--------------------------------------------------------------------------")
    print(" DRUM MUTES:                        | SOUND SCULPTING:")
    print("  [SPACE] KICK (909):   [" + ("\033[92mON\033[0m" if kick_on else "\033[90m·\033[0m") + "]        |   [UP/DN] CUTOFF:      [" + c_b + "]")
    print("  [C]     CLAP:         [" + ("\033[92mON\033[0m" if clap_on else "\033[90m·\033[0m") + "]        |   [LF/RT] OVERDRIVE:   [" + d_b + "]")
    print("  [H]     OFFBEAT HAT:  [" + ("\033[92mON\033[0m" if hat_on else "\033[90m·\033[0m") + "]        |   [[ / ]] DJ BASS-KILL:[" + h_b + "] " + ("\033[91mCUT\033[0m" if dj_hpf > 30 else "SUB"))
    print("  [S]     16th RIDE:    [" + ("\033[92mON\033[0m" if ride_on else "\033[90m·\033[0m") + "]        |   [D]     ECHO DUB:    [TOGGLE SEND]")
    print("  [E]     METAL ANVIL:  [" + ("\033[92mON\033[0m" if anvil_on else "\033[90m·\033[0m") + "]        |   [F]     DUB CHORD STAB")
    print("  [A]     303 ACID:     [" + ("\033[92mON\033[0m" if acid_on else "\033[90m·\033[0m") + "]        |   [O]     OCTAVE FLIP (HIGH/LOW)")
    print("--------------------------------------------------------------------------")
    print(" LIVE DROP WEAPONS:")
    print("  [T] HOLD TAPE-STOP BRAKE          |   [B] HOLD MACHINE-GUN ROLL")
    print("  [X] AUTO-BUILD RISER DROP         |   [J] SWITCH KICK GROOVE")
    print("  [K] SOLO KICK BREAKDOWN           |   [< / >] TRANSPOSE KEY (+/-)")
    print("--------------------------------------------------------------------------")
    print(" ACID ALGORITHMS:")
    print("  [M] SMART MUTATE (Evolves riff)   |   [G] GENERATE NEW PATTERN")
    print("  RIFF PRESETS: [1] [2] [3] [4] [5] [6] [7] [8]")
    print("  [R] Record WAV: " + ("\033[91m● LIVE\033[0m" if recording else "OFF") + "            |   [Q] Exit")
    print("==========================================================================")

def clock_loop():
    global step, tape_drag, auto_build, build_step
    while running:
        s_time = time.time()
        
        # Tape Stop Brake Logic
        if tape_stop:
            tape_drag = min(5.0, tape_drag + 0.6)
            out.send(mido.Message("pitchwheel", channel=0, pitch=-8192))
        else:
            if tape_drag > 1.0:
                tape_drag = 1.0
                out.send(mido.Message("pitchwheel", channel=0, pitch=0))

        # Auto-Build Snare Riser Mode
        if auto_build:
            vel = min(127, 60 + build_step * 4)
            out.send(mido.Message("note_on", channel=9, note=38, velocity=vel))
            build_step += 1
            if build_step >= 16:
                auto_build = False
                build_step = 0
        elif stutter_roll:
            out.send(mido.Message("note_on", channel=9, note=38, velocity=115))
            if step % 2 == 0:
                out.send(mido.Message("note_on", channel=9, note=36, velocity=125))
        elif not tape_stop:
            # Kick using active groove
            kick_steps = KICK_GROOVES[groove_idx][1]
            if kick_on and step in kick_steps:
                out.send(mido.Message("note_on", channel=9, note=36, velocity=120))
            if clap_on and step in (4, 12):
                out.send(mido.Message("note_on", channel=9, note=38, velocity=115))
            if hat_on and step in (2, 6, 10, 14):
                out.send(mido.Message("note_on", channel=9, note=42, velocity=100))
            if ride_on and step % 2 == 1:
                out.send(mido.Message("note_on", channel=9, note=51, velocity=90))
            if anvil_on and step % 7 == 0:
                out.send(mido.Message("note_on", channel=9, note=56, velocity=85))
            if acid_on:
                note = active_pat[step]
                if note > 0:
                    out.send(mido.Message("note_on", channel=0, note=note + key_shift, velocity=115))
        
        draw_ui()
        step = (step + 1) % 16
        step_duration = (60.0 / (bpm * 4)) * tape_drag
        delay = step_duration - (time.time() - s_time)
        if delay > 0: time.sleep(delay)

threading.Thread(target=clock_loop, daemon=True).start()

for ev in dev.read_loop():
    if ev.type == evdev.ecodes.EV_KEY:
        if ev.code == evdev.ecodes.KEY_B:
            stutter_roll = (ev.value in (1, 2))
        elif ev.code == evdev.ecodes.KEY_T:
            tape_stop = (ev.value in (1, 2))
        elif ev.value == 1:
            # Drum Channel Toggles
            if ev.code == evdev.ecodes.KEY_SPACE: kick_on = not kick_on
            elif ev.code == evdev.ecodes.KEY_C: clap_on = not clap_on
            elif ev.code == evdev.ecodes.KEY_H: hat_on = not hat_on
            elif ev.code == evdev.ecodes.KEY_S: ride_on = not ride_on
            elif ev.code == evdev.ecodes.KEY_E: anvil_on = not anvil_on
            elif ev.code == evdev.ecodes.KEY_A: acid_on = not acid_on
            
            # Live Drops & Variations
            elif ev.code == evdev.ecodes.KEY_X:
                auto_build = True
                build_step = 0
            elif ev.code == evdev.ecodes.KEY_J:
                groove_idx = (groove_idx + 1) % len(KICK_GROOVES)
            elif ev.code == evdev.ecodes.KEY_F:
                out.send(mido.Message("note_on", channel=9, note=60, velocity=120))
            elif ev.code == evdev.ecodes.KEY_K:
                acid_on = not acid_on
                hat_on = acid_on
                clap_on = acid_on
                ride_on = acid_on
                anvil_on = acid_on
            elif ev.code == evdev.ecodes.KEY_O:
                # Octave Flip (+12 or -12)
                active_pat = [(n + 12 if n < 48 else n - 12) if n > 0 else 0 for n in active_pat]
                
            # Key Transposition (< and > / Comma and Dot)
            elif ev.code == evdev.ecodes.KEY_DOT:
                key_shift = min(12, key_shift + 1)
            elif ev.code == evdev.ecodes.KEY_COMMA:
                key_shift = max(-12, key_shift - 1)
                
            # Smart Mutate (Alters 2-3 notes without ruining groove)
            elif ev.code == evdev.ecodes.KEY_M:
                pool = [36, 39, 41, 43, 46, 48]
                for _ in range(3):
                    idx = random.randint(0, 15)
                    active_pat[idx] = random.choice(pool) if random.random() > 0.3 else 0
                    
            # Generative Acid (Complete reshuffle in Phrygian)
            elif ev.code == evdev.ecodes.KEY_G:
                scale = [36, 37, 40, 41, 43, 45, 48]
                active_pat = [random.choice(scale) if random.random() > 0.4 else 0 for _ in range(16)]
                active_pat[0] = 36 # Anchor the downbeat
                
            # 8 Pattern Presets
            elif ev.code in (evdev.ecodes.KEY_1, evdev.ecodes.KEY_2, evdev.ecodes.KEY_3, evdev.ecodes.KEY_4,
                             evdev.ecodes.KEY_5, evdev.ecodes.KEY_6, evdev.ecodes.KEY_7, evdev.ecodes.KEY_8):
                num_map = {evdev.ecodes.KEY_1:0, evdev.ecodes.KEY_2:1, evdev.ecodes.KEY_3:2, evdev.ecodes.KEY_4:3,
                           evdev.ecodes.KEY_5:4, evdev.ecodes.KEY_6:5, evdev.ecodes.KEY_7:6, evdev.ecodes.KEY_8:7}
                pat_idx = num_map[ev.code]
                active_pat = list(PATTERNS[pat_idx])
                
            # Sound Knobs
            elif ev.code == evdev.ecodes.KEY_D:
                delay_send = 0 if delay_send >= 100 else delay_send + 30
                out.send(mido.Message("control_change", control=4, value=delay_send))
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
