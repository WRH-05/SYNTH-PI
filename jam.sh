#!/bin/bash
killall fluidsynth python3 2>/dev/null

echo "1. Starting FluidSynth Sound Engine..."
fluidsynth -s -a alsa -m alsa_seq -r 44100 -o audio.alsa.device=hw:0 /usr/share/sounds/sf2/FluidR3_GM.sf2 >/dev/null 2>&1 &
sleep 2

echo "2. Starting Controller..."
python3 ~/synth/jam.py &
JAM_PID=$!
sleep 1

echo "3. Linking MIDI..."
aconnect "JamMidi" "FLUID Synth" 2>/dev/null || aconnect 129:0 128:0 2>/dev/null

trap "killall fluidsynth python3 2>/dev/null; exit" SIGINT SIGTERM EXIT
wait $JAM_PID
