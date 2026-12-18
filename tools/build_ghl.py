#!/usr/bin/env python3
"""Build the HighLevel (LeadConnector) paste-in version of index.html.

Writes three files to ghl/:
  1-header-tracking-code.html  -> page Settings > Tracking Code > Header
  2-custom-code-top.html       -> Custom JS/HTML element in the top section
  3-custom-code-bottom.html    -> Custom JS/HTML element in the bottom section

Every CSS rule is scoped under .fsg so the page's styles can't change
HighLevel's own elements (above all the native Form element placed
between the two code blocks). Run again after every edit to index.html:

    python3 tools/build_ghl.py
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'index.html')
OUT = os.path.join(ROOT, 'ghl')
# Where HighLevel loads photos, videos and the logo from: the GitHub Pages copy of this repo.
ASSET_BASE = 'https://joshquiambao.github.io/5th-street-gym-fsc/'


def split_rules(css):
    """Split CSS into top-level (prelude, body) pairs, honoring nested braces."""
    out, i, n = [], 0, len(css)
    while i < n:
        j = css.find('{', i)
        if j < 0:
            break
        prelude = css[i:j].strip()
        depth, k = 1, j + 1
        while k < n and depth:
            if css[k] == '{':
                depth += 1
            elif css[k] == '}':
                depth -= 1
            k += 1
        out.append((prelude, css[j + 1:k - 1]))
        i = k
    return out


def split_selectors(sel):
    parts, depth, cur = [], 0, ''
    for ch in sel:
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
        if ch == ',' and depth == 0:
            parts.append(cur.strip())
            cur = ''
        else:
            cur += ch
    parts.append(cur.strip())
    return [p for p in parts if p]


def scope_selector(s):
    if s.startswith(':root') or s == 'html':
        return [s]
    if s.startswith('html:not(.js)'):
        return ['html:not(.js) .fsg' + s[len('html:not(.js)'):]]
    if s == 'body':
        return ['.fsg']
    if s == 'body::after':
        return ['.fsg-a::after']
    if s == '*':
        return ['.fsg', '.fsg *']
    return ['.fsg ' + s]


def scope_css(css):
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    out = []
    for prelude, body in split_rules(css):
        if prelude.startswith('@keyframes'):
            out.append(prelude + '{' + body + '}')
        elif prelude.startswith('@'):
            out.append(prelude + '{' + scope_css(body) + '}')
        else:
            sels = [x for s in split_selectors(prelude) for x in scope_selector(s)]
            out.append(','.join(sels) + '{' + body.strip() + '}')
    return '\n'.join(out)


def between(text, start, end):
    a = text.index(start) + len(start)
    return text[a:text.index(end, a)]


def ascii_only(doc):
    """Escape every non-ASCII character, so the files show correctly whatever
    character encoding HighLevel serves them with."""
    def esc(text, kind):
        def rep(m):
            cp = ord(m.group(0))
            if kind == 'script':
                return ''.join('\\u%04x' % u for u in
                               ([cp] if cp < 0x10000 else
                                [0xD800 + ((cp - 0x10000) >> 10), 0xDC00 + ((cp - 0x10000) & 0x3FF)]))
            if kind == 'style':
                return '\\%x ' % cp
            return '&#x%x;' % cp
        return re.sub(r'[^\x00-\x7f]', rep, text)
    out, pos = [], 0
    for m in re.finditer(r'(<(script|style)\b[^>]*>)(.*?)(</\2>)', doc, flags=re.S):
        out.append(esc(doc[pos:m.start()], 'html'))
        out.append(m.group(1) + esc(m.group(3), m.group(2)) + m.group(4))
        pos = m.end()
    out.append(esc(doc[pos:], 'html'))
    return ''.join(out)


def check_balance(name, html):
    """Fail the build if a block's tags don't nest: inside HighLevel a stray
    closing tag ends the .fsg wrapper and the rest of the page loses its styles."""
    from html.parser import HTMLParser
    void = {'img', 'br', 'meta', 'link', 'input', 'source', 'hr', 'use', 'path', 'circle', 'rect',
            'feflood', 'fecomposite', 'femorphology', 'femergenode', 'wbr', 'col', 'area', 'base', 'embed', 'param', 'track'}
    problems = []

    class P(HTMLParser):
        def __init__(self):
            super().__init__()
            self.stack = []

        def handle_starttag(self, tag, attrs):
            if tag not in void:
                self.stack.append((tag, self.getpos()))

        def handle_endtag(self, tag):
            if tag in void:
                return
            if not self.stack or self.stack[-1][0] != tag:
                problems.append('%s: </%s> at line %d does not match %s' % (
                    name, tag, self.getpos()[0], self.stack[-1] if self.stack else 'nothing open'))
                for i in range(len(self.stack) - 1, -1, -1):
                    if self.stack[i][0] == tag:
                        del self.stack[i:]
                        break
            else:
                self.stack.pop()

    p = P()
    p.feed(re.sub(r'<(script|style)\b.*?</\1>', '', html, flags=re.S))
    if p.stack:
        problems.append('%s: left open %s' % (name, p.stack[:3]))
    if problems:
        raise SystemExit('Unbalanced HTML, fix index.html:\n  ' + '\n  '.join(problems))


# Main-site version (5thstreetfightsports.com home page): same page without the
# New Year's offer, with the regular MMA form. Each pair must match index.html exactly
# once, so a wording change in index.html fails the build instead of leaving the offer in.
MAIN_FORM = 'FlB6edpBMUdfImh0h73k'
MAIN_FORM_NAME = 'mma Marketing Form - Claim Offer'
MAIN_SITE = [
    ('<title>5th Street Fightsports | Miami Beach Boxing, Muay Thai & BJJ | First Month Free</title>',
     '<title>5th Street Fightsports | Miami Beach Boxing, Muay Thai & BJJ</title>'),
    (" New Year's special: your first month free.\">", '">'),
    ('<a class="ribbon mono" href="#join" aria-label="New Year\'s special: first month free. Claim it.">',
     '<a class="ribbon mono" href="#join" aria-label="Boxing, Muay Thai, BJJ and kids. Start training.">'),
    ('<span>New Year&rsquo;s special: first month free</span>',
     '<span>Boxing &middot; Muay Thai &middot; BJJ &middot; Kids</span>'),
    (r"""t=('New Year\u2019s special: first month free|'+(CONFIG.freeGear?'Free gloves or rashguard when you join|':'')+'Boxing \u00b7 Muay Thai \u00b7 BJJ \u00b7 Kids|Tap to claim your spot \u2192')""",
     r"""t=('Boxing \u00b7 Muay Thai \u00b7 BJJ \u00b7 Kids|615 5th Street, Miami Beach|Free parking|Tap to start training \u2192')"""),
    ('<b>Your first month is free</b> when you sign up<span class="gear">, plus gloves or a rashguard</span>.',
     '<b>Come train with us.</b>'),
    ('<a class="btn red" href="#join">Book your free month →</a>',
     '<a class="btn red" href="#join">Start training →</a>'),
    ('<div class="mono">New Year\'s special · Admit one</div>',
     '<div class="mono">5th Street Fightsports · Admit one</div>'),
    ('<h3>First month<br>on the house</h3>', '<h3>Every class<br>on the schedule</h3>'),
    ('<p>Sign up and train every class on the schedule for 30 days<span class="gear">, then take home free gloves or a rashguard</span>.</p>',
     "<p>Boxing, Muay Thai and BJJ under one roof. Fill out the form and we'll set up your first class.</p>"),
    ('<a class="t-stub" href="#join">Claim<span class="t-long">&nbsp;your free month</span> →</a>',
     '<a class="t-stub" href="#join">Join<span class="t-long">&nbsp;the team</span> →</a>'),
    ('<h3>Ring in the new year.<br><span>First month free.</span></h3>',
     '<h3>Your corner<br><span>is waiting.</span></h3>'),
    ('<a class="btn" href="#join">Claim your spot →</a>', '<a class="btn" href="#join">Start training →</a>'),
    ("<h3>Don't take their word for it.<br><span>Take a month.</span></h3>",
     "<h3>Don't take their word for it.<br><span>Come train.</span></h3>"),
    ('<li>Your first month is free</li>', '<li>Every class starts with technique, at your level</li>'),
    ('<li class="gear">Free gloves or a rashguard</li>', '<li>Free parking at 615 5th Street</li>'),
    ('<a class="btn red" href="#join">Claim your free month →</a>',
     '<a class="btn red" href="#join">Start training →</a>'),
    ('<div class="eyebrow mono">New Year\'s special</div>', '<div class="eyebrow mono">Join the team</div>'),
    ('<p class="fine">Boxing, Muay Thai, BJJ or all of it. Card required to hold your spot. Charged on day 31 at <span data-price>the normal monthly rate</span>. Two-month minimum, then cancel with 7 days\' notice, no fee.</p>',
     '<p class="fine">Boxing, Muay Thai, BJJ or all of it.</p>'),
    ('<li><span>Show up and train all month<span class="gear">, then pick up your free gloves or rashguard</span>.</span></li>',
     '<li><span>Show up and train.</span></li>'),
    ('<li><a href="#join">Claim your free month</a></li>', '<li><a href="#join">Join the team</a></li>'),
    ('freeGear: true,', 'freeGear: false,'),
    (".join::before{content:'FREE';", ".join::before{content:'TRAIN';"),
    ("<!-- ===== New Year's offer ribbon ===== -->", '<!-- ===== ribbon ===== -->'),
]


def main_site(html):
    for old, new in MAIN_SITE:
        n = html.count(old)
        assert n == 1, f'main site: expected 1 match, found {n}: {old[:70]}'
        html = html.replace(old, new)
    html = html.replace('8NPgfNcaTdnDwSi3QoH7', MAIN_FORM).replace('New Years Special', MAIN_FORM_NAME)
    for word in ('New Year', 'first month', 'free month', 'Month Free'):
        assert word.lower() not in html.lower(), f'main site still mentions: {word}'
    return html


def main():
    html = open(SRC, encoding='utf-8').read()
    main_html = main_site(html)
    # preview copy for GitHub Pages: /main.html
    with open(os.path.join(ROOT, 'main.html'), 'w', encoding='utf-8') as f:
        f.write(main_html)
    main_block = build(main_html, 'MAIN SITE (5thstreetfightsports.com home page, MMA form)')
    check_balance('main site', main_block)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'main-site-all-in-one.html'), 'w', encoding='utf-8') as f:
        f.write(ascii_only(main_block))
    print(f'main-site-all-in-one.html: {len(main_block.encode()) // 1024} KB')
    build(html, None)


def build(html, label):

    css = between(html, '<style>', '</style>')
    fonts = re.search(r'<link href="https://fonts\.googleapis\.com/css2[^>]+>', html).group(0)
    body = between(html, '<body>', '</body>')

    whole = body.replace('src="logo.png"', 'src="' + ASSET_BASE + 'logo.png"')
    whole = whole.replace('src="media/', 'src="' + ASSET_BASE + 'media/')
    whole = whole.replace("assetBase: ''", "assetBase: '" + ASSET_BASE + "'", 1)
    whole = re.sub(r'<!-- GHL:FORM-(START|END)[^>]*-->', '', whole)

    top, bottom = body.split('</main>', 1)
    top = re.sub(r'\s*<!-- GHL:FORM-START.*?<!-- GHL:FORM-END -->', '', top, flags=re.S)
    top = top.replace('class="pad join"', 'class="pad join ghl"', 1)
    top = top.replace('src="logo.png"', 'src="' + ASSET_BASE + 'logo.png"')
    bottom = bottom.replace('src="logo.png"', 'src="' + ASSET_BASE + 'logo.png"')
    top = top.replace('src="media/', 'src="' + ASSET_BASE + 'media/')
    bottom = bottom.replace('src="media/', 'src="' + ASSET_BASE + 'media/')
    assert "assetBase: ''" in bottom, 'CONFIG.assetBase not found in index.html'
    bottom = bottom.replace("assetBase: ''", "assetBase: '" + ASSET_BASE + "'", 1)

    extra = (
        '/* full-width inside HighLevel containers */\n'
        '.fsg{width:100vw;position:relative;left:calc(50% - 50vw);text-align:left}\n'
        'body{overflow-x:hidden}\n'
        'html,body{background:#121110}\n'
    )
    head = (
        '<!-- 5th Street Gym redesign: paste into the page Settings > Tracking Code > Header. '
        'Generated from index.html by tools/build_ghl.py; edit index.html, not this file. -->\n'
        '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
        + fonts + '\n<style>\n' + extra + scope_css(css) + '\n</style>\n'
        "<script>document.documentElement.classList.add('js')</script>\n"
    )
    block_top = (
        '<!-- 5th Street Gym redesign, TOP block: Custom JS/HTML element in the first section. -->\n'
        '<div class="fsg fsg-a">' + top + '</main>\n</div>\n'
    )
    block_bottom = (
        '<!-- 5th Street Gym redesign, BOTTOM block: Custom JS/HTML element in the section after the Form. -->\n'
        '<div class="fsg">' + bottom + '</div>\n'
    )

    # HighLevel wraps the block in a section, row, column and element, each with
    # top/bottom padding: a white strip above the page shows behind the see-through
    # header. Remove only the vertical spacing so the horizontal centring still holds.
    unpad = ('<script>(function(){var f=document.querySelector(".fsg");if(!f)return;'
             'function z(e,k,v){e.style.setProperty(k,v,"important")}'
             'function fix(){for(var p=f.parentElement;p&&p!==document.body;p=p.parentElement){'
             '["padding-top","padding-bottom","margin-top","margin-bottom","min-height"].forEach(function(k){z(p,k,"0")});'
             'z(p,"background","transparent")}'
             # anything HighLevel still puts above the block (spacers, empty sections): pull the page up over it
             'z(f,"margin-top","0");var y=f.getBoundingClientRect().top+scrollY;if(y>1)z(f,"margin-top",(-y)+"px")}'
             'fix();addEventListener("load",fix);addEventListener("resize",fix);setTimeout(fix,400);setTimeout(fix,1500)'
             '})()</script>\n')
    whole = whole + unpad

    if label:
        return ('<!-- 5th Street Gym redesign, ' + label + ': paste this whole file into ONE Custom JS/HTML element. '
                'Generated from index.html by tools/build_ghl.py. -->\n'
                + head.split('-->', 1)[1].lstrip()
                + '<div class="fsg fsg-a">' + whole + '</div>\n')

    block_all = (
        '<!-- 5th Street Gym redesign, ALL-IN-ONE: paste this whole file into ONE Custom JS/HTML element. '
        'Includes the New Years Special form. Generated from index.html by tools/build_ghl.py. -->\n'
        + head.split('-->', 1)[1].lstrip()
        + '<div class="fsg fsg-a">' + whole + '</div>\n'
    )

    check_balance('all-in-one', block_all)
    check_balance('top block', block_top)
    check_balance('bottom block', block_bottom)
    os.makedirs(OUT, exist_ok=True)
    for name, data in [('0-all-in-one.html', block_all),
                       ('1-header-tracking-code.html', head),
                       ('2-custom-code-top.html', block_top),
                       ('3-custom-code-bottom.html', block_bottom)]:
        with open(os.path.join(OUT, name), 'w', encoding='utf-8') as f:
            f.write(ascii_only(data))
        print(f'{name}: {len(data.encode()) // 1024} KB')


if __name__ == '__main__':
    main()
