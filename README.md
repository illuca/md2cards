# Xiaohongshu Image Formatter

Convert markdown text to beautifully formatted images optimized for Xiaohongshu (小红书) posts.

## Features

- **Professional Text Rendering**: Uses Cairo + Pango for proper baseline alignment of CJK text, punctuation, and numbers
- **Text-First Architecture**: Intelligently chunks markdown content before rendering for better pagination control
- **Auto-Optimization**: Automatically fit content within image count limits (e.g., Xiaohongshu's 18-image limit)
- **Template System**: Three built-in templates (minimal, bold, colorful) with custom template support
- **Heading Highlights**: Visual decoration with highlight backgrounds and border lines for better hierarchy
- **Preview Mode**: Visualize chunk boundaries before rendering
- **Perfect CJK Typography**: Proper baseline alignment for Chinese punctuation (，。), parentheses (（）), and mixed CJK/Latin/numbers
- **Customizable Styling**: Override fonts, colors, backgrounds, and padding
- **Fast**: Renders 18 images in ~1 second

## Installation

### System Dependencies (macOS)

First, install Cairo, Pango, and related libraries via Homebrew:

```bash
# Install Cairo + Pango rendering libraries
brew install cairo gobject-introspection gtk+3
```

### Using uv (recommended)

```bash
# Clone or navigate to the repository
cd alfred-split-images

# Create virtual environment
uv venv

# Install Python dependencies
uv pip install pycairo PyGObject
```

### Using pip with virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
pip install pycairo PyGObject
```

**Note**: The tool uses Cairo + Pango for professional text rendering with proper baseline alignment. This is essential for correct typography of Chinese punctuation, parentheses, and mixed-script text.

## Quick Start

### Basic Usage

```bash
# Using the wrapper script (recommended)
./xiaohongshu.sh your_post.md

# Or set environment variables manually
export DYLD_LIBRARY_PATH="/opt/homebrew/lib:$DYLD_LIBRARY_PATH"
export GI_TYPELIB_PATH="/opt/homebrew/lib/girepository-1.0:$GI_TYPELIB_PATH"
.venv/bin/python -m xiaohongshu.cli your_post.md
```

This will:
1. Parse your markdown file
2. Split content into chunks that fit 1080×1440px images
3. Render images to `split_images/` directory
4. Generate `split_1.png`, `split_2.png`, etc.

### Preview Before Rendering

```bash
./xiaohongshu.sh your_post.md --preview
```

Shows a text preview of how content will be chunked, then prompts for confirmation.

### Fit Content Within Image Limit

Xiaohongshu has an 18-image limit per post. Automatically optimize your content to fit:

```bash
# Automatically reduce fonts/padding to fit in 18 images
./xiaohongshu.sh your_post.md --max-images 18

# Works with any target
./xiaohongshu.sh your_post.md --max-images 10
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
./xiaohongshu.sh your_post.md --template minimal

# Bold template - larger fonts, high contrast
./xiaohongshu.sh your_post.md --template bold

# Colorful template - gradient backgrounds, colored headings
./xiaohongshu.sh your_post.md --template colorful
```

## Command-Line Options

### Optimization Options

```bash
# Fit content within maximum number of images (Xiaohongshu limit: 18)
./xiaohongshu.sh post.md --max-images 18

# Preview optimization results before rendering
./xiaohongshu.sh post.md --max-images 18 --preview
```

### Output Options

```bash
# Specify output directory
./xiaohongshu.sh post.md --output /path/to/output

# Custom dimensions (override template)
./xiaohongshu.sh post.md --width 1080 --height 1440
```

### Style Customization

```bash
# Override background color
./xiaohongshu.sh post.md --background "#F5F5F5"

# Override text color
./xiaohongshu.sh post.md --text-color "#333333"

# Scale font sizes
./xiaohongshu.sh post.md --font-size 48

# Override padding
./xiaohongshu.sh post.md --padding 100
```

### Template Management

```bash
# Save current settings as custom template
./xiaohongshu.sh post.md --font-size 50 --save-template my-template.json

# Use custom template
./xiaohongshu.sh post.md --template my-template.json

# Create default config file
./xiaohongshu.sh --init-config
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
./xiaohongshu.sh example.md --preview --yes
```

### Example 2: Custom Styling

```bash
./xiaohongshu.sh post.md \
  --template bold \
  --background "#FFF5F7" \
  --font-size 45 \
  --preview
```

### Example 3: Save as Custom Template

```bash
./xiaohongshu.sh post.md \
  --font-size 50 \
  --background "#F0F0F0" \
  --padding 100 \
  --save-template my-style.json

# Use later
./xiaohongshu.sh another-post.md --template my-style.json
```

## Rendering Engine: Cairo + Pango

The tool uses **Cairo** for graphics and **Pango** for professional text layout. This combination provides:

### Why Cairo + Pango?

**Problem with PIL/Pillow**: PIL was designed for simple Latin text and fundamentally cannot handle proper baseline alignment for mixed scripts. Chinese punctuation (，。) appeared floating in the middle of lines, parentheses (（）) were positioned too high, and numbers didn't align with CJK characters.

**Cairo + Pango Solution**:
- **HarfBuzz shaping**: Automatically handles complex text layout
- **Proper baselines**: Each script (CJK, Latin, Arabic) gets correct baseline positioning
- **No manual offsets**: Pango knows where to place every character automatically
- **Professional quality**: Same rendering engine used by GTK, Firefox, Chrome

### Typography Improvements

✓ **Chinese punctuation** (，。、！？) sits at baseline, not floating
✓ **Parentheses and brackets** (（）【】「」) align correctly
✓ **Numbers** (0-9) align with both CJK and Latin text
✓ **Mixed scripts** handled automatically without manual intervention

### Performance

- **Fast**: 18 images in ~1 second
- **Accurate**: Height estimation uses actual Pango metrics
- **Memory efficient**: ~50MB peak for typical documents

## Architecture

The tool uses a **text-first** approach:

1. **Parse**: Markdown → Structured Elements (headings, paragraphs, lists)
2. **Estimate**: Calculate rendered height for each element using Pango metrics
3. **Chunk**: Group elements into chunks that fit target height (1440px)
4. **Preview** (optional): Show chunks and get user confirmation
5. **Render**: Convert each chunk to PNG using Cairo + Pango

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
├── xiaohongshu/              # Main package
│   ├── chunker.py            # Text parsing and chunking
│   ├── estimator_cairo.py    # Height estimation (Cairo+Pango)
│   ├── renderer_cairo.py     # Image rendering (Cairo+Pango)
│   ├── optimizer.py          # Max-images optimization
│   ├── templates.py          # Template management
│   ├── preview.py            # Preview mode
│   └── cli.py                # Command-line interface
├── templates/                # Built-in templates
│   ├── minimal.json
│   ├── bold.json
│   └── colorful.json
├── xiaohongshu.sh           # Wrapper script (sets library paths)
├── test_cairo_pango.py      # Cairo+Pango proof of concept
└── tests/                   # Unit tests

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

### Cairo/Pango Library Not Found

If you see errors about `libgobject` or `libglib` not found:

```bash
# Make sure Homebrew libraries are installed
brew list cairo gobject-introspection gtk+3

# Use the wrapper script (sets library paths automatically)
./xiaohongshu.sh your_post.md

# Or set environment variables manually
export DYLD_LIBRARY_PATH="/opt/homebrew/lib:$DYLD_LIBRARY_PATH"
export GI_TYPELIB_PATH="/opt/homebrew/lib/girepository-1.0:$GI_TYPELIB_PATH"
```

### Fonts Not Found

The tool uses macOS system fonts (PingFang SC). If fonts are missing:

- Ensure you're on macOS
- Pango will automatically fall back to available system fonts
- Specify custom fonts in your template

### Images Too Large/Small

Adjust chunk height or font sizes:

```bash
# Larger chunks (fewer images)
./xiaohongshu.sh post.md --height 1600

# Smaller fonts (more content per image)
./xiaohongshu.sh post.md --font-size 36
```

### Text Overflow

If content exceeds estimated height:

- A warning will be logged
- Image will still render (may be cut off at bottom)
- Use preview mode to check before rendering
- Adjust template padding or font sizes

## Performance

- Typical post (1000 characters, 2-3 chunks): <0.3 seconds
- Large post (5000 characters, 18 chunks): ~1 second
- Cairo rendering is fast and efficient
- Memory efficient (processes chunks one at a time, ~50MB peak)

## License

MIT License

## Author

Alfred Split Images - Xiaohongshu Image Formatter

## Version

2.1.0 - Cairo + Pango Professional Rendering (December 2025)
- Proper baseline alignment for CJK typography
- Professional text rendering with Cairo + Pango
- Fixed punctuation, parentheses, and number alignment issues
