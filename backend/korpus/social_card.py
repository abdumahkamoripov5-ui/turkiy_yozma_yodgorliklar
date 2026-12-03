"""Generic 1080×1080 SVG card for a word poll, for social-media drafts.

This is a neutral template, not the visual reference design (none was supplied).
Text is escaped, so poll content cannot inject markup into the SVG.
"""
import textwrap
from xml.sax.saxutils import escape

SIZE = 1080
MAX_OPTIONS = 4
LINE_HEIGHT = 44


def _lines(text, width, limit=None):
    wrapped = textwrap.wrap(text or '', width=width, break_long_words=True)
    return wrapped[:limit] if limit else wrapped


def render_poll_card(poll):
    """Return the SVG markup for a WordPoll and its options."""
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{SIZE}" height="{SIZE}" viewBox="0 0 {SIZE} {SIZE}">',
        '<rect width="100%" height="100%" fill="#f7f3ea"/>',
        '<rect x="60" y="60" width="960" height="960" fill="none" stroke="#8a6d3b" stroke-width="4"/>',
        '<text x="100" y="130" font-family="sans-serif" font-size="30" fill="#8a6d3b">TURKIY MEROS · SO‘ZNING ERTASI SIZ BILAN</text>',
    ]
    y = 200
    for line in _lines(poll.title, 26, limit=2):
        parts.append(f'<text x="100" y="{y}" font-family="serif" font-size="64" font-weight="bold" fill="#2b2118">{escape(line)}</text>')
        y += 76
    y += 20
    options = list(poll.options.all())[:MAX_OPTIONS]
    for index, option in enumerate(options, 1):
        parts.append(f'<text x="100" y="{y}" font-family="serif" font-size="46" font-weight="bold" fill="#2b2118">{index}. {escape(option.word)}</text>')
        y += LINE_HEIGHT
        for line in _lines(option.explanation, 58, limit=2):
            parts.append(f'<text x="140" y="{y}" font-family="sans-serif" font-size="28" fill="#4a3f33">{escape(line)}</text>')
            y += 36
        y += 24
    footer_y = SIZE - 110
    parts.append(f'<text x="100" y="{footer_y}" font-family="sans-serif" font-size="30" fill="#2b2118">Ovoz bering · {escape(poll.ends_at.strftime("%d.%m.%Y"))} gacha</text>')
    parts.append(f'<text x="100" y="{footer_y + 44}" font-family="sans-serif" font-size="26" fill="#8a6d3b">#TurkiyMeros #SozningErtasi</text>')
    parts.append('</svg>')
    return '\n'.join(parts)
