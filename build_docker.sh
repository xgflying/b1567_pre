#!/bin/bash
NAMESPACE="${1:-codebase_b1567_app}"
docker build -t "$NAMESPACE" .