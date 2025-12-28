#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Xiaohongshu Image Formatter

A text-first markdown to image converter optimized for Xiaohongshu (小红书) posts.
Intelligently chunks markdown content before rendering to provide better pagination control.
"""

__version__ = "2.0.0"
__author__ = "Alfred Split Images"

from xiaohongshu.chunker import parse_markdown, chunk_elements
from xiaohongshu.templates import Template, load_template
from xiaohongshu.renderer import render_chunks
from xiaohongshu.preview import show_preview

__all__ = [
    "parse_markdown",
    "chunk_elements",
    "Template",
    "load_template",
    "render_chunks",
    "show_preview",
]
