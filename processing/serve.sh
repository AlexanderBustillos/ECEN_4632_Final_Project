#!/usr/bin/bash
# Run main python server

uvicorn main:app --host 0.0.0.0 --port 8080 --reload