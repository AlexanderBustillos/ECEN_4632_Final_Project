#!/usr/bin/bash

(
    . .venv/bin/activate
    cd processing
    ./serve.sh
) &

(
    cd interface
    vite build
    vite preview --host --port 5173
)
