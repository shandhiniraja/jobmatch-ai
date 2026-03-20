#!/bin/bash
uvicorn backend.api_adk_server:app --reload --host 0.0.0.0 --port 8000
