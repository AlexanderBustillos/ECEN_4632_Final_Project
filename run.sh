#!/usr/bin/bash

(
    . .venv/bin/activate
    cd processing
    ./serve.sh
) &

(
    cd interface
    vite build
    vite preview --port 5173
)
