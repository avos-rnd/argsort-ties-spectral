"""Build the compact, vector graphical abstract used in the AAMLAD paper."""

from pathlib import Path

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


HERE = Path(__file__).resolve().parent
FONT_DIR = Path('/usr/share/fonts/truetype/dejavu')
pdfmetrics.registerFont(TTFont('DVS', str(FONT_DIR / 'DejaVuSans.ttf')))
pdfmetrics.registerFont(TTFont('DVS-Bold', str(FONT_DIR / 'DejaVuSans-Bold.ttf')))

INK = '#172433'
MUTED = '#526174'
BLUE = '#1e5da8'
BLUE_PALE = '#eef5fc'
ORANGE = '#bd522c'
ORANGE_PALE = '#fff2eb'
BORDER = '#d4dce5'


def text(c, x, y, value, size=10, color=INK, bold=False):
    c.setFillColor(color)
    c.setFont('DVS-Bold' if bold else 'DVS', size)
    c.drawString(x, y, value)


def box(c, x, y, w, h, fill, stroke=BORDER, radius=9):
    c.setFillColor(fill)
    c.setStrokeColor(stroke)
    c.setLineWidth(0.8)
    c.roundRect(x, y, w, h, radius, fill=1, stroke=1)


def chips(c, x, y, values, fill):
    for i, value in enumerate(values):
        px = x + 40 * i
        box(c, px, y, 34, 25, fill, fill, 5)
        c.setFillColor(INK)
        c.setFont('DVS-Bold', 10.5)
        c.drawCentredString(px + 17, y + 8, value)


def arrow(c, x, top, bottom, color=MUTED):
    c.setStrokeColor(color)
    c.setLineWidth(1.5)
    c.line(x, top, x, bottom + 5)
    p = c.beginPath()
    p.moveTo(x - 4, bottom + 9)
    p.lineTo(x, bottom + 3)
    p.lineTo(x + 4, bottom + 9)
    c.drawPath(p, stroke=1)


def main():
    out = HERE / 'fig_graphical_abstract.pdf'
    c = canvas.Canvas(str(out), pagesize=(440, 246), pageCompression=1)
    c.setTitle('Tied ranks alter component selection')
    c.setFillColor('#ffffff')
    c.rect(0, 0, 440, 246, fill=1, stroke=0)

    text(c, 20, 225, 'Same tied observations, two rankings', 14, bold=True)
    box(c, 20, 177, 400, 35, '#f2f5f8', '#f2f5f8')
    text(c, 33, 190, 'Input x =', 10, bold=True)
    chips(c, 111, 182, ['0', '0', '1', '1'], '#e3e8ee')
    text(c, 285, 190, 'two tied groups', 9, MUTED)

    arrow(c, 115, 177, 160, BLUE)
    arrow(c, 325, 177, 160, ORANGE)

    box(c, 20, 63, 195, 96, BLUE_PALE, '#b7d3ee')
    text(c, 31, 140, 'TIE-AWARE MIDRANKS', 10, BLUE, True)
    chips(c, 31, 103, ['1.5', '1.5', '3.5', '3.5'], '#cfe4f8')
    text(c, 31, 83, 'Equal values stay equal', 10, MUTED)
    text(c, 31, 69, '1% test → about 1% flagged', 9.5, BLUE, True)

    box(c, 225, 63, 195, 96, ORANGE_PALE, '#efc7b5')
    text(c, 236, 140, 'POSITIONAL RANKS', 10, ORANGE, True)
    chips(c, 236, 103, ['1', '2', '3', '4'], '#f8d7c5')
    text(c, 236, 83, 'Tie order enters the ranks', 10, MUTED)
    text(c, 236, 69, '1% test → up to 100% flagged', 9.5, ORANGE, True)

    box(c, 20, 11, 400, 39, INK, INK)
    text(c, 33, 33, 'Null recalibration fixes error rates, not the ranks.', 10.5, '#ffffff', True)
    text(c, 33, 18, 'Correct the ranks to repair the representation.', 9.5, '#dce8f5')
    c.showPage()
    c.save()
    print(out)


if __name__ == '__main__':
    main()
