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
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i : i + 2], 16) for i in (0, 2, 4))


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
    os.makedirs(output_dir, exist_ok=True)

    rendered_count = 0
    total_chunks = len(chunks)

    for chunk in chunks:
        try:
            is_last_chunk = chunk.number == total_chunks
            image = render_chunk(chunk, template, is_last_chunk)
            output_path = os.path.join(output_dir, f"split_{chunk.number}.png")
            image.save(output_path, "PNG", quality=95)
            rendered_count += 1
            del image
        except Exception as e:
            print(f"Error rendering chunk {chunk.number}: {e}")
            continue

    return {
        "success": rendered_count > 0,
        "count": rendered_count,
        "message": f"Rendered {rendered_count} images to {output_dir}",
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
    width = template.dimensions["width"]
    height = template.dimensions["height"]
    bg_color = hex_to_rgb(template.background)

    image = Image.new("RGB", (width, height), bg_color)
    draw = ImageDraw.Draw(image)

    y = template.padding["top"]
    x_left = template.padding["left"]
    content_width = width - template.padding["left"] - template.padding["right"]

    if chunk.is_continuation and chunk.section_heading:
        small_font_size = int(template.fonts["normal"]["size"] * 0.6)
        from xiaohongshu.estimator import _load_system_font

        ref_font = _load_system_font("PingFang SC", small_font_size, False)
        ref_color = hex_to_rgb("#999999")
        ref_text = f"← {chunk.section_heading}"

        bbox = draw.textbbox((0, 0), "测试Ay", font=ref_font)
        offset_y = -bbox[1]
        draw.text((x_left, y + offset_y), ref_text, fill=ref_color, font=ref_font)
        y += 60

    has_rendered_content = False
    for element in chunk.elements:
        if element.type == "empty":
            if not has_rendered_content:
                continue
            y += template.fonts["normal"]["size"] * template.spacing["paragraph"]
            continue

        has_rendered_content = True
        element_height = render_element(
            draw, element, template, x_left, y, content_width
        )
        y += element_height

        if y > height - template.padding["bottom"]:
            print(f"Warning: Chunk {chunk.number} content exceeds estimated height")

    if is_last_chunk:
        footer_font_size = int(template.fonts["normal"]["size"] * 0.7)
        from xiaohongshu.estimator import _load_system_font

        footer_font = _load_system_font("PingFang SC", footer_font_size, False)
        footer_color = hex_to_rgb("#CCCCCC")
        footer_text = "— 完 —"

        # Calculate offset using reference
        ref_bbox = draw.textbbox((0, 0), "测试Ay", font=footer_font)
        offset_y = -ref_bbox[1]

        # Calculate width using actual text
        bbox = draw.textbbox((0, 0), footer_text, font=footer_font)
        text_width = bbox[2] - bbox[0]

        footer_x = (width - text_width) // 2
        footer_y = height - template.padding["bottom"] - 40

        draw.text(
            (footer_x, footer_y + offset_y),
            footer_text,
            fill=footer_color,
            font=footer_font,
        )

    return image


def draw_heading_decoration(
    draw: ImageDraw.Draw, template, x: int, y: int, text: str, font, content_width: int
) -> float:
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
        Height of decorated heading
    """
    decoration = template.heading_decoration
    padding = decoration["padding"]
    lines = wrap_text(text, font, content_width - 2 * padding)

    bbox = draw.textbbox((0, 0), "测试Ay", font=font)
    reference_height = bbox[3] - bbox[1]
    offset_y = -bbox[1]  # Consistent offset
    line_height = reference_height * template.spacing["line"]
    text_height = len(lines) * line_height

    border_width = decoration["border_width"]
    box_width = content_width
    box_height = text_height + 2 * padding

    bg_color = hex_to_rgb(decoration["background"])
    draw.rectangle([(x, y), (x + box_width, y + box_height)], fill=bg_color)

    border_color = hex_to_rgb(decoration["border_color"])
    draw.rectangle([(x, y), (x + box_width, y + border_width)], fill=border_color)
    draw.rectangle(
        [(x, y + box_height - border_width), (x + box_width, y + box_height)],
        fill=border_color,
    )

    text_y = y + border_width + padding
    text_x = x + padding
    text_color = hex_to_rgb(template.fonts.get("h1", template.fonts["normal"])["color"])

    for line in lines:
        draw.text((text_x, text_y + offset_y), line, fill=text_color, font=font)
        text_y += line_height

    return box_height


def render_element(
    draw: ImageDraw.Draw, element: Element, template, x: int, y: int, content_width: int
) -> float:
    """
    Render single element to image using bbox-based positioning.

    This method calculates the actual bounding box for each line of text
    and adjusts positioning to ensure consistent vertical alignment across
    different character types (Chinese, punctuation, numbers, etc.)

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
    is_decorated_heading = (
        element.type == "heading"
        and element.level in [1, 2]
        and template.heading_decoration.get("enabled", False)
    )

    if is_decorated_heading:
        font = get_font(template, element.type, is_bold=True)
        heading_height = draw_heading_decoration(
            draw, template, x, y, element.text, font, content_width
        )
        if element.level == 1:
            font_config = template.fonts["h1"]
        else:
            font_config = template.fonts["h2"]
        return heading_height + font_config["size"] * template.spacing["paragraph"]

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

    is_bold = element.is_bold or element.type == "heading"
    font = get_font(template, element.type, is_bold)
    text_color = hex_to_rgb(font_config["color"])

    if element.type == "list_item":
        bullet_font = get_font(template, element.type, False)
        if element.list_number is not None:
            marker = f"{element.list_number}."
        else:
            marker = "•"

        # Use reference for bullet vertical alignment too
        ref_bbox = draw.textbbox((0, 0), "测试Ay", font=bullet_font)
        offset_y = -ref_bbox[1]

        draw.text((x, y + offset_y), marker, fill=text_color, font=bullet_font)

        x_text = x + 50
        text_content_width = content_width - 50
    else:
        x_text = x
        text_content_width = content_width

    lines = wrap_text(element.text, font, text_content_width)

    bbox = draw.textbbox((0, 0), "测试Ay", font=font)
    reference_height = bbox[3] - bbox[1]
    offset_y = -bbox[1]  # Use consistent offset from reference
    line_height = reference_height * template.spacing["line"]

    current_y = y

    for line in lines:
        draw.text((x_text, current_y + offset_y), line, fill=text_color, font=font)
        current_y += line_height

    total_height = (
        len(lines) * line_height + font_config["size"] * template.spacing["paragraph"]
    )

    return total_height
