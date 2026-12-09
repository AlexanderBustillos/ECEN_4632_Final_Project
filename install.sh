#!/usr/bin/bash

(
    cd interfaces
    npm i
)

(
    cd processing

    # Create virtual environment
    if ! [ -d .venv ]; then
        python3 -m venv .venv
    fi

    # Activate virtual environment
    . .venv/bin/activate
    pip install -r requirements.txt
)

(
    cd processing/zipformer
    
    # Download
    wget https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-streaming-zipformer-en-2023-06-26.tar.bz2

    # Unpack
    tar xvf sherpa-onnx-streaming-zipformer-en-2023-06-26.tar.bz2
    mv sherpa-onnx-streaming-zipformer-en-2023-06-26/* .

    # Cleanup
    rm -r sherpa-onnx-streaming-zipformer-en-2023-06-26.tar.bz2 sherpa-onnx-streaming-zipformer-en-2023-06-26

)

(
    cd processing/3dspeaker

    wget https://github.com/k2-fsa/sherpa-onnx/releases/download/speaker-recongition-models/3dspeaker_speech_campplus_sv_en_voxceleb_16k.onnx 
)