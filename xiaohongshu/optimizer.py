#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Template Density Optimizer

Automatically adjusts template settings (fonts, padding, spacing) to fit
markdown content within a target image count while maintaining readability.

Optimization Strategy:
- Iteratively reduce font sizes, padding, and spacing
- Enforce minimum constraints for readability
- Re-chunk after each adjustment until target met
- Maximum 10 iterations to prevent infinite loops
"""

import math
import copy
from typing import List
from xiaohongshu.chunker import Element, chunk_elements
from xiaohongshu.templates import Template

# Optimization constants - minimum values for readability
MIN_FONT_SIZE = 28        # Minimum body text size (px)
MIN_H1_SIZE = 36          # Minimum h1 heading size (px)
MIN_H2_SIZE = 32          # Minimum h2 heading size (px)
MIN_H3_SIZE = 30          # Minimum h3 heading size (px)
MIN_PADDING = 40          # Minimum padding per side (px)
MIN_LINE_SPACING = 1.2    # Minimum line height multiplier
MIN_PARA_SPACING = 0.4    # Minimum paragraph spacing multiplier
MAX_ITERATIONS = 10       # Maximum optimization attempts


def reduce_template_density(template: Template, reduction_factor: float) -> Template:
    """
    Create a copy of template with reduced font sizes, padding, and spacing.

    Uses square root scaling to provide gradual reduction and avoid over-optimization.
    Enforces minimum constraints to maintain readability.

    Args:
        template: Original template to reduce
        reduction_factor: Factor by which to reduce density (e.g., 1.5 means make 50% denser)

    Returns:
        New Template object with reduced settings
    """
    # Create deep copy to avoid modifying original
    new_template = Template(template.to_dict())

    # Calculate scale factor using square root for gradual reduction
    # If reduction_factor = 1.5 (need 50% more density), scale = 1/sqrt(1.5) ≈ 0.816
    scale_factor = 1.0 / math.sqrt(reduction_factor)

    # Reduce font sizes with minimum constraints
    for font_key in ['h1', 'h2', 'h3', 'normal', 'list']:
        if font_key in new_template.fonts:
            current_size = new_template.fonts[font_key]['size']
            new_size = current_size * scale_factor

            # Apply minimums based on font type
            if font_key == 'h1':
                new_size = max(new_size, MIN_H1_SIZE)
            elif font_key == 'h2':
                new_size = max(new_size, MIN_H2_SIZE)
            elif font_key == 'h3':
                new_size = max(new_size, MIN_H3_SIZE)
            else:  # normal, list
                new_size = max(new_size, MIN_FONT_SIZE)

            new_template.fonts[font_key]['size'] = int(new_size)

    # Reduce padding with minimum constraints
    for side in ['top', 'right', 'bottom', 'left']:
        current_padding = new_template.padding[side]
        new_padding = max(current_padding * scale_factor, MIN_PADDING)
        new_template.padding[side] = int(new_padding)

    # Reduce spacing with minimum constraints
    new_template.spacing['line'] = max(
        new_template.spacing['line'] * scale_factor,
        MIN_LINE_SPACING
    )
    new_template.spacing['paragraph'] = max(
        new_template.spacing['paragraph'] * scale_factor,
        MIN_PARA_SPACING
    )

    return new_template


def optimize_for_max_images(
    elements: List[Element],
    template: Template,
    max_images: int,
    estimate_height_func
) -> Template:
    """
    Optimize template to fit elements within max_images chunks.

    Iteratively reduces template density until chunk count meets target
    or minimum constraints are reached.

    Args:
        elements: Parsed markdown elements
        template: Base template to optimize
        max_images: Target maximum image count
        estimate_height_func: Function to estimate element heights

    Returns:
        Optimized template (or original if already meets target)

    Raises:
        ValueError: If max_images <= 0
    """
    if max_images <= 0:
        raise ValueError(f"max_images must be positive, got {max_images}")

    # Initial chunking with empty element skipping
    current_template = template
    chunks = chunk_elements(
        elements,
        max_height=current_template.dimensions["height"],
        estimate_height_func=estimate_height_func,
        template=current_template,
        skip_empty_elements=True  # Always skip empty elements when optimizing
    )

    current_count = len(chunks)

    # If already at or below target, no optimization needed
    if current_count <= max_images:
        return current_template

    # Optimization loop
    iteration = 0
    while current_count > max_images and iteration < MAX_ITERATIONS:
        iteration += 1

        # Calculate reduction factor
        reduction_factor = current_count / max_images

        # Create reduced template
        current_template = reduce_template_density(current_template, reduction_factor)

        # Re-chunk with new template
        chunks = chunk_elements(
            elements,
            max_height=current_template.dimensions["height"],
            estimate_height_func=estimate_height_func,
            template=current_template,
            skip_empty_elements=True
        )

        new_count = len(chunks)

        # Check if we made progress
        if new_count >= current_count:
            # No progress (hit minimums), stop iterating
            break

        current_count = new_count

    return current_template
