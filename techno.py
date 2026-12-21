import evdev, mido, glob, time, threading, sys
from music import DRUM_FEELS, SCALES, TECHNO_RIFFS, build_scale, generate_pattern, mutate_pattern, quantize_pattern

out = mido.open_output("TechnoMidi", virtual=True)
devs = glob.glob("/dev/input/by-id/*-event-kbd")
if not devs: exit(1)
dev = evdev.InputDevice(devs[0])
SAMPLE_NOTES = {
    evdev.ecodes.KEY_V: 64,
    evdev.ecodes.KEY_I: 65,
    evdev.ecodes.KEY_P: 66,
    evdev.ecodes.KEY_U: 67,
}

bpm = 140.0
MIN_BPM = 60
MAX_BPM = 200
step = 0
bar_count = 0
cutoff = 80
drive = 85
delay_send = 80
DELAY_SEND_LEVELS = (0, 30, 60, 80, 100, 120)
delay_send_idx = DELAY_SEND_LEVELS.index(delay_send)
dj_hpf = 0
key_shift = 0
scale_idx = 3

kick_on = True
clap_on = True
hat_on = True
ride_on = True
grit808_on = True
acid_on = True

stutter_roll = False
tape_stop = False
tape_drag = 1.0
auto_build = False
build_step = 0
siren_on = False
recording = False
running = True

SWING_MODES = [("STRAIGHT (50%)", 0.0), ("SUBTLE (54%)", 0.08), ("909 BOUNCE (58%)", 0.16), ("HEAVY SWING (62%)", 0.24)]
swing_idx = 0

KICK_GROOVES = [
    ("STRAIGHT 4/4", [0, 4, 8, 12]),
    ("HALF-TIME STOMP", [0, 8]),
    ("DOUBLE RAVE",  [0, 4, 8, 12, 14, 15])
]
groove_idx = 0
drum_feel_idx = 0

pat_idx = 0
RIFF_NAMES = [name for name, _ in TECHNO_RIFFS]
PATTERNS = [pattern for _, pattern in TECHNO_RIFFS]
active_pat = list(PATTERNS[0])

SCENES = [
    ("INTRO", (True, False, False, False, False, False)),
    ("GROOVE", (True, True, True, False, False, True)),
    ("BREAK", (False, False, True, True, False, True)),
    ("DROP", (True, True, True, True, True, True)),
]
scene_idx = 3
pending_scene = None

out.send(mido.Message("control_change", control=1, value=cutoff))
out.send(mido.Message("control_change", control=2, value=drive))
out.send(mido.Message("control_change", control=4, value=delay_send))
out.send(mido.Message("control_change", control=5, value=dj_hpf))

def current_scale():
    return build_scale(36, SCALES[scale_idx][1], octaves=2)

def draw_ui():
    sys.stdout.write("\033[H\033[J")
    pat_str = ""
    for s in range(16):
        if s == step: pat_str += "\033[92m●\033[0m "
        elif s in (0, 4, 8, 12): pat_str += "▮ "
        else: pat_str += "· "
    
    
    print("==========================================================================")
    print(f" [SYS.07] BERGHAIN DUB CONSOLE // RIFF: #{pat_idx + 1} ({RIFF_NAMES[pat_idx]})")
    print(f" TEMPO: {bpm:.0f} BPM [-/=] | SCALE: {SCALES[scale_idx][0]} [N]")
    print(f" TRANSPOSE: {key_shift:+d} st ({('C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B')[key_shift % 12]}) | GROOVE: {KICK_GROOVES[groove_idx][0]} | SWING: {SWING_MODES[swing_idx][0]}")
    print(f" DRUM FEEL: {DRUM_FEELS[drum_feel_idx][0]} [Z] | ECHO [D]: {delay_send}/127")
    scene_name = SCENES[scene_idx][0]
    next_scene = f" | NEXT: {SCENES[pending_scene][0]} at 4-bar boundary" if pending_scene is not None else ""
    print(f" SCENE: {scene_name}{next_scene} | BAR: {bar_count % 4 + 1}/4")
    print("==========================================================================")
    print(f" STEP:  [ {pat_str}]")
    print("--------------------------------------------------------------------------")
    print(" DRUM CHANNELS:                      | LIVE WEAPONS:")
    print("  [SPACE] KICK (SIDECHAIN): [" + ("\033[92mON\033[0m" if kick_on else "\033[90m·\033[0m") + "]     |   [V] NUMBERS STATION")
    print("  [C]     CLAP:             [" + ("\033[92mON\033[0m" if clap_on else "\033[90m·\033[0m") + "]     |   [W] AIR-RAID SIREN: [" + ("\033[91mACTIVE\033[0m" if siren_on else "IDLE") + "]")
    print("  [H]     OFFBEAT HAT:      [" + ("\033[92mON\033[0m" if hat_on else "\033[90m·\033[0m") + "]     |   [Y] CYCLE 909 GROOVE SWING")
    print("  [S]     16th RIDE:        [" + ("\033[92mON\033[0m" if ride_on else "\033[90m·\033[0m") + "]     |   [F] DUB CHORD STAB")
    print("  [E] GRIT 808: " + ("ON" if grit808_on else "OFF") + "          | [J] KICK GROOVE")
    print("  [A]     303 ACID:         [" + ("\033[92mON\033[0m" if acid_on else "\033[90m·\033[0m") + "]     |   [O] FLIP OCTAVE (HIGH/LOW)")
    print("--------------------------------------------------------------------------")
    print(f" [UP/DN] CUTOFF:     {cutoff * 45 + 90} Hz")
    print(f" [LF/RT] OVERDRIVE:  {drive}% DRIVE")
    print(f" [[ / ]] DJ BASS-CUT: {dj_hpf}/127 " + ("SUB CUT" if dj_hpf > 30 else "FULL SUB"))
    print("--------------------------------------------------------------------------")
    print(" PERFORMANCE DROPS:                 | ACID GENERATORS:")
    print("  [T] HOLD TAPE-STOP BRAKE          |   [M] MUTATE IN SCALE")
    print("  [B] HOLD MACHINE-GUN ROLL         |   [G] GENERATE IN SCALE")
    print("  [X] AUTO-BUILD RISER DROP         |   [< / >] TRANSPOSE KEY (+/-)")
    print("  [F1-F4] QUEUE SCENE (APPLIES EVERY 4 BARS)")
    print("  [I] RADIO SCAN [P] BEACON [U] STEEL HIT")
    print("  [K] TOGGLE NON-KICK PARTS         |   RIFFS: [1] [2] [3] [4] [5] [6] [7] [8]")
    print("  [R] RECORD WAV: " + ("\033[91m● LIVE\033[0m" if recording else "OFF") + "           |   [Q] EXIT SYSTEM")
    print("==========================================================================")

def clock_loop():
    global step, bar_count, tape_drag, auto_build, build_step
    global pending_scene, scene_idx, kick_on, clap_on, hat_on, ride_on, grit808_on, acid_on
    while running:
        s_time = time.time()
        if step == 0 and bar_count % 4 == 0 and pending_scene is not None:
            scene_idx = pending_scene
            kick_on, clap_on, hat_on, ride_on, grit808_on, acid_on = SCENES[scene_idx][1]
            pending_scene = None

        if tape_stop:
            tape_drag = min(5.0, tape_drag + 0.6)
            out.send(mido.Message("pitchwheel", channel=0, pitch=-8192))
        else:
            if tape_drag > 1.0:
                tape_drag = 1.0
                out.send(mido.Message("pitchwheel", channel=0, pitch=0))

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
            kick_steps = KICK_GROOVES[groove_idx][1]
            _, clap_steps, hat_steps, ride_steps, grit808_steps = DRUM_FEELS[drum_feel_idx]
            if kick_on and step in kick_steps:
                out.send(mido.Message("note_on", channel=9, note=36, velocity=120))
            if clap_on and step in clap_steps:
                out.send(mido.Message("note_on", channel=9, note=38, velocity=115))
            if hat_on and step in hat_steps:
                out.send(mido.Message("note_on", channel=9, note=42, velocity=100))
            if ride_on and step in ride_steps:
                out.send(mido.Message("note_on", channel=9, note=51, velocity=90))
            if grit808_on and step in grit808_steps:
                out.send(mido.Message("note_on", channel=9, note=56, velocity=85))
            if acid_on:
                note = active_pat[step]
                if note > 0:
                    out.send(mido.Message("note_on", channel=0, note=note + key_shift, velocity=115))
        
        draw_ui()
        base_dur = 60.0 / (bpm * 4)
        swing_off = SWING_MODES[swing_idx][1]
        step_factor = (1.0 + swing_off) if (step % 2 == 0) else (1.0 - swing_off)
        step_dur = base_dur * step_factor * tape_drag
        if step == 15:
            bar_count += 1
        step = (step + 1) % 16
        delay = step_dur - (time.time() - s_time)
        if delay > 0: time.sleep(delay)

threading.Thread(target=clock_loop, daemon=True).start()

for ev in dev.read_loop():
    if ev.type == evdev.ecodes.EV_KEY:
        if ev.code == evdev.ecodes.KEY_B:
            stutter_roll = (ev.value in (1, 2))
        elif ev.code == evdev.ecodes.KEY_T:
            tape_stop = (ev.value in (1, 2))
        elif ev.value == 1:
            if ev.code == evdev.ecodes.KEY_SPACE: kick_on = not kick_on
            elif ev.code == evdev.ecodes.KEY_C: clap_on = not clap_on
            elif ev.code == evdev.ecodes.KEY_H: hat_on = not hat_on
            elif ev.code == evdev.ecodes.KEY_S: ride_on = not ride_on
            elif ev.code == evdev.ecodes.KEY_E: grit808_on = not grit808_on
            elif ev.code == evdev.ecodes.KEY_A: acid_on = not acid_on
            elif ev.code in SAMPLE_NOTES:
                out.send(mido.Message("note_on", channel=9, note=SAMPLE_NOTES[ev.code], velocity=120))
            elif ev.code == evdev.ecodes.KEY_W:
                siren_on = not siren_on
                out.send(mido.Message("note_on", channel=9, note=62, velocity=127 if siren_on else 0))
            elif ev.code == evdev.ecodes.KEY_Y:
                swing_idx = (swing_idx + 1) % len(SWING_MODES)
            elif ev.code == evdev.ecodes.KEY_Z:
                drum_feel_idx = (drum_feel_idx + 1) % len(DRUM_FEELS)
            elif ev.code == evdev.ecodes.KEY_J:
                groove_idx = (groove_idx + 1) % len(KICK_GROOVES)
            elif ev.code == evdev.ecodes.KEY_X:
                auto_build = True
                build_step = 0
            elif ev.code == evdev.ecodes.KEY_F:
                out.send(mido.Message("note_on", channel=9, note=60, velocity=120))
            elif ev.code == evdev.ecodes.KEY_K:
                acid_on = not acid_on
                hat_on = acid_on
                clap_on = acid_on
                ride_on = acid_on
                grit808_on = acid_on
            elif ev.code == evdev.ecodes.KEY_O:
                active_pat = [(n + 12 if n < 48 else n - 12) if n > 0 else 0 for n in active_pat]
            elif ev.code == evdev.ecodes.KEY_DOT:
                key_shift = min(12, key_shift + 1)
            elif ev.code == evdev.ecodes.KEY_COMMA:
                key_shift = max(-12, key_shift - 1)
            elif ev.code == evdev.ecodes.KEY_MINUS:
                bpm = max(MIN_BPM, bpm - 2)
            elif ev.code == evdev.ecodes.KEY_EQUAL:
                bpm = min(MAX_BPM, bpm + 2)
            elif ev.code == evdev.ecodes.KEY_N:
                scale_idx = (scale_idx + 1) % len(SCALES)
                active_pat = quantize_pattern(active_pat, current_scale())
            elif ev.code == evdev.ecodes.KEY_M:
                active_pat = mutate_pattern(active_pat, current_scale())
            elif ev.code == evdev.ecodes.KEY_G:
                active_pat = generate_pattern(current_scale())
            elif ev.code in (evdev.ecodes.KEY_F1, evdev.ecodes.KEY_F2,
                             evdev.ecodes.KEY_F3, evdev.ecodes.KEY_F4):
                pending_scene = ev.code - evdev.ecodes.KEY_F1
            elif ev.code in (evdev.ecodes.KEY_1, evdev.ecodes.KEY_2, evdev.ecodes.KEY_3, evdev.ecodes.KEY_4,
                             evdev.ecodes.KEY_5, evdev.ecodes.KEY_6, evdev.ecodes.KEY_7, evdev.ecodes.KEY_8):
                num_map = {evdev.ecodes.KEY_1:0, evdev.ecodes.KEY_2:1, evdev.ecodes.KEY_3:2, evdev.ecodes.KEY_4:3,
                           evdev.ecodes.KEY_5:4, evdev.ecodes.KEY_6:5, evdev.ecodes.KEY_7:6, evdev.ecodes.KEY_8:7}
                pat_idx = num_map[ev.code]
                active_pat = quantize_pattern(PATTERNS[pat_idx], current_scale())
            elif ev.code == evdev.ecodes.KEY_D:
                delay_send_idx = (delay_send_idx + 1) % len(DELAY_SEND_LEVELS)
                delay_send = DELAY_SEND_LEVELS[delay_send_idx]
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
