#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Command-Line Interface Module

Main CLI for xiaohongshu formatter.
"""

import argparse
import os
import sys
import time

# Set up library paths for Cairo/Pango (macOS)
os.environ['DYLD_LIBRARY_PATH'] = f"/opt/homebrew/lib:{os.environ.get('DYLD_LIBRARY_PATH', '')}"
os.environ['GI_TYPELIB_PATH'] = f"/opt/homebrew/lib/girepository-1.0:{os.environ.get('GI_TYPELIB_PATH', '')}"

from xiaohongshu.chunker import parse_markdown, chunk_elements
from xiaohongshu.templates import load_template, save_template, create_default_template
from xiaohongshu.estimator_cairo import estimate_element_height_cairo as estimate_element_height
from xiaohongshu.renderer_cairo import render_chunks_cairo as render_chunks
from xiaohongshu.preview import show_preview
from xiaohongshu.optimizer import optimize_for_max_images


def main():
    """Main CLI entry point"""
    parser = create_argument_parser()
    args = parser.parse_args()

    # Handle special commands
    if args.init_config:
        return init_config()

    # Validate input file
    if not os.path.exists(args.markdown_file):
        print(f"Error: Markdown file not found: {args.markdown_file}")
        return 1

    # Load template
    try:
        if args.template:
            template = load_template(args.template)
        else:
            template = load_template("minimal")
    except Exception as e:
        print(f"Error loading template: {e}")
        print("Using default minimal template")
        template = create_default_template()

    # Apply CLI overrides to template
    if args.width:
        template.dimensions["width"] = args.width
    if args.height:
        template.dimensions["height"] = args.height
    if args.background:
        template.background = args.background
    if args.text_color:
        template.fonts["normal"]["color"] = args.text_color
    if args.font_size:
        # Scale all fonts proportionally
        scale_factor = args.font_size / template.fonts["normal"]["size"]
        for font_key in template.fonts:
            template.fonts[font_key]["size"] = int(template.fonts[font_key]["size"] * scale_factor)
    if args.padding:
        for key in template.padding:
            template.padding[key] = args.padding

    # Save template if requested
    if args.save_template:
        try:
            save_template(template, args.save_template)
            print(f"Template saved to: {args.save_template}")
        except Exception as e:
            print(f"Error saving template: {e}")

    # Read markdown file
    try:
        with open(args.markdown_file, 'r', encoding='utf-8') as f:
            markdown_text = f.read()
    except Exception as e:
        print(f"Error reading markdown file: {e}")
        return 1

    # Parse markdown
    print(f"Parsing markdown: {args.markdown_file}")
    elements = parse_markdown(markdown_text)
    print(f"Parsed {len(elements)} elements")

    # Optimize template if max_images is specified
    if args.max_images:
        print(f"\nOptimizing template for max {args.max_images} images...")
        original_template = template
        template = optimize_for_max_images(
            elements,
            template,
            args.max_images,
            estimate_element_height
        )

        # Show optimization details
        font_reduction = ((original_template.fonts["normal"]["size"] - template.fonts["normal"]["size"]) /
                         original_template.fonts["normal"]["size"] * 100)
        padding_reduction = ((original_template.padding["top"] - template.padding["top"]) /
                            original_template.padding["top"] * 100)

        if font_reduction > 0 or padding_reduction > 0:
            print(f"  Reduced fonts by {font_reduction:.1f}%, padding by {padding_reduction:.1f}%")
        else:
            print(f"  No optimization needed (content already fits)")

    # Chunk elements
    print("\nChunking text...")
    chunks = chunk_elements(
        elements,
        max_height=template.dimensions["height"],
        estimate_height_func=estimate_element_height,
        template=template,
        skip_empty_elements=bool(args.max_images)  # Skip empty elements when optimizing
    )

    # Show result with target comparison if max_images was set
    if args.max_images:
        if len(chunks) <= args.max_images:
            print(f"✓ Generated {len(chunks)} chunks (target: {args.max_images})")
        else:
            print(f"⚠ Generated {len(chunks)} chunks (target: {args.max_images} - minimum possible)")
    else:
        print(f"Created {len(chunks)} chunks")

    # Preview mode
    if args.preview:
        if not show_preview(chunks, template, auto_confirm=args.yes):
            print("Cancelled by user")
            return 0

    # Determine output directory
    if args.output:
        output_dir = args.output
    else:
        # Default: split_images subdirectory next to markdown file
        markdown_dir = os.path.dirname(os.path.abspath(args.markdown_file))
        output_dir = os.path.join(markdown_dir, 'split_images')

    # Render chunks
    print(f"\nRendering to: {output_dir}")
    start_time = time.time()

    result = render_chunks(chunks, template, output_dir)

    elapsed_time = time.time() - start_time

    # Display results
    print("\n" + "=" * 60)
    if result["success"]:
        print(f"✓ Success! {result['count']} images generated")
        print(f"  Output directory: {output_dir}")
        print(f"  Time taken: {elapsed_time:.2f}s")
        print(f"  Template: {template.name}")
        print(f"  Dimensions: {template.dimensions['width']}×{template.dimensions['height']}px")
    else:
        print(f"✗ Failed: {result['message']}")
    print("=" * 60)

    return 0 if result["success"] else 1


def create_argument_parser():
    """Create and configure argument parser"""
    parser = argparse.ArgumentParser(
        description='Xiaohongshu Image Formatter - Convert markdown to optimized images',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic usage with default template
  %(prog)s post.md

  # Use bold template
  %(prog)s post.md --template bold

  # Custom output directory
  %(prog)s post.md --output /path/to/output

  # Preview before rendering
  %(prog)s post.md --preview

  # Custom dimensions
  %(prog)s post.md --width 1080 --height 1440

  # Fit content in 18 images (Xiaohongshu limit)
  %(prog)s post.md --max-images 18

  # Custom styling
  %(prog)s post.md --background "#F5F5F5" --text-color "#333333"

  # Save custom settings as template
  %(prog)s post.md --font-size 48 --save-template my-template.json

Built-in templates: minimal, bold, colorful
        """
    )

    # Positional arguments
    parser.add_argument(
        'markdown_file',
        nargs='?',
        help='Markdown file to convert'
    )

    # Output options
    parser.add_argument(
        '--output', '-o',
        help='Output directory for images (default: split_images/ next to input file)'
    )

    # Template options
    parser.add_argument(
        '--template', '-t',
        help='Template name (minimal/bold/colorful) or path to JSON file'
    )

    # Dimension overrides
    parser.add_argument(
        '--width',
        type=int,
        help='Override image width (default from template)'
    )
    parser.add_argument(
        '--height',
        type=int,
        help='Override image height (default from template)'
    )

    # Style overrides
    parser.add_argument(
        '--background',
        help='Override background color (hex format: #RRGGBB)'
    )
    parser.add_argument(
        '--text-color',
        help='Override normal text color (hex format: #RRGGBB)'
    )
    parser.add_argument(
        '--font-size',
        type=int,
        help='Override base font size (scales all fonts proportionally)'
    )
    parser.add_argument(
        '--padding',
        type=int,
        help='Override padding on all sides (in pixels)'
    )

    # Optimization options
    parser.add_argument(
        '--max-images',
        type=int,
        help='Maximum number of images to generate (auto-optimizes template to fit)'
    )

    # Mode flags
    parser.add_argument(
        '--preview', '-p',
        action='store_true',
        help='Show preview of chunks before rendering'
    )
    parser.add_argument(
        '--yes', '-y',
        action='store_true',
        help='Auto-confirm preview (skip prompt)'
    )

    # Template management
    parser.add_argument(
        '--save-template',
        help='Save current settings as JSON template file'
    )
    parser.add_argument(
        '--init-config',
        action='store_true',
        help='Create default config file (xiaohongshu.json) in current directory'
    )

    return parser


def init_config():
    """Create default config file"""
    config_path = 'xiaohongshu.json'

    if os.path.exists(config_path):
        response = input(f"{config_path} already exists. Overwrite? [y/n]: ").strip().lower()
        if response not in ['y', 'yes']:
            print("Cancelled")
            return 0

    # Create default template and save
    template = create_default_template()
    try:
        save_template(template, config_path)
        print(f"✓ Default config created: {config_path}")
        print("You can edit this file to customize default settings")
        return 0
    except Exception as e:
        print(f"✗ Error creating config: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
