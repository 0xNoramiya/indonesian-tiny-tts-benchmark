#!/bin/bash
# Downloads the engines at the tested versions into engines/, checks them, and makes one Python environment for each. Needs git, curl and uv.
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p engines/{tiny-voca-id/standard,tiny-voca-id/light,tutur,piper,arbotts,sanotts} env
HF=https://huggingface.co
clone() { [ -d "$3/.git" ] || git clone -q "https://github.com/$1" "$3"; git -C "$3" checkout -q "$2"; }
get() { [ -s "$2" ] || curl -fsSL -o "$2" "$1"; echo "$3  $2" | sha256sum -c --quiet; }

M=$HF/kudaliar/tiny-voca-id/resolve/0b1b4d34ebbaaa913c57a2aeb1bc006a2f69afbe
get $M/model-fp16.onnx engines/tiny-voca-id/standard/model-fp16.onnx 14bb6be433017345a961b0749f58c337767c833a96f328326aa7378bb58cc7f8
get $M/model.json engines/tiny-voca-id/standard/model.json dba087c59af54a86bf5aed0a93ed611e0570743c9db604cb44b3ee7de9437b11
get $M/bawaan/model-fp16.onnx engines/tiny-voca-id/light/model-fp16.onnx 4613d63a4490e6319c980208db4af69639eb49dffe829f01472978c99dee2e31
get $M/bawaan/model.json engines/tiny-voca-id/light/model.json deb1debd62604d948a9a31b3a51b8da79acbde40e070b7c69fc89ab22fb1e5f7

M=$HF/sansaks/tutur/resolve/402f9492bf40adb65d2a49ef65b4a932592421ec
get $M/tutur_fp16.npz engines/tutur/tutur_fp16.npz 2178a9ba020662e95aa15434c9836947edbf2c336a40472169d12584aa275f83
get $M/config.json engines/tutur/config.json e9745befade9869fc28a9200dea39adc90f1161e37d363033d632279dec98903
get $M/tutur_engine.py engines/tutur/tutur_engine.py 818d313f69d44a39cae344592d8e4301a29467d47499d6bc28a457eeb3d13cf4

M=$HF/rhasspy/piper-voices/resolve/6992629d6fdfcf57cbf19cae34e747a532a390f6/id/id_ID/news_tts/medium
get $M/id_ID-news_tts-medium.onnx engines/piper/id_ID-news_tts-medium.onnx 8c57c071ceef15308b56d7a6860b096d4c85d18195ad62fb118bfa7e7e48163f
get $M/id_ID-news_tts-medium.onnx.json engines/piper/id_ID-news_tts-medium.onnx.json aaf5db003f2cfcd478340b52abe7cdea2f68dbdfe503c677f03470fa4f90b8fd

clone ARBO-TEAM/arboTTS 49b73c75a7e5b1156e1dda685181e35fee3043d5 engines/arbotts/code
get $HF/arbo-team/arbotts-nina-v3/resolve/79ce45d25753e0ab3795199d9b7a9a392e6041ef/arbotts_v3_nina_fp32.onnx \
  engines/arbotts/arbotts_v3_nina_fp32.onnx 27c8d32d25c6ac85aad9e924533ba3d2fde307f9ac380ec43b47f2027b312e68
cp engines/arbotts/code/arbotts_v3_nina_fp32.onnx.json engines/arbotts/
clone Ampixa/sanoTTS 9d25bf9d8d4d092e679c838812d06ea3d2c8bea7 engines/sanotts/code
clone ARBO-TEAM/arbo-tts-bench-id 85a635a0fcdab8a652d158b88cb77de592017af9 engines/bench

venv() { [ -d "env/$1" ] || uv venv -q --python 3.12 "env/$1"; uv pip install -q --python "env/$1/bin/python" "${@:2}"; }
venv tutur numpy==2.5.5
venv tiny-voca-id numpy==2.5.5 onnxruntime==1.32.0 "git+https://github.com/0xNoramiya/tiny-voca-id@f0b0eade4c3d69e4f67222fed65fde6832949647"
venv piper numpy==2.5.5 onnxruntime==1.32.0 piper-tts==1.9.2
venv arbotts numpy==2.3.5 onnxruntime==1.32.0 phonemizer==3.6.0 espeakng-loader==0.2.4 huggingface-hub==2.8.0 \
  librosa==1.0.1 scipy==1.18.1 soundfile==0.14.0 pyyaml==6.0.5 edge-tts==7.4.3
