#!/bin/bash

INPUT="io/dataset/ihmmsec24audio"
OUTPUT="io/dataset"

SAMPLE_RATES=("16000" "44100")
FORMATS=("aiff" "au" "flac" "mp3" "ogg" "wav")

# create output directory for each format
for fmt in "${FORMATS[@]}"; do
    rm -drf "${OUTPUT}/${fmt}"
    mkdir -p "${OUTPUT}/${fmt}"
done

for sr in "${SAMPLE_RATES[@]}"; do
    for file in "${INPUT}"/*.wav; do
        filename=$(basename "$file" .wav)

        # ffmpeg -y -i "$file" -ar $sr -ac 1 -codec:a aac -b:a 192k "${OUTPUT}/aac/${sr}-${filename}.aac"
        ffmpeg -y -i "$file" -ar $sr -ac 1 "${OUTPUT}/aiff/${sr}-${filename}.aiff"
        ffmpeg -y -i "$file" -ar $sr -ac 1 "${OUTPUT}/au/${sr}-${filename}.au"
        ffmpeg -y -i "$file" -ar $sr -ac 1 "${OUTPUT}/flac/${sr}-${filename}.flac"
        ffmpeg -y -i "$file" -ar $sr -ac 1 -codec:a libmp3lame -b:a 192k "${OUTPUT}/mp3/${sr}-${filename}.mp3"
        ffmpeg -y -i "$file" -ar $sr -ac 1 -codec:a libvorbis "${OUTPUT}/ogg/${sr}-${filename}.ogg"
        # ffmpeg -y -i "$file" -ar $sr -ac 1 -codec:a libopus "${OUTPUT}/opus/${sr}-${filename}.opus"
        ffmpeg -y -i "$file" -ar $sr -ac 1 "${OUTPUT}/wav/${sr}-${filename}.wav"
    done
done

echo "Done!"
