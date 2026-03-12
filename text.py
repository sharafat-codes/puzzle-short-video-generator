from moviepy import TextClip, CompositeVideoClip
from config import STYLE_CONFIG


def parse_color(color_value):
    """
    Parse color from config - handles hex strings, color names, and tuples.
    """
    if isinstance(color_value, str):
        # Handle hex colors
        if color_value.startswith('#'):
            return color_value
        # Handle color names
        return color_value
    elif isinstance(color_value, (tuple, list)):
        # RGB tuple
        return color_value
    return color_value


def create_styled_text(text: str, role: str, size: tuple) -> CompositeVideoClip:
    """
    Creates a styled TextClip wrapped in a CompositeVideoClip containing
    a shadow layer and a stroke layer (if supported or simulated) for maximum
    readability on any background.

    Args:
        text: The text to render.
        role: Key in STYLE_CONFIG (e.g., 'hook', 'puzzle', 'countdown') to determine styling.
        size: Tuple (width, height) of the text container.

    Returns:
        CompositeVideoClip with shadow + main text.
    """
    color = parse_color(STYLE_CONFIG["colors"].get(role, "white"))
    font_size = STYLE_CONFIG["font_sizes"].get(role, 70)
    font_family = STYLE_CONFIG.get("font_family", "Impact")
    stroke_color = parse_color(STYLE_CONFIG["colors"].get("stroke", "black"))
    shadow_color = parse_color(STYLE_CONFIG["colors"].get("shadow", "black"))
    stroke_width = STYLE_CONFIG.get("stroke_width", 3)

    # Add vertical padding to prevent clipping (especially for descenders)
    padded_size = (size[0], size[1] + 20)

    # We create the main text clip. MoviePy v2 supports stroke_color and stroke_width
    main_text = TextClip(
        text=text,
        font=font_family,
        font_size=font_size,
        color=color,
        stroke_color=stroke_color,
        stroke_width=stroke_width,
        size=padded_size,
        method='caption',
        text_align='center'
    )

    # Create the shadow clip (same text, darker color, no stroke, offset)
    shadow_offset = STYLE_CONFIG.get("shadow_offset", (3, 3))
    shadow_opacity = STYLE_CONFIG.get("shadow_opacity", 0.5)

    shadow_text = TextClip(
        text=text,
        font=font_family,
        font_size=font_size,
        color=shadow_color,
        # No stroke on shadow for a cleaner look
        size=padded_size,
        method='caption',
        text_align='center'
    ).with_opacity(shadow_opacity)

    # Position both - main text exactly at (0,0), shadow shifted
    shadow_layered = shadow_text.with_position((shadow_offset[0], shadow_offset[1]))
    main_layered = main_text.with_position((0, 0))

    composite = CompositeVideoClip(
        [shadow_layered, main_layered],
        size=(padded_size[0] + shadow_offset[0], padded_size[1] + shadow_offset[1])
    ).with_position('center')

    return composite


def create_gradient_text(text: str, font_size: int, size: tuple,
                         top_color: str = '#FFD700',
                         bottom_color: str = '#FF6B35') -> CompositeVideoClip:
    """
    Creates text with a gradient effect (simulated with multiple layers).
    Great for CTAs and attention-grabbing text.

    Note: True gradient text requires PIL manipulation. This is a simplified version
    that creates a bold, high-contrast text instead.
    """
    font_family = STYLE_CONFIG.get("font_family", "Impact")

    padded_size = (size[0], size[1] + 20)
    
    # Main text with top color
    main_text = TextClip(
        text=text,
        font=font_family,
        font_size=font_size,
        color=top_color,
        stroke_color='black',
        stroke_width=4,
        size=padded_size,
        method='caption',
        text_align='center'
    )

    # Glow layer
    glow_text = TextClip(
        text=text,
        font=font_family,
        font_size=font_size,
        color=bottom_color,
        size=padded_size,
        method='caption',
        text_align='center'
    ).with_opacity(0.3)

    # Stack with glow behind
    composite = CompositeVideoClip(
        [glow_text.with_position((4, 4)), main_text.with_position((0, 0))],
        size=(padded_size[0] + 4, padded_size[1] + 4)
    ).with_position('center')

    return composite
