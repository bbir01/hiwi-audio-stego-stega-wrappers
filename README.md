# stego-testsuite
- this repository provides a unified docker-based wrapper strucure for 
- `update_repo.sh`: use to load latest version of the repos
### Input: Dataset
- `io/dataset/ihmmsec24audio/`: IHMMSEC24 Paper
- `conv_audio.sh`: convert dataset to different formats with different sample rates using ffmpeg; output will be saved to `io/dataset/<format>/<samplerate>-<name>.<ext>`
### The A-Files
- `taf-wrapper/`: https://github.com/pawel-kaczmarek/The-A-Files
### Small Audio Tool(kit)
- `sat-wrapper/`: https://github.com/Maxnor899/small-audio-toolkit
### Dockerization
- infrastructure: `taf/Dockerfile`, `taf/requirements.txt`
- test logic: `taf/entrypoint.py`
- `build.sh`: build and tag image
- `run-taf.sh`: run stego generator
- `run-sat.sh`: run stego analysis
### Output
- `io/log.json`: JSON log
- `io/tab<samplerate>.csv`: CSV table
- `jp.sh`: search and filter JSON results
### Examples
- `./run-taf.sh io/dataset/ihmmsec24audio`
- `./run-sat.sh io/dataset/ihmmsec24audio --config io/SAT_protocols/07_steganography.yaml`
- `./run-sat.sh io/_output-taf --config io/SAT_protocols/07_steganography_nodiff.yaml`
steganography docker infrastructure in the audio domain with wrappers for 'The-A-Files' (TAF, https://github.com/pawel-kaczmarek/The-A-Files) to create stego embeddings from covers, and 'small-audio-toolkit' (SAT, https://github.com/Maxnor899/small-audio-toolkit) to analyse generated stego samles
