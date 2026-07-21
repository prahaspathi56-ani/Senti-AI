"""
Export utilities: CSV and PDF generation.
"""
import io
import os
import json
import pandas as pd
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                 Table, TableStyle, HRFlowable)
from reportlab.lib.enums import TA_CENTER, TA_LEFT


def export_analyses_csv(analyses: list) -> io.BytesIO:
    """Convert a list of analysis dicts to CSV bytes."""
    if not analyses:
        df = pd.DataFrame()
    else:
        rows = []
        for a in analyses:
            row = {
                'ID': a.get('id', ''),
                'Text': a.get('text', ''),
                'Sentiment': a.get('sentiment', ''),
                'Score': a.get('score', ''),
                'Confidence (%)': a.get('confidence', ''),
                'Polarity': a.get('polarity', ''),
                'Subjectivity': a.get('subjectivity', ''),
                'Dominant Emotion': a.get('dominant_emotion', ''),
                'Source': a.get('source', ''),
                'Date': a.get('created_at', ''),
            }
            emotions = a.get('emotions', {})
            for e, v in emotions.items():
                row[f'Emotion: {e.title()}'] = v
            rows.append(row)
        df = pd.DataFrame(rows)

    buf = io.BytesIO()
    df.to_csv(buf, index=False)
    buf.seek(0)
    return buf


def export_batch_csv(batch_results: list) -> io.BytesIO:
    """Export batch analysis rows to CSV."""
    df = pd.DataFrame(batch_results)
    buf = io.BytesIO()
    df.to_csv(buf, index=False)
    buf.seek(0)
    return buf


def export_analyses_pdf(analyses: list, summary: dict = None) -> io.BytesIO:
    """Generate a styled PDF report from analysis results."""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4,
                             topMargin=0.75*inch, bottomMargin=0.75*inch,
                             leftMargin=0.75*inch, rightMargin=0.75*inch)

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('Title', parent=styles['Heading1'],
                                  fontSize=20, textColor=colors.HexColor('#6C63FF'),
                                  alignment=TA_CENTER, spaceAfter=6)
    subtitle_style = ParagraphStyle('Subtitle', parent=styles['Normal'],
                                     fontSize=10, textColor=colors.HexColor('#888888'),
                                     alignment=TA_CENTER, spaceAfter=20)
    heading_style = ParagraphStyle('Heading', parent=styles['Heading2'],
                                    fontSize=13, textColor=colors.HexColor('#4A4A8A'),
                                    spaceBefore=14, spaceAfter=6)
    body_style = ParagraphStyle('Body', parent=styles['Normal'],
                                 fontSize=9, textColor=colors.HexColor('#333333'),
                                 spaceAfter=4)

    story = []

    # Header
    story.append(Paragraph("Sentiment Analysis Report", title_style))
    story.append(Paragraph(
        f"Generated on {datetime.now().strftime('%B %d, %Y at %H:%M')}",
        subtitle_style
    ))
    story.append(HRFlowable(width="100%", thickness=1,
                              color=colors.HexColor('#6C63FF'), spaceAfter=16))

    # Summary section
    if summary:
        story.append(Paragraph("Summary Statistics", heading_style))
        total = summary.get('total', len(analyses))
        pos = summary.get('positive', 0)
        neg = summary.get('negative', 0)
        neu = summary.get('neutral', 0)
        avg_score = summary.get('avg_score', 0)

        sum_data = [
            ['Metric', 'Value'],
            ['Total Analyses', str(total)],
            ['Positive', f"{pos} ({round(pos/max(total,1)*100,1)}%)"],
            ['Negative', f"{neg} ({round(neg/max(total,1)*100,1)}%)"],
            ['Neutral', f"{neu} ({round(neu/max(total,1)*100,1)}%)"],
            ['Average Score', str(avg_score)],
        ]
        sum_table = Table(sum_data, colWidths=[2.5*inch, 2.5*inch])
        sum_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#6C63FF')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1),
             [colors.HexColor('#F8F8FF'), colors.HexColor('#EFEFFF')]),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CCCCDD')),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ]))
        story.append(sum_table)
        story.append(Spacer(1, 16))

    # Results table
    story.append(Paragraph("Analysis Results", heading_style))
    if analyses:
        headers = ['#', 'Text (Preview)', 'Sentiment', 'Score', 'Confidence', 'Emotion']
        data = [headers]
        for i, a in enumerate(analyses[:50]):  # limit to 50 rows
            text_preview = str(a.get('text', ''))[:60] + ('...' if len(str(a.get('text', ''))) > 60 else '')
            data.append([
                str(i + 1),
                text_preview,
                a.get('sentiment', ''),
                str(a.get('score', '')),
                f"{a.get('confidence', '')}%",
                a.get('dominant_emotion', '').title(),
            ])

        col_widths = [0.35*inch, 2.8*inch, 0.8*inch, 0.65*inch, 0.85*inch, 0.85*inch]
        results_table = Table(data, colWidths=col_widths)
        results_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4A4A8A')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 8),
            ('FONTSIZE', (0, 1), (-1, -1), 7),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('ALIGN', (1, 1), (1, -1), 'LEFT'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1),
             [colors.HexColor('#FAFAFA'), colors.HexColor('#F0F0FF')]),
            ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#CCCCDD')),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('WORDWRAP', (1, 0), (1, -1), True),
        ]))
        story.append(results_table)

    story.append(Spacer(1, 20))
    story.append(HRFlowable(width="100%", thickness=0.5,
                              color=colors.HexColor('#CCCCCC')))
    story.append(Paragraph("Generated by Sentiment Analysis NLP System",
                             ParagraphStyle('Footer', parent=styles['Normal'],
                                            fontSize=8, textColor=colors.HexColor('#AAAAAA'),
                                            alignment=TA_CENTER)))

    doc.build(story)
    buf.seek(0)
    return buf
