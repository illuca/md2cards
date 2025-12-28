#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Xiaohongshu Image Formatter

Main entry point for the xiaohongshu formatter tool.
Converts markdown text to Xiaohongshu-optimized images using text-first approach.
"""

import sys
from xiaohongshu.cli import main

if __name__ == "__main__":
    sys.exit(main())
