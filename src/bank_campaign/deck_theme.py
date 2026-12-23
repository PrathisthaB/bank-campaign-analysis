"""Editorial PowerPoint styling helpers for widescreen (16:9) executive decks."""
from __future__ import annotations

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

C_DARK = RGBColor(0x0F, 0x17, 0x2A)
C_TEAL = RGBColor(0x0F, 0x76, 0x6E)
C_TEAL_LIGHT = RGBColor(0x14, 0xB8, 0xA6)
C_MUTED = RGBColor(0x64, 0x74, 0x8B)
C_BODY = RGBColor(0x33, 0x41, 0x55)
C_BG = RGBColor(0xF8, 0xFA, 0xFC)
C_CARD = RGBColor(0xFF, 0xFF, 0xFF)
C_BORDER = RGBColor(0xE2, 0xE8, 0xF0)
C_AMBER = RGBColor(0xD9, 0x77, 0x06)


def create_deck() -> Presentation:
    """Create blank 16:9 widescreen presentation."""
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs


def set_slide_bg(slide, color: RGBColor = C_BG) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, title: str, subtitle: str = "", page_num: int | None = None) -> None:
    set_slide_bg(slide, C_BG)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = C_TEAL
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.65), Inches(0.32), Inches(11.6), Inches(0.55))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = C_DARK

    if subtitle:
        sb = slide.shapes.add_textbox(Inches(0.65), Inches(0.85), Inches(11.8), Inches(0.36))
        sp = sb.text_frame.paragraphs[0]
        sp.text = subtitle
        sp.font.size = Pt(12)
        sp.font.color.rgb = C_MUTED

    if page_num is not None:
        ft = slide.shapes.add_textbox(Inches(0.65), Inches(7.05), Inches(12.0), Inches(0.3))
        fp = ft.text_frame.paragraphs[0]
        fp.text = f"Bank Campaign Analysis  |  Slide {page_num}"
        fp.font.size = Pt(9.5)
        fp.font.color.rgb = C_MUTED


def add_kpi_card(slide, left: float, top: float, width: float, height: float, label: str, value: str, note: str, accent: bool = False) -> None:
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.fill.solid()
    card.fill.fore_color.rgb = C_CARD
    card.line.color.rgb = C_TEAL if accent else C_BORDER
    card.line.width = Pt(1.5 if accent else 0.75)

    tb = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top + 0.16), Inches(width - 0.36), Inches(height - 0.24))
    tf = tb.text_frame
    tf.word_wrap = True

    p1 = tf.paragraphs[0]
    p1.text = label.upper()
    p1.font.size = Pt(9.5)
    p1.font.bold = True
    p1.font.color.rgb = C_MUTED

    p2 = tf.add_paragraph()
    p2.text = value
    p2.font.size = Pt(28)
    p2.font.bold = True
    p2.font.color.rgb = C_TEAL if accent else C_DARK
    p2.space_before = Pt(4)

    p3 = tf.add_paragraph()
    p3.text = note
    p3.font.size = Pt(10.5)
    p3.font.color.rgb = C_BODY
    p3.space_before = Pt(4)


def add_cover_slide(prs: Presentation, title: str, subtitle: str, footer: str) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, C_DARK)

    accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(2.2), Inches(1.1), Inches(0.1))
    accent.fill.solid()
    accent.fill.fore_color.rgb = C_TEAL_LIGHT
    accent.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.8), Inches(2.45), Inches(11.0), Inches(1.6))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(40)
    p.font.bold = True
    p.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    sb = slide.shapes.add_textbox(Inches(0.8), Inches(4.05), Inches(10.2), Inches(0.9))
    sf = sb.text_frame
    sf.word_wrap = True
    sp = sf.paragraphs[0]
    sp.text = subtitle
    sp.font.size = Pt(17)
    sp.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    ft = slide.shapes.add_textbox(Inches(0.8), Inches(6.5), Inches(11.0), Inches(0.45))
    fp = ft.text_frame.paragraphs[0]
    fp.text = footer
    fp.font.size = Pt(11)
    fp.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)
