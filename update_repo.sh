#!/bin/bash

TAF="./taf-wrapper"
SAT="./sat-wrapper"

rm -drf $TAF/_git
rm -drf $TAF/TAF
rm -drf $SAT/_git
rm -drf $SAT/SAT
rm -drf $SAT/Analysis_Workspace
rm -drf io/SAT_protocols

git clone https://github.com/pawel-kaczmarek/The-A-Files $TAF/_git
git clone https://github.com/Maxnor899/small-audio-toolkit $SAT/_git

mv $TAF/_git/TAF $TAF/TAF
mv $SAT/_git/audio_toolkit $SAT/SAT
mv $SAT/_git/Analysis_Workspace $SAT/Analysis_Workspace

mkdir io/SAT_protocols
cp -r $SAT/Analysis_Workspace/01_protocols/01_Baseline/*.yaml io/SAT_protocols/.
cp -r $SAT/Analysis_Workspace/01_protocols/02_Focused/*.yaml io/SAT_protocols/.
git apply update_protocol_07.patch
cp io/SAT_protocols/07_steganography.yaml io/SAT_protocols/07_steganography_nodiff.yaml
git apply update_protocol_07_nodiff.patch
