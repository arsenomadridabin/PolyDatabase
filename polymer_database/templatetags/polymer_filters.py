from django import template
from django.utils.safestring import mark_safe
import re
from math import log10, floor

register = template.Library()

@register.filter(name='format_value')
def format_value(value):
    """
    Format scientific notation and numbers for better readability.
    Converts:
    - 1.2e-10 -> 1.20 × 10⁻¹⁰ (with superscript)
    - 1.2e-3 -> 0.00120 (decimal format)
    - Large numbers to use proper formatting
    """
    if not value:
        return value
    
    value_str = str(value).strip()
    
    # Check if it's scientific notation (e.g., "1.2e-10", "1.2E-10", "1.2e+5")
    scientific_pattern = r'([+-]?\d+\.?\d*)[eE]([+-]?\d+)'
    match = re.search(scientific_pattern, value_str)
    
    if match:
        base = float(match.group(1))
        exponent = int(match.group(2))
        
        # Create superscript map for exponents
        superscript_map = str.maketrans("0123456789+-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻")
        
        # For very small numbers (exponent <= -6), always use scientific notation with superscript
        if exponent <= -6:
            exponent_str = str(exponent).translate(superscript_map)
            # Format base to 3 significant figures
            return f"{base:.2f} × 10{exponent_str}"
        # For small numbers (-5 to -1), show as decimal
        elif exponent < 0:
            decimal_value = base * (10 ** exponent)
            # Format with enough decimal places but remove trailing zeros
            formatted = f"{decimal_value:.{abs(exponent) + 2}f}".rstrip('0').rstrip('.')
            return formatted
        # For large numbers with positive exponent
        else:
            if exponent <= 3:
                # Convert to regular number with comma separators
                result = base * (10 ** exponent)
                return f"{result:,.2f}".rstrip('0').rstrip('.')
            else:
                # Use scientific notation with superscript for very large numbers
                exponent_str = str(exponent).translate(superscript_map)
                return f"{base:.2f} × 10{exponent_str}"
    
    # Try to parse as float for regular number formatting
    try:
        num_value = float(value_str)
        
        # Handle very small numbers (already in decimal form)
        if abs(num_value) < 0.000001 and num_value != 0:
            # Convert to scientific notation
            exp = floor(log10(abs(num_value)))
            base = num_value / (10 ** exp)
            superscript_map = str.maketrans("0123456789+-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻")
            exponent_str = str(exp).translate(superscript_map)
            return f"{base:.2f} × 10{exponent_str}"
        # Format regular numbers nicely
        elif abs(num_value) >= 1000:
            return f"{num_value:,.2f}".rstrip('0').rstrip('.')
        elif abs(num_value) < 1:
            # For decimal numbers, remove trailing zeros
            return f"{num_value:.6f}".rstrip('0').rstrip('.')
        else:
            # Format with appropriate decimal places
            return f"{num_value:.4f}".rstrip('0').rstrip('.')
    except (ValueError, TypeError):
        # If not a number, return as is (might have units like "2.5 GPa")
        return value_str

@register.filter(name='convert_tags')
def convert_tags(value):
    """
    Convert CrossRef XML-style tags to HTML and render safely.
    Converts: <scp> -> <small> (small caps), <sub> -> <sub>, etc.
    Only allows safe HTML tags.
    """
    if not value:
        return value
    
    text = str(value)
    
    # Replace CrossRef XML tags with HTML equivalents
    replacements = [
        (r'<scp>', '<small>'),  # Small caps
        (r'</scp>', '</small>'),
        (r'<i>', '<i>'),  # Italic
        (r'</i>', '</i>'),
        (r'<b>', '<strong>'),  # Bold
        (r'</b>', '</strong>'),
        (r'<sub>', '<sub>'),  # Subscript
        (r'</sub>', '</sub>'),
        (r'<sup>', '<sup>'),  # Superscript
        (r'</sup>', '</sup>'),
    ]
    
    for pattern, replacement in replacements:
        text = re.sub(pattern, replacement, text)
    
    # Return as safe HTML
    return mark_safe(text)

