#!/usr/bin/env sh
# Compatibility entry point for the isolated backend suite.
exec sh "$(dirname "$0")/test.sh" "$@"
