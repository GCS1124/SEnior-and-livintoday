#!/usr/bin/env python3
"""Build the free "Download Sample PDF" previews for the books and planners.

Each sample = a branded preview cover + 5 genuine pages from the book + an "order the complete
edition" page. Pages come ONLY from the watermarked preview images that the site's flipbooks
already publish (public/images/planners/...), so a sample never reveals more of a book than the
online preview does, and no full original PDF is ever used or exposed.

Run from the repo root (needs: pip install reportlab pillow fonttools brotli):
    python3 scripts/build-sample-pdfs.py
Output: public/downloads/samples/<file>.pdf

To change the pages in a sample, edit SAMPLES below (page images must already be in the flipbook).
"""
import io, os, sys, tempfile
from PIL import Image
from fontTools.ttLib import TTFont
from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont as RLFont
from reportlab.pdfgen import canvas

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.join(ROOT, 'public')
OUT = os.path.join(PUB, 'downloads', 'samples')
SITE = 'https://www.seniorandlivingtoday.com'

NAVY, INK, YELLOW, PALE, LINE, SOFT = (HexColor(c) for c in ('#223a66', '#14213d', '#ffb400', '#f3f7fc', '#d9e2ee', '#4a5568'))

P = '/images/planners'
SAMPLES = [
    dict(file='living-legacy-planner-1st-edition-sample.pdf', title='The Living Legacy Planner', sub='1st Edition',
         cover=f'{P}/llp-1st-front.webp', page='/books/living-legacy-planner/',
         buy=[('Hardcover on Amazon', 'https://www.amazon.com/dp/B0D4JDBFYQ')],
         pages=[(f'{P}/first/page-005.webp', 'Contents'), (f'{P}/first/page-007.webp', 'Introduction'),
                (f'{P}/first/page-015.webp', 'Medical Information'), (f'{P}/first/page-039.webp', 'Key Contacts'),
                (f'{P}/first/page-169.webp', 'Final Arrangement Discussion Guide')]),
    dict(file='living-legacy-planner-2nd-edition-color-sample.pdf', title='The Living Legacy Planner', sub='2nd Edition · Full Color',
         cover=f'{P}/llp-2nd-front.webp', page='/books/living-legacy-planner/#color-edition',
         buy=[('Paperback on Amazon', 'https://www.amazon.com/dp/B0GY1BY1FP'), ('Hardcover on Amazon', 'https://www.amazon.com/dp/1807382044')],
         pages=[(f'{P}/second/page-004.webp', 'Contents'), (f'{P}/second/page-005.webp', 'Introduction'),
                (f'{P}/second/page-013.webp', 'Your health, your legacy'), (f'{P}/second/page-014.webp', 'Medical Information'),
                (f'{P}/second/page-039.webp', 'Key Contacts')]),
    dict(file='living-legacy-planner-military-edition-sample.pdf', title='The Living Legacy Planner', sub='Military Deployment & Family Readiness Edition',
         cover=f'{P}/llp-military-front.webp', page='/books/military-edition/',
         buy=[('SALT Online Store', 'https://www.saltonlinestore.com/products/living-legacy-planner-military-deployment-family-readiness-edition?utm_source=seniorandlivingtoday&utm_medium=referral&utm_campaign=sample-pdf'),
              ('Paperback on Amazon', 'https://www.amazon.com/dp/B0HFDZMWZX'), ('Hardcover on Amazon', 'https://www.amazon.com/dp/B0HG7YS5JP')],
         pages=[(f'{P}/military/page-05.webp', 'Contents'), (f'{P}/military/page-07.webp', 'Foreword'),
                (f'{P}/military/page-21.webp', 'Family Emergency Plan'), (f'{P}/military/page-27.webp', 'If I Am Temporarily Disabled… Then Who?'),
                (f'{P}/military/page-39.webp', 'PCS Moving Checklist')]),
    dict(file='daily-bloom-life-balance-guide-sample.pdf', title='The Daily Bloom', sub='A Life Balance Guide',
         cover=f'{P}/daily-bloom-front.webp', page='/books/#look-bloom',
         buy=[('SALT Online Store', 'https://www.saltonlinestore.com/products/the-daily-bloom-life-balance-guide?utm_source=seniorandlivingtoday&utm_medium=referral&utm_campaign=sample-pdf'),
              ('Paperback on Amazon', 'https://www.amazon.com/dp/B0GY143Z4V'), ('Hardcover on Amazon', 'https://www.amazon.com/dp/180738215X')],
         pages=[(f'{P}/bloom/page-004.webp', 'Benefits of using this planner'), (f'{P}/bloom/page-007.webp', 'An example day'),
                (f'{P}/bloom/page-008.webp', 'Life Architecture'), (f'{P}/bloom/page-011.webp', 'Mind Map'),
                (f'{P}/bloom/page-050.webp', 'A daily page')]),
    dict(file='seal-the-deal-buyers-journal-sample.pdf', title='Seal the Deal', sub='Buyers Journal',
         cover=f'{P}/deal/front.webp', page='/books/#look-deal',
         buy=[('Paperback on Amazon', 'https://www.amazon.com/dp/B0GXKVB7BF')],
         pages=[(f'{P}/deal/page-03.webp', 'Introduction'), (f'{P}/deal/page-04.webp', 'Financing'),
                (f'{P}/deal/page-05.webp', 'Real Estate Professional'), (f'{P}/deal/page-12.webp', 'Time to schedule your inspection'),
                (f'{P}/deal/page-17.webp', 'Important Numbers')]),
]


def fonts():
    """The site's own web fonts (Poppins for headings, Atkinson Hyperlegible for text), converted for PDF use."""
    fs = os.path.join(ROOT, 'node_modules', '@fontsource')
    tmp = tempfile.mkdtemp()
    for name, path in [('Head', 'poppins/files/poppins-latin-600-normal.woff2'), ('HeadBold', 'poppins/files/poppins-latin-700-normal.woff2'),
                       ('Body', 'atkinson-hyperlegible/files/atkinson-hyperlegible-latin-400-normal.woff2'),
                       ('BodyBold', 'atkinson-hyperlegible/files/atkinson-hyperlegible-latin-700-normal.woff2')]:
        f = TTFont(os.path.join(fs, path)); f.flavor = None
        out = os.path.join(tmp, name + '.ttf'); f.save(out)
        pdfmetrics.registerFont(RLFont(name, out))


def img(src, max_w=None):
    im = Image.open(os.path.join(PUB, src.lstrip('/'))).convert('RGB')
    if max_w and im.width > max_w: im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'JPEG', quality=90, optimize=True); b.seek(0)
    return ImageReader(b), im.size


W, H = letter
M = 42  # page margin (pt)


def header_band(c, s):
    c.setFillColor(NAVY); c.rect(0, H - 62, W, 62, stroke=0, fill=1)
    c.setFillColor(YELLOW); c.rect(0, H - 66, W, 4, stroke=0, fill=1)
    logo = ImageReader(os.path.join(PUB, 'images', 'logo-512-registered.png'))  # approved ® logo, transparent PNG as-is
    c.drawImage(logo, M, H - 54, 46, 46, mask='auto')
    c.setFillColor(white); c.setFont('HeadBold', 14); c.drawString(M + 56, H - 30, 'Senior and Living Today')
    c.setFont('Body', 9.5); c.setFillColor(HexColor('#dfe6f2')); c.drawString(M + 56, H - 44, 'seniorandlivingtoday.com')
    c.setFont('HeadBold', 8.5); c.setFillColor(YELLOW); c.drawRightString(W - M, H - 37, 'COMPLIMENTARY PREVIEW')


def footer(c, s, label, n, total):
    c.setStrokeColor(LINE); c.setLineWidth(.6); c.line(M, 34, W - M, 34)
    c.setFont('Body', 8.5); c.setFillColor(SOFT)
    c.drawString(M, 22, f'{s["title"]}  ·  Sample page: {label}')
    c.drawRightString(W - M, 22, f'Preview {n} of {total}')


def cover_page(c, s):
    c.setFillColor(PALE); c.rect(0, 0, W, H, stroke=0, fill=1)
    header_band(c, s)
    c.setFillColor(NAVY); c.setFont('HeadBold', 9.5); c.drawCentredString(W / 2, H - 104, 'FREE SAMPLE  ·  SELECTED PAGES')
    c.setFillColor(INK); c.setFont('HeadBold', 26); c.drawCentredString(W / 2, H - 136, s['title'])
    c.setFont('Head', 14); c.setFillColor(NAVY); c.drawCentredString(W / 2, H - 158, s['sub'])
    cov, (cw, ch) = img(s['cover'], 900)
    bh = 380; bw = bh * cw / ch; x = (W - bw) / 2; y = H - 190 - bh
    c.setFillColor(HexColor('#c9d3e3')); c.rect(x + 7, y - 7, bw, bh, stroke=0, fill=1)  # soft drop shadow
    c.drawImage(cov, x, y, bw, bh)
    c.setFillColor(YELLOW); c.rect(W / 2 - 28, y - 30, 56, 3, stroke=0, fill=1)
    c.setFillColor(INK); c.setFont('Body', 11.5)
    lines = ['This complimentary preview contains five genuine pages from the book, exactly as printed,',
             'so you can see the writing, layout and design before you buy:']
    for i, ln in enumerate(lines): c.drawCentredString(W / 2, y - 56 - 16 * i, ln)
    c.setFont('BodyBold', 11)
    c.drawCentredString(W / 2, y - 96, '  ·  '.join(p[1] for p in s['pages'][:3]))
    c.drawCentredString(W / 2, y - 112, '  ·  '.join(p[1] for p in s['pages'][3:]))
    c.setFont('Body', 8.5); c.setFillColor(SOFT)
    c.drawCentredString(W / 2, 40, '© Courtney R. Jones · Senior and Living Today. Sample pages only; the complete book is sold separately.')
    c.drawCentredString(W / 2, 28, 'Not for resale or redistribution.')
    c.showPage()


def sample_page(c, s, src, label, n, total):
    c.setFillColor(white); c.rect(0, 0, W, H, stroke=0, fill=1)
    pg, (pw, ph) = img(src)
    top, bottom = H - M, 48
    avail_w, avail_h = W - 2 * M, top - bottom
    sc = min(avail_w / pw, avail_h / ph); dw, dh = pw * sc, ph * sc
    x, y = (W - dw) / 2, bottom + (avail_h - dh) / 2
    c.setStrokeColor(LINE); c.setLineWidth(.75); c.rect(x - .5, y - .5, dw + 1, dh + 1, stroke=1, fill=0)
    c.drawImage(pg, x, y, dw, dh)
    footer(c, s, label, n, total)
    c.showPage()


def order_page(c, s):
    c.setFillColor(PALE); c.rect(0, 0, W, H, stroke=0, fill=1)
    header_band(c, s)
    c.setFillColor(INK); c.setFont('HeadBold', 24); c.drawCentredString(W / 2, H - 150, 'Enjoyed the preview?')
    c.setFont('Body', 13); c.setFillColor(NAVY)
    c.drawCentredString(W / 2, H - 178, f'Order the complete edition of {s["title"]}:')
    c.setFont('BodyBold', 13); c.drawCentredString(W / 2, H - 196, s['sub'])
    cov, (cw, ch) = img(s['cover'], 600)
    bh = 220; bw = bh * cw / ch; x = (W - bw) / 2; y = H - 222 - bh
    c.setFillColor(HexColor('#c9d3e3')); c.rect(x + 6, y - 6, bw, bh, stroke=0, fill=1)
    c.drawImage(cov, x, y, bw, bh)
    by = y - 52
    for i, (lbl, url) in enumerate(s['buy']):
        bw2, bh2 = 250, 34; bx = (W - bw2) / 2
        c.setFillColor(YELLOW if i == 0 else white); c.setStrokeColor(YELLOW if i == 0 else NAVY); c.setLineWidth(1.2)
        c.roundRect(bx, by, bw2, bh2, 6, stroke=1, fill=1)
        c.setFillColor(INK); c.setFont('HeadBold', 11.5); c.drawCentredString(W / 2, by + 12, lbl)
        c.linkURL(url, (bx, by, bx + bw2, by + bh2), relative=0)
        by -= 46
    url = SITE + s['page']
    c.setFont('Body', 11); c.setFillColor(NAVY)
    c.drawCentredString(W / 2, by - 6, 'Read more and turn the pages online:')
    c.setFont('BodyBold', 11); c.drawCentredString(W / 2, by - 22, url.replace('https://', ''))
    tw = c.stringWidth(url.replace('https://', ''), 'BodyBold', 11)
    c.linkURL(url, (W / 2 - tw / 2, by - 26, W / 2 + tw / 2, by - 10), relative=0)
    c.setFont('Body', 10); c.setFillColor(SOFT)
    c.drawCentredString(W / 2, 64, 'Questions? Call Courtney’s team at (888) 416-4264 or visit seniorandlivingtoday.com/contact/')
    c.setFont('Body', 8.5)
    c.drawCentredString(W / 2, 40, '© Courtney R. Jones · Senior and Living Today. Sample pages only; the complete book is sold separately.')
    c.showPage()


def build(s):
    path = os.path.join(OUT, s['file'])
    c = canvas.Canvas(path, pagesize=letter, pageCompression=1)
    c.setTitle(f'{s["title"]}, {s["sub"]}: free sample pages')
    c.setAuthor('Courtney R. Jones'); c.setSubject('Complimentary preview: selected sample pages')
    c.setCreator('Senior and Living Today')
    cover_page(c, s)
    total = len(s['pages'])
    for n, (src, label) in enumerate(s['pages'], 1): sample_page(c, s, src, label, n, total)
    order_page(c, s)
    c.save()
    return path


if __name__ == '__main__':
    fonts(); os.makedirs(OUT, exist_ok=True)
    for s in SAMPLES:
        p = build(s); print(f'{os.path.relpath(p, ROOT)}  {os.path.getsize(p) // 1024} KB')
