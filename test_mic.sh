#!/bin/bash

# Test microphone by recording and sending to Rhasspy
# This records 3 seconds of audio from your Mac's mic and sends it to Rhasspy

echo "Recording 3 seconds from microphone..."
sox -d -r 16000 -c 1 -b 16 /tmp/test.wav trim 0 3

echo "Sending to Rhasspy..."
curl -X POST "http://localhost:12101/api/speech-to-intent" \
  -H "Content-Type: audio/wav" \
  --data-binary "@/tmp/test.wav"

echo ""
echo "Done!"
