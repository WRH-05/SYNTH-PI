#!/bin/bash
killall pd python3 2>/dev/null

echo "1. Starting Pure Data Audio Engine..."
pd -nogui -alsa -audiooutdev 1 -noadc -alsamidi -mididev 1 -send "pd dsp 1" ~/synth/synth.pd &
PD_PID=$!
sleep 1.5

echo "2. Starting Keyboard Controller..."
python3 ~/synth/keys.py &
KEY_PID=$!
sleep 1.5

echo "3. Connecting MIDI cable..."
aconnect "RtMidiOut Client" "Pure Data" 2>/dev/null || aconnect 129:0 128:0 2>/dev/null
echo "Ready!"

trap "kill $PD_PID $KEY_PID 2>/dev/null; exit" SIGINT SIGTERM EXIT
wait $KEY_PID
