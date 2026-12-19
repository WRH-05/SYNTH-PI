#!/bin/bash
killall pd python3 2>/dev/null
pd -nogui -alsa -audiooutdev 1 -noadc -alsamidi -mididev 1 -send "pd dsp 1" ~/synth/techno.pd &
PD_PID=$!
sleep 1.5
python3 ~/synth/techno.py &
PY_PID=$!
sleep 1
aconnect "TechnoMidi" "Pure Data" 2>/dev/null || aconnect 129:0 128:0 2>/dev/null
trap "kill $PD_PID $PY_PID 2>/dev/null; exit" SIGINT SIGTERM EXIT
wait $PY_PID
