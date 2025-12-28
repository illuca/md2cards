#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Image Rendering Module

Renders markdown chunks to images using template styling.
"""

import os
from PIL import Image, ImageDraw
from typing import List
from xiaohongshu.chunker import Chunk, Element
from xiaohongshu.estimator import get_font, wrap_text


def hex_to_rgb(hex_color: str) -> tuple:
    """Convert hex color (#RRGGBB) to RGB tuple"""
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


def render_chunks(chunks: List[Chunk], template, output_dir: str) -> dict:
    """
    Render all chunks to PNG images.

    Args:
        chunks: List of Chunk objects to render
        template: Template object with styling
        output_dir: Directory to save images

    Returns:
        Dictionary with success status and count
    """
    # Ensure output directory exists
    os.makedirs(output_dir, exist_ok=True)

    rendered_count = 0
    total_chunks = len(chunks)

    for chunk in chunks:
        try:
            # Determine if this is the last chunk
            is_last_chunk = (chunk.number == total_chunks)

            # Render chunk to image
            image = render_chunk(chunk, template, is_last_chunk)

            # Save image
            output_path = os.path.join(output_dir, f"split_{chunk.number}.png")
            image.save(output_path, 'PNG', quality=95)

            rendered_count += 1

            # Release image resources
            del image

        except Exception as e:
            print(f"Error rendering chunk {chunk.number}: {e}")
            continue

    return {
        "success": rendered_count > 0,
        "count": rendered_count,
        "message": f"Rendered {rendered_count} images to {output_dir}"
    }


def render_chunk(chunk: Chunk, template, is_last_chunk: bool = False) -> Image.Image:
    """
    Render single chunk to image.

    Args:
        chunk: Chunk object with elements to render
        template: Template object with styling
        is_last_chunk: Whether this is the last chunk in the document

    Returns:
        PIL Image object
    """
    # Create image
    width = template.dimensions["width"]
    height = template.dimensions["height"]
    bg_color = hex_to_rgb(template.background)

    image = Image.new('RGB', (width, height), bg_color)
    draw = ImageDraw.Draw(image)

    # Start position (after top padding)
    y = template.padding["top"]
    x_left = template.padding["left"]
    content_width = width - template.padding["left"] - template.padding["right"]

    # If continuation page, render section heading at top
    if chunk.is_continuation and chunk.section_heading:
        # Use smaller font for section reference (60% of normal size)
        small_font_size = int(template.fonts["normal"]["size"] * 0.6)

        # Load a smaller font manually for the header
        from xiaohongshu.estimator import _load_system_font
        ref_font = _load_system_font("PingFang SC", small_font_size, False)
        ref_color = hex_to_rgb("#999999")  # Light gray
        ref_text = f"← {chunk.section_heading}"

        # Draw section reference at top left
        draw.text((x_left, y), ref_text, fill=ref_color, font=ref_font)
        y += 60  # Move down after section header (reduced from 80)

    # Render each element (skip leading empty elements to avoid excessive whitespace)
    has_rendered_content = False
    for element in chunk.elements:
        if element.type == "empty":
            # Skip empty elements at the start of chunk
            if not has_rendered_content:
                continue
            # Add spacing for empty line (only after we've rendered content)
            y += template.fonts["normal"]["size"] * template.spacing["paragraph"]
            continue

        # Mark that we've started rendering content
        has_rendered_content = True

        # Render element
        element_height = render_element(draw, element, template, x_left, y, content_width)
        y += element_height

        # Check for overflow (log warning but continue)
        if y > height - template.padding["bottom"]:
            print(f"Warning: Chunk {chunk.number} content exceeds estimated height")

    # Add "完" (end) marker only to last chunk
    if is_last_chunk:
        # Last chunk - add "完" (end) marker
        footer_font_size = int(template.fonts["normal"]["size"] * 0.7)
        from xiaohongshu.estimator import _load_system_font
        footer_font = _load_system_font("PingFang SC", footer_font_size, False)
        footer_color = hex_to_rgb("#CCCCCC")  # Very light gray

        footer_text = "— 完 —"

        # Get text size to center it
        bbox = draw.textbbox((0, 0), footer_text, font=footer_font)
        text_width = bbox[2] - bbox[0]

        # Position at bottom center
        footer_x = (width - text_width) // 2
        footer_y = height - template.padding["bottom"] - 40

        draw.text((footer_x, footer_y), footer_text, fill=footer_color, font=footer_font)

    return image


def draw_heading_decoration(draw: ImageDraw.Draw, template, x: int, y: int,
                            text: str, font, content_width: int) -> float:
    """
    Draw highlight background and borders for heading.

    Args:
        draw: PIL ImageDraw object
        template: Template with decoration config
        x: Left x coordinate
        y: Top y coordinate
        text: Heading text
        font: Font to use
        content_width: Available width

    Returns:
        Height of decorated heading (including decoration overhead)
    """
    decoration = template.heading_decoration

    # Calculate text dimensions
    padding = decoration["padding"]
    lines = wrap_text(text, font, content_width - 2 * padding)
    line_height = font.size * template.spacing["line"]
    text_height = len(lines) * line_height

    # Calculate decoration box dimensions
    border_width = decoration["border_width"]
    box_width = content_width
    box_height = text_height + 2 * padding

    # Draw background rectangle
    bg_color = hex_to_rgb(decoration["background"])
    draw.rectangle(
        [(x, y), (x + box_width, y + box_height)],
        fill=bg_color
    )

    # Draw top border
    border_color = hex_to_rgb(decoration["border_color"])
    draw.rectangle(
        [(x, y), (x + box_width, y + border_width)],
        fill=border_color
    )

    # Draw bottom border
    draw.rectangle(
        [(x, y + box_height - border_width), (x + box_width, y + box_height)],
        fill=border_color
    )

    # Draw text (positioned with padding from borders)
    text_y = y + border_width + padding
    text_x = x + padding
    text_color = hex_to_rgb(template.fonts.get("h1", template.fonts["normal"])["color"])

    for line in lines:
        draw.text((text_x, text_y), line, fill=text_color, font=font)
        text_y += line_height

    # Return total height of decorated heading
    return box_height


def render_element(draw: ImageDraw.Draw, element: Element, template,
                   x: int, y: int, content_width: int) -> float:
    """
    Render single element to image.

    Args:
        draw: PIL ImageDraw object
        element: Element to render
        template: Template object
        x: Left x coordinate
        y: Top y coordinate
        content_width: Available width for content

    Returns:
        Height of rendered element
    """
    # Check if this is a decorated heading (h1 or h2 with decoration enabled)
    is_decorated_heading = (
        element.type == "heading" and
        element.level in [1, 2] and
        template.heading_decoration.get("enabled", False)
    )

    if is_decorated_heading:
        # Use decorated rendering
        font = get_font(template, element.type, is_bold=True)
        heading_height = draw_heading_decoration(
            draw, template, x, y, element.text, font, content_width
        )
        # Add paragraph spacing after decorated heading
        if element.level == 1:
            font_config = template.fonts["h1"]
        else:
            font_config = template.fonts["h2"]
        return heading_height + font_config["size"] * template.spacing["paragraph"]

    # Standard rendering for non-decorated elements
    # Get font configuration
    if element.type == "heading":
        if element.level == 1:
            font_config = template.fonts["h1"]
        elif element.level == 2:
            font_config = template.fonts["h2"]
        else:
            font_config = template.fonts.get("h3", template.fonts["h2"])
    elif element.type == "list_item":
        font_config = template.fonts.get("list", template.fonts["normal"])
    else:
        font_config = template.fonts["normal"]

    # Get font - headings should always be bold
    is_bold = element.is_bold or element.type == "heading"
    font = get_font(template, element.type, is_bold)

    # Get color
    text_color = hex_to_rgb(font_config["color"])

    # Handle list items specially
    if element.type == "list_item":
        # Draw bullet or number
        bullet_font = get_font(template, element.type, False)
        if element.list_number is not None:
            # Numbered list
            marker = f"{element.list_number}."
        else:
            # Bullet list
            marker = '•'
        draw.text((x, y), marker, fill=text_color, font=bullet_font)

        # Adjust x for text after marker
        x_text = x + 50
        text_content_width = content_width - 50
    else:
        x_text = x
        text_content_width = content_width

    # Wrap text
    lines = wrap_text(element.text, font, text_content_width)

    # Render each line
    line_height = font_config["size"] * template.spacing["line"]
    current_y = y

    for line in lines:
        draw.text((x_text, current_y), line, fill=text_color, font=font)
        current_y += line_height

    # Add paragraph spacing
    total_height = len(lines) * line_height + font_config["size"] * template.spacing["paragraph"]

    return total_height
