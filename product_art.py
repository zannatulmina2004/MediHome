"""
Generates clean, consistent product artwork (SVG) for every medicine, so the shop never
shows blank 'pill icon' placeholders. Used automatically by app.py at start-up and can
also be run by hand:  python product_art.py
"""
import os
import re
from xml.sax.saxutils import escape

ART_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'images', 'products')

CATEGORY_COLORS = {
    'pain relief': '#ef4444', 'antibiotics': '#2563eb', 'vitamins': '#f59e0b', 'supplements': '#8b5cf6',
    'digestive': '#10b981', 'allergy': '#06b6d4', 'cardiovascular': '#e11d48', 'diabetes': '#0ea5e9',
    'dermatology': '#ec4899', 'respiratory': '#14b8a6', 'eye care': '#6366f1', 'herbal': '#65a30d',
    'hygiene': '#0891b2', 'medical devices': '#475569', 'health care': '#7c3aed', 'diagnostics': '#db2777',
    'men health': '#1d4ed8', 'antiviral': '#9333ea', 'hydration': '#0d9488', 'endocrine': '#b45309',
    'weight management': '#ea580c', 'anti-inflammatory': '#dc2626',
}


def slugify(name):
    return re.sub(r'[^a-z0-9]+', '-', (name or '').lower()).strip('-') or 'product'


def infer_form(name, category):
    n, c = (name or '').lower(), (category or '').lower()
    has = lambda *words: any(w in n for w in words)
    if has('strip', 'lancet', 'batter', 'spacer', 'kit', 'pillow', 'brace', 'belt', 'stick', 'wheelchair', 'crutch',
           'glove', 'mask', 'shield', 'gown', 'cotton', 'bandage', 'swab', 'wipes', 'patch', 'compress', 'tea',
           'cuff', 'first aid'):
        return 'Pack'
    if has('stethoscope', 'otoscope', 'nebulizer', 'oximeter', 'thermometer', 'glucometer', 'monitor'):
        return 'Device'
    if has('eye drop', 'drops', 'tears', 'lens solution'):
        return 'Drops'
    if has('inhaler', 'nasal spray'):
        return 'Inhaler'
    if has('sachet', 'ors ', 'oral rehydration') or n.startswith('ors'):
        return 'Sachet'
    if has('cream', 'gel', 'ointment', 'balm', 'lotion', 'sunscreen', 'spf'):
        return 'Cream'
    if has('syrup', 'liquid', 'juice', 'solution', 'wash', 'sanitizer', 'spray', 'honey', 'disinfectant', 'oil') and not has('capsule'):
        if has('oil') and c in ('supplements', 'vitamins'):
            return 'Jar'
        return 'Syrup'
    if has('capsule') and c in ('herbal', 'supplements'):
        return 'Jar'
    if has('capsule'):
        return 'Capsule'
    return 'Tablet'


def _strength(name):
    m = re.search(r'(\d+(?:\.\d+)?\s?(?:mg|mcg|g|ml|iu|pcs|%))', name or '', re.I)
    return m.group(1).replace(' ', '') if m else ''


def _wrap(text, limit):
    words, lines, cur = text.split(), [], ''
    for w in words:
        if len((cur + ' ' + w).strip()) <= limit:
            cur = (cur + ' ' + w).strip()
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines[:3] or [text[:limit]]


def _label(name, cx, y, width_chars, size, fill='#0f172a', weight=800, maxw=150):
    base = re.sub(r'\s*\d+(?:\.\d+)?\s?(?:mg|mcg|g|ml|iu|pcs|%)\b', '', name, flags=re.I).strip() or name
    lines = _wrap(base, width_chars)
    longest = max(len(l) for l in lines)
    size = int(min(size, maxw / (longest * 0.62)))
    out = ''
    for i, line in enumerate(lines):
        out += (f'<text x="{cx}" y="{y + i * (size + 4)}" text-anchor="middle" font-family="Poppins,Segoe UI,Arial,sans-serif" '
                f'font-size="{size}" font-weight="{weight}" fill="{fill}">{escape(line)}</text>')
    return out, len(lines)


def _shade(hex_color, factor):
    hex_color = hex_color.lstrip('#')
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (0, 2, 4))
    f = lambda v: max(0, min(255, int(v * factor if factor < 1 else v + (255 - v) * (factor - 1))))
    return '#%02x%02x%02x' % (f(r), f(g), f(b))


def _frame(color, body):
    dark, light = _shade(color, 0.78), _shade(color, 1.82)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="400" height="400">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{_shade(color, 1.93)}"/><stop offset="1" stop-color="{_shade(color, 1.8)}"/></linearGradient>
<linearGradient id="cc" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{color}"/><stop offset="1" stop-color="{dark}"/></linearGradient>
<linearGradient id="wh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#e8edf3"/></linearGradient>
<linearGradient id="gl" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffffff" stop-opacity=".75"/><stop offset=".5" stop-color="#ffffff" stop-opacity=".05"/><stop offset="1" stop-color="#000000" stop-opacity=".08"/></linearGradient>
<filter id="sh" x="-30%" y="-30%" width="160%" height="170%"><feGaussianBlur stdDeviation="9"/></filter>
</defs>
<rect width="400" height="400" fill="url(#bg)"/>
<circle cx="340" cy="60" r="110" fill="{light}" opacity=".55"/><circle cx="40" cy="360" r="90" fill="{light}" opacity=".45"/>
<ellipse cx="200" cy="350" rx="120" ry="14" fill="#0f172a" opacity=".22" filter="url(#sh)"/>
{body}
</svg>'''


def _cross(cx, cy, r, fill='#fff'):
    w = r * .36
    return (f'<rect x="{cx - w}" y="{cy - r}" width="{w * 2}" height="{r * 2}" rx="{w * .6}" fill="{fill}"/>'
            f'<rect x="{cx - r}" y="{cy - w}" width="{r * 2}" height="{w * 2}" rx="{w * .6}" fill="{fill}"/>')


def _brand_strip(x, y, w):
    return (f'<text x="{x + w / 2}" y="{y}" text-anchor="middle" font-family="Poppins,Segoe UI,Arial,sans-serif" font-size="11" '
            f'font-weight="700" letter-spacing="2" fill="#ffffff" opacity=".92">MEDIHOME</text>')


def _box(color, name, sub):
    lab, n = _label(name, 205, 214, 11, 26 if len(name) < 15 else 22, maxw=160)
    return f'''
<polygon points="300,120 338,100 338,300 300,326" fill="{_shade(color, .7)}"/>
<polygon points="110,120 148,100 338,100 300,120" fill="{_shade(color, 1.35)}"/>
<rect x="110" y="120" width="190" height="206" rx="6" fill="url(#wh)"/>
<rect x="110" y="120" width="190" height="52" rx="6" fill="url(#cc)"/><rect x="110" y="160" width="190" height="12" fill="url(#cc)"/>
{_brand_strip(110, 152, 190)}
{_cross(268, 142, 9)}
{lab}
<text x="205" y="{214 + n * 30 + 6}" text-anchor="middle" font-family="Poppins,Segoe UI,Arial,sans-serif" font-size="17" font-weight="700" fill="{color}">{escape(sub)}</text>
<rect x="132" y="296" width="146" height="5" rx="2.5" fill="{color}" opacity=".35"/>
<rect x="110" y="120" width="190" height="206" rx="6" fill="url(#gl)"/>
<g transform="translate(250 272) rotate(-14)"><rect width="118" height="46" rx="8" fill="#e9eef5" stroke="#cfd8e3"/>
{''.join(f'<ellipse cx="{18 + i * 27}" cy="23" rx="10" ry="14" fill="{_shade(color, 1.3)}" stroke="{color}" stroke-width="1.5"/>' for i in range(4))}</g>'''


def _bottle(color, name, sub):
    lab, n = _label(name, 200, 232, 9, 22, maxw=100)
    return f'''
<rect x="176" y="62" width="48" height="36" rx="6" fill="url(#cc)"/><rect x="170" y="94" width="60" height="14" rx="4" fill="{_shade(color, .7)}"/>
<path d="M178 108 h44 v26 c0 12 38 22 38 56 v122 c0 12 -8 20 -20 20 h-80 c-12 0 -20 -8 -20 -20 v-122 c0 -34 38 -44 38 -56z" fill="{_shade(color, 1.75)}" stroke="{_shade(color, 1.35)}" stroke-width="2"/>
<path d="M140 232 v82 c0 12 8 20 20 20 h80 c12 0 20 -8 20 -20 v-82z" fill="{color}" opacity=".88"/>
<rect x="144" y="190" width="112" height="112" rx="10" fill="#fff"/>
<rect x="144" y="190" width="112" height="26" rx="10" fill="url(#cc)"/><rect x="144" y="206" width="112" height="10" fill="url(#cc)"/>
{_brand_strip(144, 208, 112)}
{lab}
<text x="200" y="{232 + n * 28 + 8}" text-anchor="middle" font-family="Poppins,Segoe UI,Arial,sans-serif" font-size="15" font-weight="700" fill="{color}">{escape(sub)}</text>
<path d="M150 150 c-6 30 -6 120 0 160" stroke="#fff" stroke-width="8" stroke-linecap="round" opacity=".5" fill="none"/>'''


def _jar(color, name, sub):
    lab, n = _label(name, 200, 226, 11, 24, maxw=150)
    return f'''
<rect x="124" y="82" width="152" height="52" rx="12" fill="url(#cc)"/>
{''.join(f'<rect x="{134 + i * 14}" y="88" width="5" height="40" rx="2.5" fill="#fff" opacity=".25"/>' for i in range(10))}
<rect x="116" y="130" width="168" height="196" rx="30" fill="#ffffff" stroke="{_shade(color, 1.4)}" stroke-width="3"/>
<rect x="116" y="130" width="168" height="196" rx="30" fill="url(#gl)"/>
<rect x="116" y="176" width="168" height="108" fill="#fff"/><rect x="116" y="176" width="168" height="26" fill="url(#cc)"/>
{_brand_strip(116, 194, 168)}{lab}
<text x="200" y="{226 + n * 28 + 10}" text-anchor="middle" font-family="Poppins,Segoe UI,Arial,sans-serif" font-size="15" font-weight="700" fill="{color}">{escape(sub)}</text>
{_cross(200, 304, 9, color)}'''


def _tube(color, name, sub):
    lab, n = _label(name, 200, 180, 10, 20, maxw=84)
    return f'''
<rect x="150" y="300" width="100" height="40" rx="10" fill="{_shade(color, .72)}"/><rect x="164" y="334" width="72" height="8" rx="3" fill="{_shade(color, .55)}"/>
<path d="M146 300 L154 92 h92 L254 300z" fill="url(#wh)" stroke="#d3dbe6"/>
<path d="M154 92 h92 l2 -26 h-96z" fill="{_shade(color, .72)}"/>
<path d="M146 300 L150 204 h100 L254 300z" fill="url(#cc)"/>
<rect x="152" y="120" width="96" height="26" fill="url(#cc)" opacity=".95"/>
{_brand_strip(152, 138, 96)}{lab}
<text x="200" y="236" text-anchor="middle" font-family="Poppins,Segoe UI,Arial,sans-serif" font-size="15" font-weight="700" fill="#fff">{escape(sub)}</text>
{_cross(200, 262, 9)}<rect x="164" y="100" width="6" height="190" rx="3" fill="#fff" opacity=".5"/>'''


def _inhaler(color, name, sub):
    lab, n = _label(name, 196, 168, 9, 20, maxw=80)
    return f'''
<rect x="116" y="248" width="150" height="76" rx="16" fill="url(#cc)"/><rect x="116" y="304" width="150" height="20" rx="10" fill="{_shade(color, .68)}"/>
<rect x="150" y="68" width="92" height="196" rx="18" fill="url(#wh)" stroke="#d3dbe6" stroke-width="2"/>
<rect x="150" y="68" width="92" height="42" rx="18" fill="url(#cc)"/><rect x="150" y="96" width="92" height="14" fill="url(#cc)"/>
{_brand_strip(150, 94, 92)}{lab}
<text x="196" y="{170 + n * 24 + 6}" text-anchor="middle" font-family="Poppins,Segoe UI,Arial,sans-serif" font-size="14" font-weight="700" fill="{color}">{escape(sub)}</text>
<rect x="168" y="266" width="56" height="56" rx="12" fill="#fff" opacity=".35"/>{_cross(196, 294, 12)}
<rect x="150" y="68" width="92" height="196" rx="18" fill="url(#gl)"/>'''


def _drops(color, name, sub):
    lab, n = _label(name, 200, 240, 9, 20, maxw=88)
    return f'''
<path d="M188 52 h24 l6 54 h-36z" fill="#e6edf5" stroke="#cfd8e3"/><rect x="176" y="100" width="48" height="40" rx="8" fill="url(#cc)"/>
<rect x="150" y="136" width="100" height="190" rx="26" fill="{_shade(color, 1.8)}" stroke="{_shade(color, 1.3)}" stroke-width="2"/>
<rect x="150" y="196" width="100" height="100" fill="#fff"/><rect x="150" y="196" width="100" height="24" fill="url(#cc)"/>
{_brand_strip(150, 213, 100)}{lab}
<text x="200" y="{232 + n * 24 + 8}" text-anchor="middle" font-family="Poppins,Segoe UI,Arial,sans-serif" font-size="14" font-weight="700" fill="{color}">{escape(sub)}</text>
<rect x="150" y="296" width="100" height="30" rx="14" fill="{color}" opacity=".85"/>
<path d="M164 150 c-4 40 -4 100 0 140" stroke="#fff" stroke-width="7" stroke-linecap="round" opacity=".55" fill="none"/>'''


def _sachet(color, name, sub):
    lab, n = _label(name, 200, 204, 11, 24)
    teeth = lambda y: ''.join(f'<rect x="{112 + i * 11}" y="{y}" width="6" height="8" fill="#e5ebf3"/>' for i in range(16))
    return f'''
<g transform="rotate(-8 200 200)"><rect x="110" y="86" width="180" height="238" rx="8" fill="url(#wh)" stroke="#d3dbe6" stroke-width="2"/>
{teeth(88)}{teeth(314)}
<rect x="110" y="124" width="180" height="46" fill="url(#cc)"/>{_brand_strip(110, 153, 180)}{lab}
<text x="200" y="{204 + n * 28 + 12}" text-anchor="middle" font-family="Poppins,Segoe UI,Arial,sans-serif" font-size="16" font-weight="700" fill="{color}">{escape(sub or 'Single dose')}</text>
{_cross(200, 288, 14, color)}</g>'''


def _device(color, name, sub):
    lab, n = _label(name, 200, 282, 14, 19, maxw=160)
    return f'''
<rect x="104" y="92" width="192" height="224" rx="34" fill="url(#cc)"/>
<rect x="104" y="92" width="192" height="224" rx="34" fill="url(#gl)"/>
<rect x="126" y="116" width="148" height="92" rx="16" fill="#0f172a"/>
<text x="200" y="176" text-anchor="middle" font-family="Poppins,Segoe UI,Arial,sans-serif" font-size="44" font-weight="800" fill="#5eead4">98.6</text>
<path d="M138 196 h26 l8 -16 l12 28 l10 -20 h60" stroke="#f87171" stroke-width="3" fill="none" opacity=".0"/>
<circle cx="200" cy="244" r="17" fill="#fff" opacity=".92"/>{_cross(200, 244, 8, color)}
{lab}
<text x="200" y="{290 + n * 23 + 4}" text-anchor="middle" font-family="Poppins,Segoe UI,Arial,sans-serif" font-size="13" font-weight="600" fill="#fff" opacity=".85">{escape(sub or 'MediHome care')}</text>'''


def _pack(color, name, sub):
    lab, n = _label(name, 200, 216, 12, 24, maxw=180)
    return f'''
<rect x="92" y="108" width="216" height="206" rx="22" fill="url(#wh)" stroke="#d3dbe6" stroke-width="2"/>
<rect x="92" y="108" width="216" height="52" rx="22" fill="url(#cc)"/><rect x="92" y="140" width="216" height="20" fill="url(#cc)"/>
{_brand_strip(92, 140, 216)}
<circle cx="200" cy="96" r="0" fill="none"/>
<circle cx="252" cy="206" r="0"/>
{lab}
<text x="200" y="{216 + n * 28 + 8}" text-anchor="middle" font-family="Poppins,Segoe UI,Arial,sans-serif" font-size="15" font-weight="700" fill="{color}">{escape(sub or 'Medical supplies')}</text>
{_cross(272, 134, 9)}
<rect x="92" y="108" width="216" height="206" rx="22" fill="url(#gl)"/>'''


FORM_DRAW = {'Tablet': _box, 'Capsule': _box, 'Syrup': _bottle, 'Jar': _jar, 'Cream': _tube, 'Inhaler': _inhaler,
             'Drops': _drops, 'Sachet': _sachet, 'Device': _device, 'Pack': _pack}


def render_svg(name, category, form=None):
    color = CATEGORY_COLORS.get((category or '').strip().lower(), '#0f766e')
    form = form if form in FORM_DRAW else infer_form(name, category)
    sub = _strength(name)
    if not sub and form in ('Tablet', 'Capsule'):
        sub = 'Tablets' if form == 'Tablet' else 'Capsules'
    return _frame(color, FORM_DRAW[form](color, name, sub))


def ensure_art(name, category, form=None):
    """Write (or reuse) the SVG for a medicine and return its site path."""
    os.makedirs(ART_DIR, exist_ok=True)
    slug = slugify(name)
    path = os.path.join(ART_DIR, slug + '.svg')
    if not os.path.exists(path):
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(render_svg(name, category, form))
    return f'/static/images/products/{slug}.svg'


if __name__ == '__main__':
    import mysql.connector
    conn = mysql.connector.connect(host=os.getenv('DB_HOST', 'localhost'), user=os.getenv('DB_USER', 'root'),
                                   password=os.getenv('DB_PASSWORD', ''), database=os.getenv('DB_NAME', 'medihome2'))
    cur = conn.cursor()
    cur.execute('SELECT name, category FROM medicines')
    for n, c in cur.fetchall():
        p = os.path.join(ART_DIR, slugify(n) + '.svg')
        if os.path.exists(p):
            os.remove(p)
        ensure_art(n, c)
    print('Product art regenerated.')
