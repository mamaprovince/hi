# -*- coding: utf-8 -*-
"""
简历 Word 文档导出
依赖 python-docx
"""
import os
from datetime import datetime
from typing import Any, Dict, List

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, RGBColor


def _set_run_style(run, size: int = 11, bold: bool = False,
                   color: tuple = (33, 33, 33), font_name: str = "微软雅黑"):
    """统一设置 run 样式（中英字体）"""
    run.font.name = font_name
    # 同步设置中文字体
    rPr = run._element.rPr
    if rPr is not None:
        rFonts = rPr.find(
            "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}rFonts"
        )
        if rFonts is None:
            from docx.oxml.ns import qn
            from docx.oxml import OxmlElement
            rFonts = OxmlElement("w:rFonts")
            rPr.append(rFonts)
        from docx.oxml.ns import qn
        rFonts.set(qn("w:eastAsia"), font_name)
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = RGBColor(*color)


def _add_section_heading(doc: Document, text: str):
    """添加分节标题"""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    _set_run_style(run, size=13, bold=True, color=(20, 60, 110))
    # 下划线
    p_format = p.paragraph_format
    p_format.left_indent = Pt(0)


def _add_normal(doc: Document, text: str, bold: bool = False, size: int = 11):
    """普通段落"""
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run(text or "")
    _set_run_style(run, size=size, bold=bold)


def _add_bullet(doc: Document, text: str, size: int = 11):
    """项目符号"""
    p = doc.add_paragraph(style="List Bullet")
    run = p.add_run(text or "")
    _set_run_style(run, size=size)


def export_resume_to_word(
    content: Dict[str, Any],
    output_dir: str,
    filename_prefix: str = "resume",
) -> str:
    """
    将结构化简历内容导出为 Word，返回绝对路径。
    content 期望字段:
      name, contact{phone,email,city}, summary,
      highlights[], educations[], work_experiences[],
      project_experiences[], skills[], self_evaluation
    """
    os.makedirs(output_dir, exist_ok=True)

    doc = Document()
    # 默认字体
    style = doc.styles["Normal"]
    style.font.name = "微软雅黑"
    style.font.size = Pt(11)

    # 标题：姓名
    name = content.get("name") or "求职者"
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run(name)
    _set_run_style(run, size=22, bold=True, color=(20, 60, 110))

    # 联系信息
    contact = content.get("contact") or {}
    contact_line = " | ".join(
        [v for v in [
            contact.get("phone"),
            contact.get("email"),
            contact.get("city"),
        ] if v]
    )
    if contact_line:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(contact_line)
        _set_run_style(run, size=10, color=(80, 80, 80))

    # 求职意向 / 概述
    summary = content.get("summary")
    if summary:
        _add_section_heading(doc, "求职意向")
        _add_normal(doc, summary)

    # 个人亮点
    highlights = content.get("highlights") or []
    if highlights:
        _add_section_heading(doc, "个人亮点")
        for h in highlights:
            _add_bullet(doc, str(h))

    # 教育背景
    educations: List[Dict] = content.get("educations") or []
    if educations:
        _add_section_heading(doc, "教育背景")
        for edu in educations:
            line = " | ".join([str(v) for v in [
                edu.get("school"),
                edu.get("degree"),
                edu.get("major"),
                f"{edu.get('start_date', '')} - {edu.get('end_date', '')}".strip(" -"),
            ] if v])
            _add_normal(doc, line, bold=True)
            if edu.get("description"):
                _add_normal(doc, edu["description"])

    # 工作/实习经历
    works: List[Dict] = content.get("work_experiences") or []
    if works:
        _add_section_heading(doc, "工作/实习经历")
        for w in works:
            head = " | ".join([str(v) for v in [
                w.get("company"),
                w.get("position"),
                f"{w.get('start_date', '')} - {w.get('end_date', '')}".strip(" -"),
            ] if v])
            _add_normal(doc, head, bold=True)
            if w.get("description"):
                _add_normal(doc, w["description"])
            for ach in (w.get("achievements") or []):
                _add_bullet(doc, str(ach))

    # 项目经历
    projects: List[Dict] = content.get("project_experiences") or []
    if projects:
        _add_section_heading(doc, "项目经历")
        for proj in projects:
            head = " | ".join([str(v) for v in [
                proj.get("name"),
                proj.get("role"),
                f"{proj.get('start_date', '')} - {proj.get('end_date', '')}".strip(" -"),
            ] if v])
            _add_normal(doc, head, bold=True)
            if proj.get("tech_stack"):
                _add_normal(doc, f"技术栈：{proj['tech_stack']}")
            if proj.get("description"):
                _add_normal(doc, proj["description"])
            for ach in (proj.get("achievements") or []):
                _add_bullet(doc, str(ach))

    # 技能
    skills = content.get("skills") or []
    if skills:
        _add_section_heading(doc, "专业技能")
        for s in skills:
            if isinstance(s, dict):
                line = f"{s.get('name', '')}"
                if s.get("level"):
                    line += f"（{s['level']}）"
            else:
                line = str(s)
            _add_bullet(doc, line)

    # 自我评价
    self_eval = content.get("self_evaluation")
    if self_eval:
        _add_section_heading(doc, "自我评价")
        _add_normal(doc, self_eval)

    # 文件名
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_name = "".join(c for c in name if c.isalnum() or c in "_-")
    filename = f"{filename_prefix}_{safe_name}_{timestamp}.docx"
    abs_path = os.path.join(output_dir, filename)
    doc.save(abs_path)
    return abs_path
