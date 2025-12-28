#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Cairo + Pango Height Estimation Module

Estimates rendered height using Pango layout metrics for accuracy.
"""

import cairo
import gi
gi.require_version('Pango', '1.0')
gi.require_version('PangoCairo', '1.0')
from gi.repository import Pango, PangoCairo


def estimate_element_height_cairo(element, template) -> float:
    """
    Estimate rendered height using Cairo + Pango layout metrics.

    This matches the Cairo renderer exactly by using actual Pango layouts
    to measure text height.

    Args:
        element: Element object from chunker
        template: Template object with dimensions and spacing

    Returns:
        Estimated height in pixels
    """
    if element.type == "empty":
        return template.fonts["normal"]["size"] * template.spacing["paragraph"]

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

    # Calculate content width
    content_width = (
        template.dimensions["width"] -
        template.padding["left"] -
        template.padding["right"]
    )

    if element.type == "list_item":
        content_width -= 50  # Space for bullet/number

    # For decorated headings, account for bar width and padding
    if (element.type == "heading" and
        element.level in [1, 2] and
        template.heading_decoration.get("enabled", False)):
        decoration = template.heading_decoration
        bar_width = decoration.get("bar_width", decoration.get("border_width", 4))
        decoration_padding = decoration["padding"]
        content_width -= bar_width + 2 * decoration_padding

    # Create temporary Cairo surface for measurement
    temp_surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1, 1)
    temp_cr = cairo.Context(temp_surface)

    # Create Pango layout
    layout = PangoCairo.create_layout(temp_cr)
    layout.set_font_description(font_desc)
    layout.set_text(element.text, -1)
    layout.set_width(content_width * Pango.SCALE)

    # Get accurate height from Pango
    logical_rect = layout.get_pixel_extents()[1]
    text_height = logical_rect.height

    # Clean up
    temp_surface.finish()

    # Add spacing - use list spacing for list items, paragraph spacing otherwise
    if element.type == "list_item":
        spacing_multiplier = template.spacing.get("list", template.spacing["paragraph"] * 0.4)
    else:
        spacing_multiplier = template.spacing["paragraph"]

    total_height = text_height + font_config["size"] * spacing_multiplier

    # Add decoration overhead for decorated headings
    if (element.type == "heading" and
        element.level in [1, 2] and
        template.heading_decoration.get("enabled", False)):
        decoration = template.heading_decoration
        decoration_overhead = 2 * decoration["padding"]
        total_height += decoration_overhead

    return total_height
