# Xiaohongshu Image Formatter

Convert markdown text to beautifully formatted images optimized for Xiaohongshu (小红书) posts.

## Features

- **Text-First Architecture**: Intelligently chunks markdown content before rendering for better pagination control
- **Auto-Optimization**: Automatically fit content within image count limits (e.g., Xiaohongshu's 18-image limit)
- **Template System**: Three built-in templates (minimal, bold, colorful) with custom template support
- **Heading Highlights**: Visual decoration with highlight backgrounds and border lines for better hierarchy
- **Preview Mode**: Visualize chunk boundaries before rendering
- **CJK Support**: Proper handling of Chinese, Japanese, and Korean text
- **Customizable Styling**: Override fonts, colors, backgrounds, and padding
- **Fast**: Renders typical posts in <1 second

## Installation

### Using uv (recommended)

```bash
# Clone or navigate to the repository
cd alfred-split-images

# Create virtual environment
uv venv

# Install dependencies
uv pip install Pillow
```

### Using pip with virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Quick Start

### Basic Usage

```bash
# Using venv Python
.venv/bin/python xiaohongshu.py your_post.md

# With activated venv
python xiaohongshu.py your_post.md
```

This will:
1. Parse your markdown file
2. Split content into chunks that fit 1080×1440px images
3. Render images to `split_images/` directory
4. Generate `split_1.png`, `split_2.png`, etc.

### Preview Before Rendering

```bash
.venv/bin/python xiaohongshu.py your_post.md --preview
```

Shows a text preview of how content will be chunked, then prompts for confirmation.

### Fit Content Within Image Limit

Xiaohongshu has an 18-image limit per post. Automatically optimize your content to fit:

```bash
# Automatically reduce fonts/padding to fit in 18 images
.venv/bin/python xiaohongshu.py your_post.md --max-images 18

# Works with any target
.venv/bin/python xiaohongshu.py your_post.md --max-images 10
```

The optimizer will:
- Reduce font sizes proportionally (minimum 28px for readability)
- Reduce padding (minimum 40px per side)
- Tighten line and paragraph spacing
- Skip empty lines entirely
- Preserve image dimensions (1080×1440px)

### Using Different Templates

```bash
# Minimal template (default) - clean white background
.venv/bin/python xiaohongshu.py your_post.md --template minimal

# Bold template - larger fonts, high contrast
.venv/bin/python xiaohongshu.py your_post.md --template bold

# Colorful template - gradient backgrounds, colored headings
.venv/bin/python xiaohongshu.py your_post.md --template colorful
```

## Command-Line Options

### Optimization Options

```bash
# Fit content within maximum number of images (Xiaohongshu limit: 18)
.venv/bin/python xiaohongshu.py post.md --max-images 18

# Preview optimization results before rendering
.venv/bin/python xiaohongshu.py post.md --max-images 18 --preview
```

### Output Options

```bash
# Specify output directory
.venv/bin/python xiaohongshu.py post.md --output /path/to/output

# Custom dimensions (override template)
.venv/bin/python xiaohongshu.py post.md --width 1080 --height 1440
```

### Style Customization

```bash
# Override background color
.venv/bin/python xiaohongshu.py post.md --background "#F5F5F5"

# Override text color
.venv/bin/python xiaohongshu.py post.md --text-color "#333333"

# Scale font sizes
.venv/bin/python xiaohongshu.py post.md --font-size 48

# Override padding
.venv/bin/python xiaohongshu.py post.md --padding 100
```

### Template Management

```bash
# Save current settings as custom template
.venv/bin/python xiaohongshu.py post.md --font-size 50 --save-template my-template.json

# Use custom template
.venv/bin/python xiaohongshu.py post.md --template my-template.json

# Create default config file
.venv/bin/python xiaohongshu.py --init-config
```

## Supported Markdown

The formatter supports basic markdown syntax:

- **Headings**: `# H1`, `## H2`, `### H3`
- **Paragraphs**: Text blocks separated by blank lines
- **Lists**: Bullet lists (`- ` or `* `) and numbered lists (`1. `, `2. `)
- **Bold text**: `**bold**` or `__bold__`

## Templates

### Built-in Templates

#### Minimal (default)
- Clean white background
- Black headings, dark gray text
- Font: PingFang SC
- Padding: 80px (top/bottom), 60px (left/right)

#### Bold
- Off-white background (#F8F8F8)
- Larger headings (up to 88px)
- Higher line spacing
- Padding: 100px (top/bottom), 80px (left/right)

#### Colorful
- Light pink background (#FFF5F7)
- Colored headings (pink, purple, violet)
- Font: PingFang SC
- Padding: 90px (top/bottom), 70px (left/right)

### Creating Custom Templates

Templates are JSON files with the following structure:

```json
{
  "name": "my-template",
  "dimensions": {
    "width": 1080,
    "height": 1440
  },
  "background": "#FFFFFF",
  "padding": {
    "top": 80,
    "right": 60,
    "bottom": 80,
    "left": 60
  },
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
  "spacing": {
    "line": 1.5,
    "paragraph": 0.8
  },
  "heading_decoration": {
    "enabled": true,
    "background": "#E8F5AA",
    "border_color": "#000000",
    "border_width": 2,
    "padding": 12
  }
}
```

### Heading Decoration

Headings can be visually enhanced with highlight backgrounds and border lines to improve visual hierarchy:

```json
{
  "heading_decoration": {
    "enabled": true,            // Enable/disable decoration
    "background": "#E8F5AA",    // Highlight background color
    "border_color": "#000000",  // Top/bottom border color
    "border_width": 2,          // Border thickness (px)
    "padding": 12              // Internal padding (px)
  }
}
```

**Built-in template styles**:
- **minimal**: Clean yellow-green highlight (`#E8F5AA`) with 2px borders
- **bold**: Saturated yellow highlight (`#FFE66D`) with 3px borders
- **colorful**: Decoration disabled (uses gradient text colors instead)

**To disable decoration** in a custom template:
```json
{
  "heading_decoration": {
    "enabled": false
  }
}
```

## Examples

### Example 1: Simple Post

```markdown
# My Xiaohongshu Post

This is a simple post with some **bold text**.

## Section 1

Some content here.

- Point 1
- Point 2
- Point 3
```

```bash
.venv/bin/python xiaohongshu.py example.md --preview --yes
```

### Example 2: Custom Styling

```bash
.venv/bin/python xiaohongshu.py post.md \
  --template bold \
  --background "#FFF5F7" \
  --font-size 45 \
  --preview
```

### Example 3: Save as Custom Template

```bash
.venv/bin/python xiaohongshu.py post.md \
  --font-size 50 \
  --background "#F0F0F0" \
  --padding 100 \
  --save-template my-style.json

# Use later
.venv/bin/python xiaohongshu.py another-post.md --template my-style.json
```

## Architecture

The tool uses a **text-first** approach:

1. **Parse**: Markdown → Structured Elements (headings, paragraphs, lists)
2. **Estimate**: Calculate rendered height for each element using font metrics
3. **Chunk**: Group elements into chunks that fit target height (1440px)
4. **Preview** (optional): Show chunks and get user confirmation
5. **Render**: Convert each chunk to a 1080×1440px PNG image

This approach provides better pagination control compared to the legacy image-first method.

## Legacy Scripts

The old implementation is still available:

- `markdown_to_image.py` - Convert markdown to single image
- `split_image.py` - Split existing image by white lines
- `markdown_to_split_legacy.py` - Old combined workflow

These scripts use the image-first approach (render full image, then split).

## Project Structure

```
alfred-split-images/
├── xiaohongshu/           # Main package
│   ├── chunker.py         # Text parsing and chunking
│   ├── estimator.py       # Height estimation
│   ├── renderer.py        # Image rendering
│   ├── templates.py       # Template management
│   ├── preview.py         # Preview mode
│   └── cli.py             # Command-line interface
├── templates/             # Built-in templates
│   ├── minimal.json
│   ├── bold.json
│   └── colorful.json
├── xiaohongshu.py         # Main entry point
└── tests/                 # Unit tests

Legacy scripts:
├── markdown_to_image.py
├── split_image.py
└── markdown_to_split_legacy.py
```

## Development

### Running Tests

```bash
# Install pytest
uv pip install pytest

# Run tests
.venv/bin/pytest
```

### Adding New Templates

1. Create JSON file in `templates/` directory
2. Follow the template schema (see above)
3. Use with `--template your-template-name`

## Troubleshooting

### Fonts Not Found

The tool uses macOS system fonts (PingFang SC, STHeiti). If fonts are missing:

- Ensure you're on macOS
- The tool will fall back to Helvetica or Arial
- Specify custom fonts in your template

### Images Too Large/Small

Adjust chunk height or font sizes:

```bash
# Larger chunks (fewer images)
.venv/bin/python xiaohongshu.py post.md --height 1600

# Smaller fonts (more content per image)
.venv/bin/python xiaohongshu.py post.md --font-size 36
```

### Text Overflow

If content exceeds estimated height:

- A warning will be logged
- Image will still render (may be cut off at bottom)
- Use preview mode to check before rendering
- Adjust template padding or font sizes

## Performance

- Typical post (1000 characters, 2-3 chunks): <0.3 seconds
- Large post (5000 characters, 10+ chunks): <1 second
- Font caching minimizes repeated font loading
- Memory efficient (processes chunks one at a time)

## License

MIT License

## Author

Alfred Split Images - Xiaohongshu Image Formatter

## Version

2.0.0 - Text-First Architecture (December 2025)
