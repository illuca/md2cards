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

    # Render progress indicator (page number) if enabled
    # On last page, show "— 完 —" instead of page number
    progress_config = getattr(template, "progress_indicator", {"enabled": True})

    if progress_config.get("enabled", True):
        size_multiplier = progress_config.get("size_multiplier", 0.5)
        progress_color_hex = progress_config.get("color", "#BBBBBB")

        progress_font_size = int(template.fonts["normal"]["size"] * size_multiplier)
        progress_font_desc = Pango.FontDescription(f"PingFang SC {progress_font_size}")
        progress_color = hex_to_rgb_cairo(progress_color_hex)

        # Show "— 完 —" on last page, page number on other pages
        if is_last_chunk:
            progress_text = "— 完 —"
        else:
            progress_text = f"{chunk.number}/{total_chunks}"

        layout = PangoCairo.create_layout(cr)
        layout.set_font_description(progress_font_desc)
        layout.set_text(progress_text, -1)

        # Get text dimensions for positioning
        logical_rect = layout.get_pixel_extents()[1]
        text_width = logical_rect.width
        text_height = logical_rect.height

        # Position: support left/right/top/bottom distances from edges
        # Horizontal position
        if "left" in progress_config and progress_config["left"] is not None:
            progress_x = progress_config["left"]
        elif "right" in progress_config and progress_config["right"] is not None:
            progress_x = width - progress_config["right"] - text_width
        else:
            # Default: center aligned
            progress_x = (width - text_width) // 2

        # Vertical position
        if "top" in progress_config and progress_config["top"] is not None:
            progress_y = progress_config["top"]
        elif "bottom" in progress_config and progress_config["bottom"] is not None:
            progress_y = height - progress_config["bottom"] - text_height
        else:
            # Default: bottom, above the bottom padding
            progress_y = height - template.padding["bottom"] - text_height - 20

        cr.move_to(progress_x, progress_y)
        cr.set_source_rgb(*progress_color)
        PangoCairo.show_layout(cr, layout)

    # Set up coordinates
    y = template.padding["top"]
    x_left = template.padding["left"]
    content_width = width - template.padding["left"] - template.padding["right"]

    # Render continuation header if needed
    if chunk.is_continuation and chunk.section_heading:
        cont_header = getattr(template, "continuation_header", {})
        size_multiplier = cont_header.get("size_multiplier", 0.6)
        header_color = cont_header.get("color", "#999999")
        spacing_after = cont_header.get("spacing_after", 60)

        # Measure text first to calculate position
        small_font_size = int(template.fonts["normal"]["size"] * size_multiplier)
        ref_font_desc = Pango.FontDescription(f"PingFang SC {small_font_size}")
        ref_color = hex_to_rgb_cairo(header_color)
        ref_text = f"← {chunk.section_heading}"

        temp_layout = PangoCairo.create_layout(cr)
        temp_layout.set_font_description(ref_font_desc)
        temp_layout.set_text(ref_text, -1)
        temp_rect = temp_layout.get_pixel_extents()[1]
        header_text_width = temp_rect.width
        header_text_height = temp_rect.height

        # Configurable position (use left/right/top/bottom distances from edges)
        # Horizontal position
        if "left" in cont_header and cont_header["left"] is not None:
            header_x = cont_header["left"]
        elif "right" in cont_header and cont_header["right"] is not None:
            header_x = width - cont_header["right"] - header_text_width
        else:
            # Default: align with content left
            header_x = x_left

        # Vertical position
        if "top" in cont_header and cont_header["top"] is not None:
            header_y = cont_header["top"]
        elif "bottom" in cont_header and cont_header["bottom"] is not None:
            header_y = height - cont_header["bottom"] - header_text_height
        else:
            # Default: align with top padding
            header_y = template.padding["top"]

        # Render the text (already created layout above)
        cr.move_to(header_x, header_y)
        cr.set_source_rgb(*ref_color)
        PangoCairo.show_layout(cr, temp_layout)

        y += spacing_after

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

    # Save to PNG
    surface.write_to_png(output_path)
    surface.finish()


def draw_heading_decoration_cairo(cr, template, x: int, y: int, text: str,
                                   font_desc, content_width: int) -> float:
    """
    Draw left vertical bar decoration for heading using Cairo.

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
    bar_width = decoration.get("bar_width", decoration.get("border_width", 4))
    padding = decoration["padding"]

    # Create layout to measure text
    layout = PangoCairo.create_layout(cr)
    layout.set_font_description(font_desc)
    layout.set_text(text, -1)
    # Reserve space for bar and padding
    text_width = content_width - bar_width - padding * 2
    layout.set_width(text_width * Pango.SCALE)

    # Get text height
    logical_rect = layout.get_pixel_extents()[1]
    text_height = logical_rect.height

    # Calculate decoration dimensions
    box_width = content_width
    box_height = text_height + 2 * padding

    # Draw background rectangle (if enabled)
    if decoration.get("background"):
        bg_color = hex_to_rgb_cairo(decoration["background"])
        cr.set_source_rgb(*bg_color)
        cr.rectangle(x, y, box_width, box_height)
        cr.fill()

    # Calculate bar height (configurable)
    # Support both absolute height (bar_height) and ratio (bar_height_ratio)
    if "bar_height" in decoration:
        # Use absolute pixel height
        actual_bar_height = decoration["bar_height"]
    else:
        # Use ratio-based height
        bar_height_ratio = decoration.get("bar_height_ratio", 1.0)
        actual_bar_height = box_height * bar_height_ratio

    bar_y_offset = decoration.get("bar_y_offset", 0)
    actual_bar_y = y + bar_y_offset

    # Draw left vertical bar
    bar_color = hex_to_rgb_cairo(decoration.get("bar_color", decoration.get("border_color", "#000000")))
    cr.set_source_rgb(*bar_color)
    cr.rectangle(x, actual_bar_y, bar_width, actual_bar_height)
    cr.fill()

    # Draw text
    text_color = hex_to_rgb_cairo(
        template.fonts.get("h1", template.fonts["normal"])["color"]
    )
    text_x = x + bar_width + padding
    text_y = y + padding
    cr.move_to(text_x, text_y)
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

        # Build font description with proper weight
        weight = font_config.get("weight", "bold")
        if weight == "bold":
            font_desc = Pango.FontDescription(f"{font_config['family']} Bold {font_config['size']}")
        elif weight == "semibold":
            font_desc = Pango.FontDescription(f"{font_config['family']} Semibold {font_config['size']}")
        elif weight == "medium":
            font_desc = Pango.FontDescription(f"{font_config['family']} Medium {font_config['size']}")
        else:
            font_desc = Pango.FontDescription(f"{font_config['family']} {font_config['size']}")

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
    weight = font_config.get("weight", "regular")
    is_bold = element.is_bold

    if is_bold or weight == "bold":
        font_desc = Pango.FontDescription(f"{font_config['family']} Bold {font_config['size']}")
    elif weight == "semibold":
        font_desc = Pango.FontDescription(f"{font_config['family']} Semibold {font_config['size']}")
    elif weight == "medium":
        font_desc = Pango.FontDescription(f"{font_config['family']} Medium {font_config['size']}")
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

    # Add spacing - use list spacing for list items, paragraph spacing otherwise
    if element.type == "list_item":
        spacing_multiplier = template.spacing.get("list", template.spacing["paragraph"] * 0.4)
    else:
        spacing_multiplier = template.spacing["paragraph"]

    total_height = text_height + font_config["size"] * spacing_multiplier

    return total_height
