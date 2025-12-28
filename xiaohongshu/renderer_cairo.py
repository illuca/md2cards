#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cairo + Pango Image Rendering Module

Professional text rendering with proper baseline alignment using Cairo + Pango.
"""

import os
import cairo
import gi
gi.require_version('Pango', '1.0')
gi.require_version('PangoCairo', '1.0')
from gi.repository import Pango, PangoCairo
from typing import List
from xiaohongshu.chunker import Chunk, Element


def hex_to_rgb_cairo(hex_color: str) -> tuple:
    """Convert hex color (#RRGGBB) to Cairo RGB (0.0-1.0)"""
    hex_color = hex_color.lstrip('#')
    r = int(hex_color[0:2], 16) / 255.0
    g = int(hex_color[2:4], 16) / 255.0
    b = int(hex_color[4:6], 16) / 255.0
    return (r, g, b)


def get_font_description(element_type: str, template, is_bold: bool = False) -> Pango.FontDescription:
    """
    Build Pango font description from template configuration.

    Args:
        element_type: Element type ('heading', 'list_item', 'paragraph')
        template: Template object with font definitions
        is_bold: Whether to use bold variant

    Returns:
        Pango.FontDescription object
    """
    if element_type == "heading":
        font_key = "normal"  # Will be overridden by caller with h1/h2/h3
    elif element_type == "list_item":
        font_key = "list"
    else:
        font_key = "normal"

    font_config = template.fonts.get(font_key, template.fonts["normal"])

    family = font_config["family"]
    size = font_config["size"]
    weight = font_config.get("weight", "regular")

    # Build font description string
    if is_bold or weight == "bold":
        font_str = f"{family} Bold {size}"
    elif weight == "semibold":
        font_str = f"{family} Semibold {size}"
    elif weight == "medium":
        font_str = f"{family} Medium {size}"
    else:
        font_str = f"{family} {size}"

    return Pango.FontDescription(font_str)


def render_chunks_cairo(chunks: List[Chunk], template, output_dir: str) -> dict:
    """
    Render all chunks to PNG images using Cairo + Pango.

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
            is_last_chunk = (chunk.number == total_chunks)
            output_path = os.path.join(output_dir, f"split_{chunk.number}.png")
            render_chunk_cairo(chunk, template, is_last_chunk, total_chunks, output_path)
            rendered_count += 1
        except Exception as e:
            print(f"Error rendering chunk {chunk.number}: {e}")
            continue

    return {
        "success": rendered_count > 0,
        "count": rendered_count,
        "message": f"Rendered {rendered_count} images to {output_dir}"
    }


def render_chunk_cairo(chunk: Chunk, template, is_last_chunk: bool, total_chunks: int, output_path: str):
    """
    Render single chunk to image using Cairo + Pango.

    Args:
        chunk: Chunk object with elements to render
        template: Template object with styling
        is_last_chunk: Whether this is the last chunk in the document
        total_chunks: Total number of chunks (for progress indicator)
        output_path: Path to save PNG file
    """
    width = template.dimensions["width"]
    height = template.dimensions["height"]
    bg_color = hex_to_rgb_cairo(template.background)

    # Create Cairo surface
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
    cr = cairo.Context(surface)

    # Fill background
    cr.set_source_rgb(*bg_color)
    cr.paint()

    # Render progress indicator in top right corner
    progress_font_size = int(template.fonts["normal"]["size"] * 0.5)
    progress_font_desc = Pango.FontDescription(f"PingFang SC {progress_font_size}")
    progress_color = hex_to_rgb_cairo("#BBBBBB")
    progress_text = f"{chunk.number}/{total_chunks}"

    layout = PangoCairo.create_layout(cr)
    layout.set_font_description(progress_font_desc)
    layout.set_text(progress_text, -1)

    # Get text width for right alignment
    logical_rect = layout.get_pixel_extents()[1]
    text_width = logical_rect.width

    progress_x = width - template.padding["right"] - text_width
    progress_y = template.padding["top"] // 2

    cr.move_to(progress_x, progress_y)
    cr.set_source_rgb(*progress_color)
    PangoCairo.show_layout(cr, layout)

    # Set up coordinates
    y = template.padding["top"]
    x_left = template.padding["left"]
    content_width = width - template.padding["left"] - template.padding["right"]

    # Render continuation header if needed
    if chunk.is_continuation and chunk.section_heading:
        small_font_size = int(template.fonts["normal"]["size"] * 0.6)
        ref_font_desc = Pango.FontDescription(f"PingFang SC {small_font_size}")
        ref_color = hex_to_rgb_cairo("#999999")
        ref_text = f"← {chunk.section_heading}"

        layout = PangoCairo.create_layout(cr)
        layout.set_font_description(ref_font_desc)
        layout.set_text(ref_text, -1)

        cr.move_to(x_left, y)
        cr.set_source_rgb(*ref_color)
        PangoCairo.show_layout(cr, layout)

        y += 60

    # Render each element
    has_rendered_content = False
    for element in chunk.elements:
        if element.type == "empty":
            if not has_rendered_content:
                continue
            y += template.fonts["normal"]["size"] * template.spacing["paragraph"]
            continue

        has_rendered_content = True
        element_height = render_element_cairo(
            cr, element, template, x_left, y, content_width
        )
        y += element_height

        if y > height - template.padding["bottom"]:
            print(f"Warning: Chunk {chunk.number} content exceeds estimated height")

    # Add footer marker on last chunk
    if is_last_chunk:
        footer_font_size = int(template.fonts["normal"]["size"] * 0.7)
        footer_font_desc = Pango.FontDescription(f"PingFang SC {footer_font_size}")
        footer_color = hex_to_rgb_cairo("#CCCCCC")
        footer_text = "— 完 —"

        layout = PangoCairo.create_layout(cr)
        layout.set_font_description(footer_font_desc)
        layout.set_text(footer_text, -1)

        # Get text width for centering
        logical_rect = layout.get_pixel_extents()[1]
        text_width = logical_rect.width

        footer_x = (width - text_width) // 2
        footer_y = height - template.padding["bottom"] - 40

        cr.move_to(footer_x, footer_y)
        cr.set_source_rgb(*footer_color)
        PangoCairo.show_layout(cr, layout)

    # Save to PNG
    surface.write_to_png(output_path)
    surface.finish()


def draw_heading_decoration_cairo(cr, template, x: int, y: int, text: str,
                                   font_desc, content_width: int) -> float:
    """
    Draw highlight background and borders for heading using Cairo.

    Args:
        cr: Cairo context
        template: Template with decoration config
        x: Left x coordinate
        y: Top y coordinate
        text: Heading text
        font_desc: Pango font description
        content_width: Available width

    Returns:
        Height of decorated heading
    """
    decoration = template.heading_decoration
    padding = decoration["padding"]

    # Create layout to measure text
    layout = PangoCairo.create_layout(cr)
    layout.set_font_description(font_desc)
    layout.set_text(text, -1)
    layout.set_width((content_width - 2 * padding) * Pango.SCALE)

    # Get text height
    logical_rect = layout.get_pixel_extents()[1]
    text_height = logical_rect.height

    # Calculate decoration box
    border_width = decoration["border_width"]
    box_width = content_width
    box_height = text_height + 2 * padding

    # Draw background rectangle
    bg_color = hex_to_rgb_cairo(decoration["background"])
    cr.set_source_rgb(*bg_color)
    cr.rectangle(x, y, box_width, box_height)
    cr.fill()

    # Draw top border
    border_color = hex_to_rgb_cairo(decoration["border_color"])
    cr.set_source_rgb(*border_color)
    cr.rectangle(x, y, box_width, border_width)
    cr.fill()

    # Draw bottom border
    cr.rectangle(x, y + box_height - border_width, box_width, border_width)
    cr.fill()

    # Draw text
    text_color = hex_to_rgb_cairo(
        template.fonts.get("h1", template.fonts["normal"])["color"]
    )
    cr.move_to(x + padding, y + padding)
    cr.set_source_rgb(*text_color)
    PangoCairo.show_layout(cr, layout)

    return box_height


def render_element_cairo(cr, element: Element, template,
                         x: int, y: int, content_width: int) -> float:
    """
    Render single element using Cairo + Pango with proper baseline alignment.

    Args:
        cr: Cairo context
        element: Element to render
        template: Template object
        x: Left x coordinate
        y: Top y coordinate
        content_width: Available width for content

    Returns:
        Height of rendered element
    """
    # Check for decorated heading
    is_decorated_heading = (
        element.type == "heading" and
        element.level in [1, 2] and
        template.heading_decoration.get("enabled", False)
    )

    if is_decorated_heading:
        # Get heading font config
        if element.level == 1:
            font_config = template.fonts["h1"]
        else:
            font_config = template.fonts["h2"]

        font_desc = Pango.FontDescription(f"{font_config['family']} Bold {font_config['size']}")

        heading_height = draw_heading_decoration_cairo(
            cr, template, x, y, element.text, font_desc, content_width
        )

        # Add paragraph spacing
        return heading_height + font_config["size"] * template.spacing["paragraph"]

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

    # Build font description
    is_bold = element.is_bold or element.type == "heading"
    if is_bold:
        font_desc = Pango.FontDescription(f"{font_config['family']} Bold {font_config['size']}")
    else:
        font_desc = Pango.FontDescription(f"{font_config['family']} {font_config['size']}")

    text_color = hex_to_rgb_cairo(font_config["color"])

    # Handle list items
    if element.type == "list_item":
        # Render bullet/number marker
        if element.list_number is not None:
            marker = f"{element.list_number}."
        else:
            marker = '•'

        marker_layout = PangoCairo.create_layout(cr)
        marker_layout.set_font_description(font_desc)
        marker_layout.set_text(marker, -1)

        cr.move_to(x, y)
        cr.set_source_rgb(*text_color)
        PangoCairo.show_layout(cr, marker_layout)

        # Adjust x for text after marker
        x_text = x + 50
        text_content_width = content_width - 50
    else:
        x_text = x
        text_content_width = content_width

    # Create layout for text
    layout = PangoCairo.create_layout(cr)
    layout.set_font_description(font_desc)
    layout.set_text(element.text, -1)
    layout.set_width(text_content_width * Pango.SCALE)

    # Render text
    cr.move_to(x_text, y)
    cr.set_source_rgb(*text_color)
    PangoCairo.show_layout(cr, layout)

    # Get height
    logical_rect = layout.get_pixel_extents()[1]
    text_height = logical_rect.height

    # Add paragraph spacing
    total_height = text_height + font_config["size"] * template.spacing["paragraph"]

    return total_height
