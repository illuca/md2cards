#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Preview Mode Module

Displays text-based preview of chunks before rendering.
"""

import sys
from typing import List
from xiaohongshu.chunker import Chunk


def show_preview(chunks: List[Chunk], template, auto_confirm: bool = False) -> bool:
    """
    Display preview of chunks and get user confirmation.

    Args:
        chunks: List of chunks to preview
        template: Template object (for max height reference)
        auto_confirm: If True, skip confirmation prompt

    Returns:
        True if user confirms (or auto_confirm), False otherwise
    """
    max_height = template.dimensions["height"]

    print("\n" + "=" * 60)
    print(f"Preview: {len(chunks)} chunk(s) will be created")
    print("=" * 60 + "\n")

    for chunk in chunks:
        _display_chunk_preview(chunk, max_height)
        print()  # Blank line between chunks

    print("=" * 60)
    print(f"Total: {len(chunks)} images will be generated")
    print(f"Dimensions: {template.dimensions['width']}×{template.dimensions['height']}px")
    print("=" * 60)

    if auto_confirm:
        print("\nAuto-confirming (--yes flag set)")
        return True

    # Prompt user
    print()
    response = input("Continue with rendering? [y/n]: ").strip().lower()

    return response in ['y', 'yes']


def _display_chunk_preview(chunk: Chunk, max_height: float):
    """
    Display preview of single chunk.

    Shows bordered box with chunk info and content summary.
    """
    # Calculate utilization percentage
    utilization = (chunk.estimated_height / max_height) * 100

    # Header
    header = f" Chunk {chunk.number} (Est. {int(chunk.estimated_height)}px / {int(max_height)}px = {utilization:.1f}%) "
    border_width = 60
    padding = (border_width - len(header)) // 2
    print("┌" + "─" * padding + header + "─" * (border_width - padding - len(header)) + "┐")

    # Content summary
    counts = chunk.get_element_counts()
    count_str = f"  {counts['headings']} headings, {counts['paragraphs']} paragraphs, {counts['lists']} list items"
    print(f"│ {count_str:<{border_width - 2}} │")

    # Show first few elements
    print("│" + " " * (border_width) + "│")

    elements_to_show = min(5, len(chunk.elements))
    for i in range(elements_to_show):
        elem = chunk.elements[i]
        if elem.type == "empty":
            continue

        # Format element preview
        if elem.type == "heading":
            prefix = "#" * elem.level + " "
            text_preview = prefix + elem.text
        elif elem.type == "list_item":
            text_preview = "• " + elem.text
        else:
            text_preview = elem.text

        # Truncate if too long
        max_preview_len = border_width - 6
        if len(text_preview) > max_preview_len:
            text_preview = text_preview[:max_preview_len - 3] + "..."

        print(f"│  {text_preview:<{border_width - 4}} │")

    # Show ellipsis if more elements
    if len(chunk.elements) > elements_to_show:
        remaining = len(chunk.elements) - elements_to_show
        print(f"│  ... and {remaining} more element(s)  {' ' * (border_width - 32)} │")

    # Footer
    print("└" + "─" * border_width + "┘")
