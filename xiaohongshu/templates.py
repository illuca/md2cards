#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Template Management Module

Loads and manages rendering templates for different Xiaohongshu styles.
"""

import json
import os
from typing import Dict, Any, Optional


class Template:
    """
    Template class for rendering configuration.

    Contains all styling parameters: dimensions, fonts, colors, spacing.
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize template from configuration dictionary.

        Args:
            config: Dictionary with template configuration
        """
        self.name = config.get("name", "custom")
        self.dimensions = config["dimensions"]
        self.background = config["background"]
        self.padding = config["padding"]
        self.fonts = config["fonts"]
        self.spacing = config["spacing"]

        # Heading decoration configuration (optional)
        self.heading_decoration = config.get("heading_decoration", {
            "enabled": False  # Disabled by default for backward compatibility
        })

        # Validate required fields
        self._validate()

    def _validate(self):
        """Validate template has all required fields"""
        required_dim = ["width", "height"]
        required_padding = ["top", "right", "bottom", "left"]
        required_fonts = ["h1", "h2", "normal"]
        required_spacing = ["line", "paragraph"]

        # Check dimensions
        for key in required_dim:
            if key not in self.dimensions:
                raise ValueError(f"Template missing dimensions.{key}")

        # Check padding
        for key in required_padding:
            if key not in self.padding:
                raise ValueError(f"Template missing padding.{key}")

        # Check fonts
        for key in required_fonts:
            if key not in self.fonts:
                raise ValueError(f"Template missing fonts.{key}")

        # Check spacing
        for key in required_spacing:
            if key not in self.spacing:
                raise ValueError(f"Template missing spacing.{key}")

        # Validate font structure
        for font_key, font_config in self.fonts.items():
            if "size" not in font_config:
                raise ValueError(f"Template font '{font_key}' missing size")
            if "color" not in font_config:
                raise ValueError(f"Template font '{font_key}' missing color")

        # Validate heading decoration if enabled
        if self.heading_decoration.get("enabled"):
            required_decoration = ["background", "border_color", "border_width", "padding"]
            for key in required_decoration:
                if key not in self.heading_decoration:
                    raise ValueError(f"Template heading_decoration missing {key}")

    def get_content_width(self) -> int:
        """Calculate content area width (after padding)"""
        return self.dimensions["width"] - self.padding["left"] - self.padding["right"]

    def get_content_height(self) -> int:
        """Calculate content area height (after padding)"""
        return self.dimensions["height"] - self.padding["top"] - self.padding["bottom"]

    def to_dict(self) -> Dict[str, Any]:
        """Export template as dictionary for saving"""
        return {
            "name": self.name,
            "dimensions": self.dimensions,
            "background": self.background,
            "padding": self.padding,
            "fonts": self.fonts,
            "spacing": self.spacing,
            "heading_decoration": self.heading_decoration,
        }


def load_template(name_or_path: str) -> Template:
    """
    Load template by name or from file path.

    Built-in templates: 'minimal', 'bold', 'colorful'
    Custom templates: provide path to JSON file

    Args:
        name_or_path: Template name or file path

    Returns:
        Template object

    Raises:
        FileNotFoundError: If template file not found
        ValueError: If template JSON is invalid
    """
    # Check if it's a built-in template
    builtin_templates = ["minimal", "bold", "colorful"]

    if name_or_path in builtin_templates:
        # Load built-in template
        template_dir = os.path.join(os.path.dirname(__file__), "..", "templates")
        template_path = os.path.join(template_dir, f"{name_or_path}.json")
    else:
        # Treat as file path
        template_path = name_or_path

    # Expand user path
    template_path = os.path.expanduser(template_path)

    # Check if file exists
    if not os.path.exists(template_path):
        # Fallback to minimal template with warning
        print(f"Warning: Template '{name_or_path}' not found, using 'minimal'")
        return load_template("minimal")

    # Load JSON
    try:
        with open(template_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON in template file: {e}")

    # Create and return template
    return Template(config)


def save_template(template: Template, output_path: str):
    """
    Save template to JSON file.

    Args:
        template: Template object to save
        output_path: Path to save JSON file
    """
    output_path = os.path.expanduser(output_path)

    # Ensure directory exists
    os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)

    # Save JSON
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(template.to_dict(), f, indent=2, ensure_ascii=False)


def create_default_template() -> Template:
    """
    Create default minimal template (fallback if built-in files missing).

    Returns:
        Template object with default minimal styling
    """
    config = {
        "name": "minimal",
        "dimensions": {"width": 1080, "height": 1440},
        "background": "#FFFFFF",
        "padding": {"top": 80, "right": 60, "bottom": 80, "left": 60},
        "fonts": {
            "h1": {
                "family": "PingFang SC",
                "size": 72,
                "color": "#000000",
                "weight": "bold"
            },
            "h2": {
                "family": "PingFang SC",
                "size": 56,
                "color": "#333333",
                "weight": "semibold"
            },
            "h3": {
                "family": "PingFang SC",
                "size": 48,
                "color": "#333333",
                "weight": "semibold"
            },
            "normal": {
                "family": "PingFang SC",
                "size": 40,
                "color": "#333333",
                "weight": "regular"
            },
            "list": {
                "family": "PingFang SC",
                "size": 40,
                "color": "#333333",
                "weight": "regular"
            }
        },
        "spacing": {"line": 1.5, "paragraph": 0.8}
    }
    return Template(config)
