"""
Utility functions for text processing and formatting.
"""

def wrap_text(text: str, max_width: int, max_chars_per_line: int = 25) -> str:
    """
    Wraps text automatically to ensure it doesn't overflow horizontally.
    
    Args:
        text (str): The input text to wrap.
        max_width (int): The max width of the container.
        max_chars_per_line (int): Maximum characters before breaking to a new line.
        
    Returns:
        str: Wrapped text with newline characters.
    """
    words = text.split(" ")
    lines = []
    current_line = []
    current_length = 0
    
    for word in words:
        if current_length + len(word) > max_chars_per_line:
            lines.append(" ".join(current_line))
            current_line = [word]
            current_length = len(word)
        else:
            current_line.append(word)
            current_length += len(word) + 1 # +1 for space
            
    if current_line:
        lines.append(" ".join(current_line))
        
    return "\n".join(lines)
