#!/bin/bash
# Runs the harness's syntax check (executes nothing) on one substituted program; logs to checks/.
rel="$1"
cfg=$(echo "$rel" | cut -d/ -f2)
log="variants/wave-1b/substitutions/absys/checks/$(echo "$rel" | tr '/' '_').log"
container run --rm --platform linux/amd64 --volume .:/work --volume variants/wave-1b/substitutions/absys:/out --workdir /work cp-agent-systems:spec-1.0 harnesses/absys/check "$cfg" "/out/$rel" > "$log" 2>&1
echo "exit $?" >> "$log"
