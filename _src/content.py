"""Brand constants, icon sprite and the laurel-wreath logo mark."""
import math

SITE = {
    'phones': [
        {'label': '(067) 781-18-81', 'tel': '+380677811881', 'who': 'Тетяна · Київстар'},
        {'label': '(093) 531-92-37', 'tel': '+380935319237', 'who': 'Тетяна · lifecell'},
        {'label': '(095) 763-06-66', 'tel': '+380957630666', 'who': 'Тетяна · Vodafone'},
    ],
    'instagram': 'https://www.instagram.com/mebel_gostiny_dvor/',
    'facebook': 'https://www.facebook.com/gostinyidvor/',
    'youtube_id': 'c35Kdv3FExI',
    'salons': [
        {
            'name': 'Салон у ТЦ «Шостий елемент»',
            'addr': 'м. Одеса, Овідіопольська дорога, 7',
            'place': 'ТЦ «Шостий елемент»',
            'map': 'https://www.google.com/maps/d/embed?mid=1EwKMUFxvFgOhOaaIcTziBYBnrU0',
            'route': 'https://www.google.com/maps/search/?api=1&query=%D0%9E%D0%B4%D0%B5%D1%81%D0%B0%2C+%D0%9E%D0%B2%D1%96%D0%B4%D1%96%D0%BE%D0%BF%D0%BE%D0%BB%D1%8C%D1%81%D1%8C%D0%BA%D0%B0+%D0%B4%D0%BE%D1%80%D0%BE%D0%B3%D0%B0%2C+7',
        },
        {
            'name': 'Салон у ТЦ «Мегадім»',
            'addr': 'м. Одеса, площа Толбухіна, 135',
            'place': 'ТЦ «Мегадім» (старий корпус), магазин М6',
            'map': 'https://www.google.com/maps/d/embed?mid=1iu9F6v0M63p3Ru_DkCPofSd8qoM',
            'route': 'https://www.google.com/maps/search/?api=1&query=%D0%9E%D0%B4%D0%B5%D1%81%D0%B0%2C+%D0%BF%D0%BB%D0%BE%D1%89%D0%B0+%D0%A2%D0%BE%D0%BB%D0%B1%D1%83%D1%85%D1%96%D0%BD%D0%B0%2C+135',
        },
    ],
}

# ------------------------------------------------------------ wreath mark ---
def _wreath_paths(cx=50, cy=50, r=36, n=12, leaf=7.2, width=2.9):
    """Two laurel branches forming a ring (open at the top), like the original logo."""
    parts = []
    for side in (-1, 1):
        # stem arc
        a0, a1 = math.radians(98), math.radians(262)
        pts = []
        for i in range(n):
            t = i / (n - 1)
            ang = a0 + (a1 - a0) * t  # 98°..262° (going through 180° = left)
            if side == 1:
                ang = math.pi - ang     # mirror to the right side
            x = cx + r * math.cos(ang)
            y = cy + r * math.sin(ang)
            pts.append((x, y, ang))
        # stem
        d = 'M{:.2f} {:.2f}'.format(pts[0][0], pts[0][1])
        for x, y, _ in pts[1:]:
            d += ' L{:.2f} {:.2f}'.format(x, y)
        parts.append(f'<path d="{d}" fill="none" stroke="currentColor" stroke-width="1.1" stroke-linecap="round"/>')
        for i, (x, y, ang) in enumerate(pts):
            scale = 0.72 + 0.28 * math.sin(math.pi * (i + 1) / (n + 1))
            L = leaf * scale
            # tangent direction (direction of growth: from bottom up)
            tang = ang + (math.pi / 2) * (1 if side == -1 else -1)
            for k in (-1, 1):  # outer / inner leaf
                rot = tang + k * math.radians(38) * (1 if side == -1 else -1)
                tipx = x + L * math.cos(rot)
                tipy = y + L * math.sin(rot)
                # leaf as a lens: two quadratic curves
                nx, ny = -math.sin(rot), math.cos(rot)
                mx, my = (x + tipx) / 2, (y + tipy) / 2
                w = width * scale
                d = ('M{:.2f} {:.2f} Q{:.2f} {:.2f} {:.2f} {:.2f} Q{:.2f} {:.2f} {:.2f} {:.2f}Z'
                     .format(x, y, mx + nx * w, my + ny * w, tipx, tipy, mx - nx * w, my - ny * w, x, y))
                parts.append(f'<path d="{d}" fill="currentColor"/>')
    return ''.join(parts)

_WREATH = _wreath_paths()

def wreath_svg(cls=''):
    return f'<svg class="{cls}" viewBox="0 0 100 100" aria-hidden="true" focusable="false">{_WREATH}</svg>'

def logo_svg(cls=''):
    return (f'<svg class="{cls}" viewBox="0 0 100 100" aria-hidden="true" focusable="false">{_WREATH}'
            '<text x="50" y="50" dy=".35em" text-anchor="middle" fill="currentColor" '
            'font-family="Cormorant, Cormorant Garamond, Georgia, serif" font-weight="600" font-size="46">G</text></svg>')

def favicon_svg():
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
            '<rect width="100" height="100" rx="22" fill="#2c1d15"/>'
            f'<g color="#cca05b" fill="#cca05b" stroke="#cca05b">{_wreath_paths(r=37)}</g>'
            '<text x="50" y="51" dy=".35em" text-anchor="middle" fill="#cca05b" stroke="none" '
            'font-family="Georgia, \'Times New Roman\', serif" font-weight="700" font-size="44">G</text></svg>')

# ------------------------------------------------------------- icon sprite ---
_S = 'fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"'
_ICONS = {
    'phone': f'<path {_S} d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/>',
    'arrow-right': f'<path {_S} d="M4 12h16M14 6l6 6-6 6"/>',
    'arrow-left': f'<path {_S} d="M20 12H4M10 6l-6 6 6 6"/>',
    'arrow-up': f'<path {_S} d="M12 20V4M6 10l6-6 6 6"/>',
    'chev-down': f'<path {_S} stroke-width="2" d="M6 9l6 6 6-6"/>',
    'search': f'<circle {_S} cx="11" cy="11" r="7"/><path {_S} d="M20 20l-3.6-3.6"/>',
    'heart': f'<path {_S} d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1-1.1a5.5 5.5 0 0 0-7.8 7.8l1 1.1L12 21l7.8-7.5 1-1.1a5.5 5.5 0 0 0 0-7.8z"/>',
    'menu': f'<path {_S} d="M4 7h16M4 12h16M4 17h10"/>',
    'close': f'<path {_S} d="M6 6l12 12M18 6L6 18"/>',
    'pin': f'<path {_S} d="M12 22s7-6.2 7-12a7 7 0 1 0-14 0c0 5.8 7 12 7 12z"/><circle {_S} cx="12" cy="10" r="2.6"/>',
    'truck': f'<path {_S} d="M2 6h12v10H2zM14 9h4.5l3.5 3.5V16h-8"/><circle {_S} cx="6" cy="18" r="2"/><circle {_S} cx="17.5" cy="18" r="2"/>',
    'tools': f'<path {_S} d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.8-3.8a6 6 0 0 1-7.9 7.9l-6.9 6.9a2.1 2.1 0 0 1-3-3l6.9-6.9a6 6 0 0 1 7.9-7.9z"/>',
    'wallet': f'<rect {_S} x="2" y="5" width="20" height="14" rx="2"/><path {_S} d="M2 10h20M6 15h4"/>',
    'user': f'<path {_S} d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle {_S} cx="12" cy="7" r="4"/>',
    'chat': f'<path {_S} d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/><path {_S} d="M8 9h8M8 13h5"/>',
    'check': f'<path {_S} stroke-width="2" d="M20 6L9 17l-5-5"/>',
    'instagram': f'<rect {_S} x="3" y="3" width="18" height="18" rx="5"/><circle {_S} cx="12" cy="12" r="4"/><circle cx="17.3" cy="6.7" r="1.1" fill="currentColor"/>',
    'facebook': f'<path {_S} d="M17 2h-3a5 5 0 0 0-5 5v3H6v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z"/>',
    'play': '<path fill="currentColor" d="M7 4.5v15l12.5-7.5z"/>',
    'zoom': f'<circle {_S} cx="11" cy="11" r="7"/><path {_S} d="M20 20l-3.6-3.6M11 8v6M8 11h6"/>',
    'grid': f'<rect {_S} x="3" y="3" width="7" height="7" rx="1"/><rect {_S} x="14" y="3" width="7" height="7" rx="1"/><rect {_S} x="3" y="14" width="7" height="7" rx="1"/><rect {_S} x="14" y="14" width="7" height="7" rx="1"/>',
    'sofa': f'<path {_S} d="M4 11V8a3 3 0 0 1 3-3h10a3 3 0 0 1 3 3v3"/><path {_S} d="M2 13a2 2 0 0 1 4 0v2h12v-2a2 2 0 0 1 4 0v5H2zM5 18v2M19 18v2"/>',
    'award': f'<circle {_S} cx="12" cy="9" r="6"/><path {_S} d="M8.2 13.6L7 22l5-3 5 3-1.2-8.4"/>',
    'layers': f'<path {_S} d="M12 2l10 5-10 5L2 7zM2 17l10 5 10-5M2 12l10 5 10-5"/>',
    'tag': f'<path {_S} d="M20.6 13.4l-7.2 7.2a2 2 0 0 1-2.8 0L2 12V2h10l8.6 8.6a2 2 0 0 1 0 2.8z"/><circle cx="7" cy="7" r="1.5" fill="currentColor"/>',
    'box': f'<path {_S} d="M21 8l-9-5-9 5v8l9 5 9-5zM3 8l9 5 9-5M12 13v8"/>',
    'route': f'<path {_S} d="M3 11l19-9-9 19-2-8z"/>',
    'store': f'<path {_S} d="M3 9l1.6-5h14.8L21 9M4 9v11h16V9M9 20v-6h6v6M3 9h18"/>',
    'percent': f'<path {_S} d="M19 5L5 19"/><circle {_S} cx="6.5" cy="6.5" r="2.5"/><circle {_S} cx="17.5" cy="17.5" r="2.5"/>',
    'sliders': f'<path {_S} d="M4 6h9M17 6h3M4 12h3M11 12h9M4 18h11M19 18h1"/><circle {_S} cx="15" cy="6" r="2"/><circle {_S} cx="9" cy="12" r="2"/><circle {_S} cx="17" cy="18" r="2"/>',
    'send': f'<path {_S} d="M22 2L11 13M22 2l-7 20-4-9-9-4z"/>',
    'star': f'<path {_S} d="M12 3l2.8 5.7 6.2.9-4.5 4.4 1.1 6.2L12 17.3 6.4 20.2l1.1-6.2L3 9.6l6.2-.9z"/>',
    'trash': f'<path {_S} d="M3 6h18M8 6V4h8v2M6 6l1 14h10l1-14"/>',
}
ICONS = ('<svg xmlns="http://www.w3.org/2000/svg" style="position:absolute;width:0;height:0;overflow:hidden" aria-hidden="true">'
         + ''.join(f'<symbol id="i-{k}" viewBox="0 0 24 24">{v}</symbol>' for k, v in _ICONS.items()) + '</svg>')
