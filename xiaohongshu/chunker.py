#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Text Chunking Module

Parses markdown text into structured elements and groups them into chunks
that fit within target image height.
"""

import re
from dataclasses import dataclass, field
from typing import List, Literal, Optional


@dataclass
class Element:
    """Base class for markdown elements"""
    type: Literal["heading", "paragraph", "list", "list_item", "empty"]
    text: str
    level: Optional[int] = None  # For headings (1, 2, 3)
    is_bold: bool = False
    list_number: Optional[int] = None  # For numbered lists (1, 2, 3, ...)

    def __str__(self):
        if self.type == "heading":
            return f"{'#' * self.level} {self.text}"
        elif self.type == "list_item":
            return f"- {self.text}"
        else:
            return self.text


@dataclass
class Chunk:
    """Container for a group of elements that fit in one image"""
    elements: List[Element] = field(default_factory=list)
    estimated_height: float = 0.0
    number: int = 0
    section_heading: Optional[str] = None  # Track which section this chunk belongs to
    is_continuation: bool = False  # True if this continues a previous chunk

    def add_element(self, element: Element, height: float):
        """Add an element and update estimated height"""
        self.elements.append(element)
        self.estimated_height += height

    def get_element_counts(self):
        """Return counts of each element type"""
        counts = {"headings": 0, "paragraphs": 0, "lists": 0}
        for elem in self.elements:
            if elem.type == "heading":
                counts["headings"] += 1
            elif elem.type == "paragraph":
                counts["paragraphs"] += 1
            elif elem.type == "list_item":
                counts["lists"] += 1
        return counts


def parse_markdown(markdown_text: str) -> List[Element]:
    """
    Parse markdown text into structured elements.

    Supports:
    - Headings (# ## ###)
    - Paragraphs (text blocks separated by blank lines)
    - Lists (- and * prefixes)
    - Bold text (**text** and __text__)

    Args:
        markdown_text: Raw markdown string

    Returns:
        List of Element objects
    """
    lines = markdown_text.split('\n')
    elements = []
    current_paragraph_lines = []

    i = 0
    while i < len(lines):
        line = lines[i].rstrip()

        # Empty line - end current paragraph if any
        if not line:
            if current_paragraph_lines:
                # Join and create paragraph
                para_text = ' '.join(current_paragraph_lines)
                elements.append(Element(type="paragraph", text=para_text))
                current_paragraph_lines = []
            # Add empty element for spacing
            elements.append(Element(type="empty", text=""))
            i += 1
            continue

        # Heading detection
        heading_match = re.match(r'^(#{1,3})\s+(.+)$', line)
        if heading_match:
            # Finish any current paragraph first
            if current_paragraph_lines:
                para_text = ' '.join(current_paragraph_lines)
                elements.append(Element(type="paragraph", text=para_text))
                current_paragraph_lines = []

            level = len(heading_match.group(1))
            text = heading_match.group(2).strip()
            elements.append(Element(type="heading", text=text, level=level))
            i += 1
            continue

        # List item detection (bullet points and numbered lists)
        list_match = re.match(r'^(?:[-*]|\d+\.)\s+(.+)$', line)
        if list_match:
            # Finish any current paragraph first
            if current_paragraph_lines:
                para_text = ' '.join(current_paragraph_lines)
                elements.append(Element(type="paragraph", text=para_text))
                current_paragraph_lines = []

            # Extract list number if it's a numbered list
            number_match = re.match(r'^(\d+)\.\s+', line)
            list_number = int(number_match.group(1)) if number_match else None

            text = list_match.group(1).strip()
            elements.append(Element(type="list_item", text=text, list_number=list_number))
            i += 1
            continue

        # Regular text - accumulate for paragraph
        current_paragraph_lines.append(line)
        i += 1

    # Handle any remaining paragraph
    if current_paragraph_lines:
        para_text = ' '.join(current_paragraph_lines)
        elements.append(Element(type="paragraph", text=para_text))

    # Process bold formatting in text
    _process_bold_formatting(elements)

    return elements


def _process_bold_formatting(elements: List[Element]):
    """
    Process bold formatting (**text** or __text__) in elements.
    Note: For simplicity, we mark the whole element as bold if it contains bold markers.
    A more sophisticated implementation would split into bold/normal segments.
    """
    for elem in elements:
        if elem.text:
            # Check if text has bold markers
            if re.search(r'\*\*(.+?)\*\*|__(.+?)__', elem.text):
                # Remove bold markers and mark element as bold
                elem.text = re.sub(r'\*\*(.+?)\*\*', r'\1', elem.text)
                elem.text = re.sub(r'__(.+?)__', r'\1', elem.text)
                elem.is_bold = True


def chunk_elements(elements: List[Element], max_height: float,
                   estimate_height_func, template, safety_margin: float = 0.05,
                   skip_empty_elements: bool = False) -> List[Chunk]:
    """
    Group elements into chunks that fit within max_height.

    Chunking strategy:
    1. Start new chunks at h1/h2 headings (major sections)
    2. Track section heading for continuation pages
    3. Avoid chunks with only headings (merge with content)
    4. Force-split long paragraphs if necessary
    5. Apply safety margin to prevent overflow

    Args:
        elements: List of parsed markdown elements
        max_height: Maximum height for each chunk (in pixels)
        estimate_height_func: Function to estimate element height
        template: Template object with padding and spacing info
        safety_margin: Safety factor (0.05 = 5% margin)
        skip_empty_elements: If True, skip empty elements entirely (for density optimization)

    Returns:
        List of Chunk objects
    """
    chunks = []
    current_chunk = Chunk(number=1)
    current_section_heading = None  # Track current section
    current_height = template.padding["top"]
    effective_max_height = max_height * (1 - safety_margin)

    # Reserve space for section header on continuation pages (if needed)
    continuation_header_height = 60  # Space for small section heading at top

    i = 0
    while i < len(elements):
        elem = elements[i]

        # Handle empty elements based on skip_empty_elements flag
        if elem.type == "empty":
            if skip_empty_elements:
                # Skip entirely when optimizing for density
                i += 1
                continue
            else:
                # Normal behavior: add spacing
                empty_space = template.fonts["normal"]["size"] * template.spacing["paragraph"]
                current_height += empty_space
                i += 1
                continue

        # Estimate this element's height
        elem_height = estimate_height_func(elem, template)

        # Check if this is a major heading (h1 or h2)
        is_major_heading = elem.type == "heading" and elem.level in [1, 2]

        # Only start new chunk at major heading if heading + content won't fit
        if is_major_heading and current_chunk.elements:
            # Estimate space needed for heading + minimal content (e.g., 200px for content)
            min_content_space = 200
            space_needed = elem_height + min_content_space

            # Start new chunk only if heading + minimal content won't fit
            if current_height + space_needed > effective_max_height:
                # Save current chunk
                current_chunk.estimated_height = current_height + template.padding["bottom"]
                chunks.append(current_chunk)

                # Start new chunk
                current_chunk = Chunk(number=len(chunks) + 1)
                current_height = template.padding["top"]

        # Update section heading when we encounter h1 or h2
        if is_major_heading:
            current_section_heading = elem.text
            current_chunk.section_heading = current_section_heading

        # Check if adding this element would exceed max height
        if current_height + elem_height > effective_max_height:
            # IMPORTANT: Don't create chunks with only headings
            # If current chunk only has a heading, force-add content even if slightly over
            if len(current_chunk.elements) == 1 and current_chunk.elements[0].type == "heading":
                # Just add this element even if it goes over (better than heading-only)
                current_chunk.add_element(elem, elem_height)
                current_height += elem_height
                i += 1
                continue

            # Save current chunk if it has content and is not heading-only
            if current_chunk.elements and not (len(current_chunk.elements) == 1 and current_chunk.elements[0].type == "heading"):
                current_chunk.estimated_height = current_height + template.padding["bottom"]
                chunks.append(current_chunk)

                # Start new chunk (continuation of same section)
                current_chunk = Chunk(
                    number=len(chunks) + 1,
                    section_heading=current_section_heading,
                    is_continuation=True
                )
                current_height = template.padding["top"]

                # Reserve space for section header on continuation pages
                if current_section_heading:
                    current_height += continuation_header_height

            # Check if single element is too large
            if elem_height > effective_max_height - continuation_header_height:
                # Need to split the element (for paragraphs)
                if elem.type == "paragraph":
                    split_parts = _split_long_element(elem, effective_max_height - continuation_header_height,
                                                     estimate_height_func, template)
                    for part in split_parts:
                        part_height = estimate_height_func(part, template)
                        current_chunk.add_element(part, part_height)
                        current_height += part_height

                        if current_height >= effective_max_height and part != split_parts[-1]:
                            current_chunk.estimated_height = current_height + template.padding["bottom"]
                            chunks.append(current_chunk)
                            current_chunk = Chunk(
                                number=len(chunks) + 1,
                                section_heading=current_section_heading,
                                is_continuation=True
                            )
                            current_height = template.padding["top"]
                            if current_section_heading:
                                current_height += continuation_header_height
                    i += 1
                    continue
                else:
                    # For headings/lists, just add to chunk
                    current_chunk.add_element(elem, elem_height)
                    current_height += elem_height
                    i += 1
                    continue

        # Add element to current chunk
        current_chunk.add_element(elem, elem_height)
        current_height += elem_height
        i += 1

    # Add final chunk if it has content
    if current_chunk.elements:
        current_chunk.estimated_height = current_height + template.padding["bottom"]
        chunks.append(current_chunk)

    return chunks


def _split_long_element(elem: Element, max_height: float,
                       estimate_height_func, template) -> List[Element]:
    """
    Split a long paragraph element into multiple parts that fit within max_height.

    Splits at word boundaries for Latin text, character boundaries for CJK.
    """
    words = elem.text.split()
    parts = []
    current_part_words = []

    for word in words:
        # Try adding this word
        test_text = ' '.join(current_part_words + [word])
        test_elem = Element(type=elem.type, text=test_text,
                          level=elem.level, is_bold=elem.is_bold,
                          list_number=elem.list_number)
        test_height = estimate_height_func(test_elem, template)

        if test_height > max_height and current_part_words:
            # Save current part and start new one
            part_text = ' '.join(current_part_words)
            parts.append(Element(type=elem.type, text=part_text,
                               level=elem.level, is_bold=elem.is_bold,
                               list_number=elem.list_number))
            current_part_words = [word]
        else:
            current_part_words.append(word)

    # Add final part
    if current_part_words:
        part_text = ' '.join(current_part_words)
        parts.append(Element(type=elem.type, text=part_text,
                           level=elem.level, is_bold=elem.is_bold,
                           list_number=elem.list_number))

    return parts if parts else [elem]
