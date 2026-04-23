"""
DOCX Engine — python-docx Formatting Engine
Handles resume creation, practical file creation, and DOCX editing.
"""
from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import io
import os


# ─────────────────────────────────────────────
#  Utility Helpers
# ─────────────────────────────────────────────

def _add_border_bottom(paragraph, color_hex='2563EB', size=8):
    """Add a bottom border (rule) to a paragraph."""
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), str(size))
    bottom.set(qn('w:space'), '1')
    bottom.set(qn('w:color'), color_hex)
    pBdr.append(bottom)
    pPr.append(pBdr)


def _set_cell_bg(cell, color_hex: str):
    """Set table cell background color."""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), color_hex)
    tcPr.append(shd)


def _set_tab_stop(paragraph, pos_twips):
    """Set a right-aligned tab stop."""
    pPr = paragraph._p.get_or_add_pPr()
    tabs = OxmlElement('w:tabs')
    tab = OxmlElement('w:tab')
    tab.set(qn('w:val'), 'right')
    tab.set(qn('w:pos'), str(pos_twips))
    tabs.append(tab)
    pPr.append(tabs)


def _remove_paragraph_spacing(paragraph):
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(2)


# ─────────────────────────────────────────────
#  RESUME — Modern Template
# ─────────────────────────────────────────────

def create_resume_modern(data: dict, ai_content: dict, output_path: str) -> str:
    """Create a clean modern single-column resume."""
    doc = Document()

    # Page margins
    sec = doc.sections[0]
    sec.top_margin = Cm(1.8)
    sec.bottom_margin = Cm(1.8)
    sec.left_margin = Cm(2.2)
    sec.right_margin = Cm(2.2)

    # ── Name ──
    name_p = doc.add_paragraph()
    name_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    name_p.paragraph_format.space_after = Pt(2)
    nr = name_p.add_run(data.get('name', 'Your Name').upper())
    nr.bold = True
    nr.font.size = Pt(26)
    nr.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
    nr.font.name = 'Calibri'

    # ── Contact line ──
    contact_parts = []
    for key in ('email', 'phone', 'location', 'linkedin', 'github'):
        val = data.get(key, '').strip()
        if val:
            contact_parts.append(val)

    if contact_parts:
        cp = doc.add_paragraph()
        cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cp.paragraph_format.space_after = Pt(6)
        cr = cp.add_run('  •  '.join(contact_parts))
        cr.font.size = Pt(10)
        cr.font.color.rgb = RGBColor(0x47, 0x55, 0x69)
        cr.font.name = 'Calibri'

    # ── Section heading helper ──
    def section_heading(text, color_hex='1D4ED8'):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        r = p.add_run(text.upper())
        r.bold = True
        r.font.size = Pt(10.5)
        r.font.name = 'Calibri'
        rgb = tuple(int(color_hex[i:i+2], 16) for i in (0, 2, 4))
        r.font.color.rgb = RGBColor(*rgb)
        _add_border_bottom(p, color_hex, size=6)
        return p

    def body_run(paragraph, text, size=10.5, bold=False, italic=False,
                 color=None, font='Calibri'):
        r = paragraph.add_run(text)
        r.bold = bold
        r.italic = italic
        r.font.size = Pt(size)
        r.font.name = font
        if color:
            rgb = tuple(int(color[i:i+2], 16) for i in (0, 2, 4))
            r.font.color.rgb = RGBColor(*rgb)
        return r

    # ── Summary ──
    if ai_content.get('summary'):
        section_heading('Professional Summary')
        sp = doc.add_paragraph()
        sp.paragraph_format.space_after = Pt(2)
        body_run(sp, ai_content['summary'])

    # ── Experience ──
    if ai_content.get('experience'):
        section_heading('Work Experience')
        for exp in ai_content['experience']:
            ep = doc.add_paragraph()
            ep.paragraph_format.space_before = Pt(6)
            ep.paragraph_format.space_after = Pt(1)
            _set_tab_stop(ep, 8640)  # right tab at ~6 inches
            body_run(ep, exp.get('title', ''), bold=True, color='0F172A')
            body_run(ep, '  |  ', color='94A3B8')
            body_run(ep, exp.get('company', ''), color='334155')
            body_run(ep, '\t')
            body_run(ep, exp.get('duration', ''), size=9.5, color='64748B', italic=True)

            for bullet in exp.get('bullets', []):
                bp = doc.add_paragraph(style='List Bullet')
                bp.paragraph_format.space_after = Pt(1)
                bp.paragraph_format.left_indent = Cm(0.5)
                body_run(bp, bullet, size=10)

    # ── Education ──
    if ai_content.get('education'):
        section_heading('Education')
        for edu in ai_content['education']:
            edp = doc.add_paragraph()
            edp.paragraph_format.space_before = Pt(5)
            edp.paragraph_format.space_after = Pt(1)
            _set_tab_stop(edp, 8640)
            body_run(edp, edu.get('degree', ''), bold=True, color='0F172A')
            body_run(edp, '  —  ', color='94A3B8')
            body_run(edp, edu.get('institution', ''), color='334155')
            body_run(edp, '\t')
            body_run(edp, edu.get('year', ''), size=9.5, color='64748B', italic=True)
            if edu.get('details'):
                dp = doc.add_paragraph()
                dp.paragraph_format.space_after = Pt(1)
                dp.paragraph_format.left_indent = Cm(0.3)
                body_run(dp, edu['details'], size=9.5, color='64748B', italic=True)

    # ── Skills ──
    skills = ai_content.get('skills', {})
    if skills:
        section_heading('Skills')
        if skills.get('technical'):
            tp = doc.add_paragraph()
            tp.paragraph_format.space_after = Pt(2)
            body_run(tp, 'Technical:  ', bold=True, size=10)
            body_run(tp, ' • '.join(skills['technical']), size=10, color='334155')
        if skills.get('soft'):
            sp2 = doc.add_paragraph()
            sp2.paragraph_format.space_after = Pt(2)
            body_run(sp2, 'Soft Skills:  ', bold=True, size=10)
            body_run(sp2, ' • '.join(skills['soft']), size=10, color='334155')

    # ── Projects ──
    if ai_content.get('projects'):
        section_heading('Projects')
        for proj in ai_content['projects']:
            pp = doc.add_paragraph()
            pp.paragraph_format.space_before = Pt(5)
            pp.paragraph_format.space_after = Pt(1)
            body_run(pp, proj.get('name', '') + '  ', bold=True, color='1D4ED8')
            body_run(pp, '(' + proj.get('tech', '') + ')', size=9.5, color='64748B', italic=True)
            if proj.get('description'):
                dp = doc.add_paragraph()
                dp.paragraph_format.space_after = Pt(2)
                dp.paragraph_format.left_indent = Cm(0.3)
                body_run(dp, proj['description'], size=10, color='334155')

    # ── Certifications (if provided) ──
    certs = data.get('certifications', [])
    if certs:
        section_heading('Certifications')
        for cert in certs:
            cp2 = doc.add_paragraph(style='List Bullet')
            cp2.paragraph_format.space_after = Pt(2)
            body_run(cp2, cert, size=10)

    doc.save(output_path)
    return output_path


# ─────────────────────────────────────────────
#  PRACTICAL / LAB FILE
# ─────────────────────────────────────────────

def create_practical_file(data: dict, ai_content: dict, output_path: str) -> str:
    """Create a college lab practical/record file."""
    doc = Document()

    sec = doc.sections[0]
    sec.top_margin = Cm(2)
    sec.bottom_margin = Cm(2)
    sec.left_margin = Cm(2.8)
    sec.right_margin = Cm(2)

    def centered(text, size=14, bold=False, color='0F172A', font='Times New Roman',
                 space_after=4):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(space_after)
        r = p.add_run(text)
        r.bold = bold
        r.font.size = Pt(size)
        r.font.name = font
        rgb = tuple(int(color[i:i+2], 16) for i in (0, 2, 4))
        r.font.color.rgb = RGBColor(*rgb)
        return p

    def body(text, size=11, bold=False, italic=False, color='111827',
             font='Times New Roman', indent=False, after=3):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(after)
        if indent:
            p.paragraph_format.left_indent = Cm(0.6)
        r = p.add_run(text)
        r.bold = bold
        r.italic = italic
        r.font.size = Pt(size)
        r.font.name = font
        rgb = tuple(int(color[i:i+2], 16) for i in (0, 2, 4))
        r.font.color.rgb = RGBColor(*rgb)
        return p

    def lab_heading(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        r = p.add_run(text)
        r.bold = True
        r.underline = True
        r.font.size = Pt(12)
        r.font.name = 'Times New Roman'
        r.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
        return p

    # ── College Header ──
    college = data.get('college', 'Institute of Technology')
    dept = data.get('department', 'Department of Computer Science & Engineering')
    subject = data.get('subject', 'Laboratory Practical File')

    centered(college.upper(), size=16, bold=True, color='0F172A')
    centered(dept, size=12, color='334155')
    centered(subject.upper(), size=13, bold=True, color='1D4ED8', space_after=8)

    # ── Meta info table ──
    meta = [
        ('Student Name', data.get('student_name', '___________________')),
        ('Roll No.', data.get('roll_no', '___________')),
        ('Semester', data.get('semester', '___________')),
        ('Academic Year', data.get('academic_year', '___________')),
    ]
    tbl = doc.add_table(rows=2, cols=4)
    tbl.style = 'Table Grid'
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    for idx, (label, val) in enumerate(meta):
        row_i = idx // 2
        col_i = (idx % 2) * 2
        cell_l = tbl.cell(row_i, col_i)
        cell_l.text = label
        cell_l.paragraphs[0].runs[0].bold = True
        cell_l.paragraphs[0].runs[0].font.size = Pt(10)
        cell_l.paragraphs[0].runs[0].font.name = 'Times New Roman'
        _set_cell_bg(cell_l, 'EFF6FF')
        tbl.cell(row_i, col_i + 1).text = val
        tbl.cell(row_i, col_i + 1).paragraphs[0].runs[0].font.size = Pt(10)
        tbl.cell(row_i, col_i + 1).paragraphs[0].runs[0].font.name = 'Times New Roman'

    doc.add_paragraph()

    # ── Experiment Header ──
    exp_num = data.get('exp_no', '1')
    exp_date = data.get('date', '')
    exp_name = data.get('experiment_name', '')

    exp_title_p = doc.add_paragraph()
    exp_title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _add_border_bottom(exp_title_p, '0F172A', 10)
    etr = exp_title_p.add_run(f'EXPERIMENT NO: {exp_num}')
    etr.bold = True
    etr.font.size = Pt(13)
    etr.font.name = 'Times New Roman'

    if exp_name:
        centered(exp_name, size=12, bold=True, color='1D4ED8', space_after=2)

    if exp_date:
        dp2 = doc.add_paragraph()
        dp2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        dp2.paragraph_format.space_after = Pt(6)
        dr2 = dp2.add_run(f'Date: {exp_date}')
        dr2.font.size = Pt(10)
        dr2.italic = True
        dr2.font.name = 'Times New Roman'

    # ── AIM ──
    lab_heading('AIM:')
    body(ai_content.get('aim', ''))

    # ── THEORY ──
    lab_heading('THEORY:')
    theory = ai_content.get('theory', '')
    for para_text in theory.split('\n'):
        if para_text.strip():
            body(para_text.strip(), indent=True, after=4)

    # ── REQUIREMENTS / APPARATUS ──
    apparatus = ai_content.get('apparatus', [])
    if apparatus:
        lab_heading('REQUIREMENTS / APPARATUS:')
        for item in apparatus:
            bp = doc.add_paragraph(style='List Bullet')
            bp.paragraph_format.left_indent = Cm(0.8)
            bp.paragraph_format.space_after = Pt(2)
            br = bp.add_run(item)
            br.font.size = Pt(11)
            br.font.name = 'Times New Roman'

    # ── PROCEDURE ──
    procedure = ai_content.get('procedure', [])
    if procedure:
        lab_heading('PROCEDURE:')
        for i, step in enumerate(procedure, 1):
            sp3 = doc.add_paragraph()
            sp3.paragraph_format.left_indent = Cm(0.6)
            sp3.paragraph_format.space_after = Pt(3)
            sr = sp3.add_run(f'{i}. {step}')
            sr.font.size = Pt(11)
            sr.font.name = 'Times New Roman'

    # ── CODE ──
    code = ai_content.get('code', '')
    if code:
        lab_heading('PROGRAM / CODE:')
        code_p = doc.add_paragraph()
        code_p.paragraph_format.left_indent = Cm(0.4)
        code_p.paragraph_format.space_after = Pt(4)
        code_r = code_p.add_run(code)
        code_r.font.name = 'Courier New'
        code_r.font.size = Pt(9)

    # ── EXPECTED OUTPUT ──
    if ai_content.get('expected_output'):
        lab_heading('EXPECTED OUTPUT:')
        body(ai_content['expected_output'])

    # ── RESULT ──
    if ai_content.get('result'):
        lab_heading('RESULT:')
        body(ai_content['result'], bold=False)

    # ── VIVA QUESTIONS ──
    viva = ai_content.get('viva_questions', [])
    if viva:
        lab_heading('VIVA QUESTIONS:')
        for i, vq in enumerate(viva, 1):
            qp = doc.add_paragraph()
            qp.paragraph_format.space_before = Pt(5)
            qp.paragraph_format.space_after = Pt(1)
            qr = qp.add_run(f'Q{i}. {vq.get("question", "")}')
            qr.bold = True
            qr.font.size = Pt(11)
            qr.font.name = 'Times New Roman'
            ap2 = doc.add_paragraph()
            ap2.paragraph_format.left_indent = Cm(0.6)
            ap2.paragraph_format.space_after = Pt(5)
            ar2 = ap2.add_run(f'Ans. {vq.get("answer", "")}')
            ar2.font.size = Pt(11)
            ar2.font.name = 'Times New Roman'

    # ── Signatures ──
    doc.add_paragraph()
    sig_tbl = doc.add_table(rows=1, cols=2)
    sig_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER

    left_c = sig_tbl.cell(0, 0)
    lp = left_c.paragraphs[0]
    lr = lp.add_run('Student Signature\n\n _______________________')
    lr.font.size = Pt(11)
    lr.font.name = 'Times New Roman'

    right_c = sig_tbl.cell(0, 1)
    rp = right_c.paragraphs[0]
    rp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    rr = rp.add_run('Faculty / Teacher Signature\n\n _______________________')
    rr.font.size = Pt(11)
    rr.font.name = 'Times New Roman'

    doc.save(output_path)
    return output_path


# ─────────────────────────────────────────────
#  EDIT EXISTING DOCX
# ─────────────────────────────────────────────

def extract_docx_text(input_path: str) -> dict:
    """Extract all text and structure from an existing DOCX."""
    doc = Document(input_path)
    paragraphs_info = []
    full_text_parts = []

    for i, para in enumerate(doc.paragraphs):
        text = para.text.strip()
        if text:
            style_name = para.style.name
            paragraphs_info.append({
                'index': i,
                'text': text,
                'style': style_name,
                'is_heading': 'Heading' in style_name,
            })
            full_text_parts.append(text)

    # Also pull text from tables
    for tbl in doc.tables:
        for row in tbl.rows:
            row_parts = [c.text.strip() for c in row.cells if c.text.strip()]
            if row_parts:
                full_text_parts.extend(row_parts)

    full_text = '\n'.join(full_text_parts)
    return {
        'paragraphs': paragraphs_info,
        'full_text': full_text,
        'word_count': len(full_text.split()),
    }


def edit_existing_docx(input_path: str, edited_text: str, output_path: str) -> str:
    """
    Apply AI-edited content back into the DOCX, preserving run formatting.
    Paragraphs are matched line-by-line by position.
    """
    doc = Document(input_path)
    edited_lines = [l for l in edited_text.split('\n') if l.strip()]
    line_idx = 0

    for para in doc.paragraphs:
        if not para.text.strip():
            continue
        if line_idx >= len(edited_lines):
            break

        new_text = edited_lines[line_idx]
        line_idx += 1

        if not para.runs:
            para.add_run(new_text)
            continue

        # Snapshot first run's formatting
        first = para.runs[0]
        snap = {
            'size': first.font.size,
            'name': first.font.name,
            'bold': first.bold,
            'italic': first.italic,
        }
        try:
            snap['color'] = first.font.color.rgb
        except Exception:
            snap['color'] = None

        # Clear all runs
        for run in para.runs:
            run.text = ''

        # Write new text into first run with preserved formatting
        para.runs[0].text = new_text
        para.runs[0].font.size = snap['size']
        para.runs[0].font.name = snap['name']
        para.runs[0].bold = snap['bold']
        para.runs[0].italic = snap['italic']
        if snap['color']:
            try:
                para.runs[0].font.color.rgb = snap['color']
            except Exception:
                pass

    doc.save(output_path)
    return output_path
