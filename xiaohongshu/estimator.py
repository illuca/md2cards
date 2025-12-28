#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Height Estimation Module

Estimates rendered height of markdown elements using font metrics.
"""

from PIL import ImageFont
from typing import List
import os


# Font cache to avoid reloading same fonts
_font_cache = {}


def get_font(template, element_type: str, is_bold: bool = False):
    """
    Get font object for given element type from template.

    Uses caching to avoid reloading fonts.

    Args:
        template: Template object with font definitions
        element_type: One of 'h1', 'h2', 'h3', 'normal', 'list'
        is_bold: Whether to use bold variant

    Returns:
        PIL ImageFont object
    """
    # Map element type to font key
    if element_type == "heading":
        # Will be handled by level in caller
        font_key = "normal"
    elif element_type == "list_item":
        font_key = "list"
    else:
        font_key = "normal"

    # Get font config from template
    font_config = template.fonts.get(font_key, template.fonts["normal"])

    # Create cache key
    cache_key = (font_config["family"], font_config["size"], is_bold)

    # Check cache
    if cache_key in _font_cache:
        return _font_cache[cache_key]

    # Load font
    font_family = font_config["family"]
    font_size = font_config["size"]

    # Try to load system font
    font = _load_system_font(font_family, font_size, is_bold)

    # Cache and return
    _font_cache[cache_key] = font
    return font


def _load_system_font(family: str, size: int, bold: bool = False):
    """
    Load system font with fallback chain.

    macOS font paths:
    - PingFang SC: /System/Library/Fonts/PingFang.ttc
    - STHeiti: /System/Library/Fonts/STHeiti Medium.ttc
    - Helvetica: /System/Library/Fonts/Helvetica.ttc
    """
    system_fonts = [
        # macOS Chinese fonts
        '/System/Library/Fonts/PingFang.ttc',
        '/System/Library/Fonts/STHeiti Medium.ttc',
        '/System/Library/Fonts/STHeiti Light.ttc',
        '/System/Library/Fonts/Helvetica.ttc',
        # Fallback
        '/Library/Fonts/Arial.ttf',
        '/System/Library/Fonts/Supplemental/Arial.ttf',
    ]

    for font_path in system_fonts:
        if os.path.exists(font_path):
            try:
                return ImageFont.truetype(font_path, size)
            except Exception:
                continue

    # Last resort: default font
    try:
        return ImageFont.truetype("arial.ttf", size)
    except Exception:
        return ImageFont.load_default()


def wrap_text(text: str, font, max_width: int) -> List[str]:
    """
    Wrap text to fit within max_width using font metrics.

    For CJK text, can break at any character.
    For Latin text, prefer word boundaries.

    Args:
        text: Text to wrap
        font: PIL ImageFont object
        max_width: Maximum width in pixels

    Returns:
        List of wrapped lines
    """
    if not text:
        return []

    # Check if text fits in one line
    if font.getlength(text) <= max_width:
        return [text]

    lines = []
    words = text.split(' ')

    current_line = []
    for word in words:
        # Check if word alone exceeds max width
        word_width = font.getlength(word)
        if word_width > max_width:
            # Need to split word character by character
            if current_line:
                lines.append(' '.join(current_line))
                current_line = []

            # Split word into characters
            current_word_part = []
            for char in word:
                test_text = ''.join(current_word_part + [char])
                if font.getlength(test_text) > max_width:
                    if current_word_part:
                        lines.append(''.join(current_word_part))
                        current_word_part = [char]
                    else:
                        # Single character exceeds width - just add it
                        lines.append(char)
                        current_word_part = []
                else:
                    current_word_part.append(char)

            if current_word_part:
                current_line.append(''.join(current_word_part))
        else:
            # Try adding word to current line
            test_line = ' '.join(current_line + [word]) if current_line else word
            test_width = font.getlength(test_line)

            if test_width > max_width and current_line:
                # Current line is full, start new line
                lines.append(' '.join(current_line))
                current_line = [word]
            else:
                current_line.append(word)

    # Add remaining line
    if current_line:
        lines.append(' '.join(current_line))

    return lines if lines else [text]


def estimate_element_height(element, template) -> float:
    """
    Estimate rendered height of a markdown element.

    Accounts for:
    - Font size and line spacing
    - Text wrapping based on content width
    - Paragraph spacing

    Args:
        element: Element object from chunker
        template: Template object with dimensions and spacing

    Returns:
        Estimated height in pixels
    """
    if element.type == "empty":
        # Empty lines add paragraph spacing
        return template.fonts["normal"]["size"] * template.spacing["paragraph"]

    # Get appropriate font
    if element.type == "heading":
        if element.level == 1:
            font_config = template.fonts["h1"]
        elif element.level == 2:
            font_config = template.fonts["h2"]
        else:  # level 3
            font_config = template.fonts.get("h3", template.fonts["h2"])
        font_key = f"h{element.level}"
    elif element.type == "list_item":
        font_config = template.fonts.get("list", template.fonts["normal"])
        font_key = "list"
    else:
        font_config = template.fonts["normal"]
        font_key = "normal"

    # Get font object
    font = get_font(template, element.type, element.is_bold)

    # Calculate content width (image width minus padding)
    content_width = template.dimensions["width"] - template.padding["left"] - template.padding["right"]

    # For list items, reduce content width for bullet and indentation
    if element.type == "list_item":
        content_width -= 50  # Space for bullet and indent

    # For decorated headings, reduce content width for decoration padding
    if (element.type == "heading" and
        element.level in [1, 2] and
        template.heading_decoration.get("enabled", False)):
        decoration_padding = template.heading_decoration["padding"]
        content_width -= 2 * decoration_padding  # Left and right padding

    # Wrap text
    lines = wrap_text(element.text, font, content_width)

    # Calculate height
    line_height = font_config["size"] * template.spacing["line"]
    total_height = len(lines) * line_height

    # Add paragraph spacing after element
    total_height += font_config["size"] * template.spacing["paragraph"]

    # Add decoration overhead for decorated headings
    if (element.type == "heading" and
        element.level in [1, 2] and
        template.heading_decoration.get("enabled", False)):
        # Add decoration overhead (borders + padding on both sides)
        decoration = template.heading_decoration
        decoration_overhead = 2 * (decoration["border_width"] + decoration["padding"])
        total_height += decoration_overhead

    return total_height
