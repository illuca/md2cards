#!/bin/bash
# Wrapper script for Xiaohongshu formatter with Cairo+Pango
# Sets required library paths before running Python

export DYLD_LIBRARY_PATH="/opt/homebrew/lib:$DYLD_LIBRARY_PATH"
export GI_TYPELIB_PATH="/opt/homebrew/lib/girepository-1.0:$GI_TYPELIB_PATH"

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Run the Python CLI with all arguments passed through
"$SCRIPT_DIR/.venv/bin/python" -m xiaohongshu.cli "$@"
