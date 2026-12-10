"""Markdown -> Telegram HTML renderer with block-safe chunking.

Converts Antigravity's Markdown responses (headings, bold/italic, inline code,
fenced code blocks with language syntax, file:/// links, HTTP links, GitHub
alerts, blockquotes, lists, and tables) into crisp Telegram HTML so responses
read closely to Antigravity's native UI on both mobile and desktop.
"""

from __future__ import annotations

import html
import re
from typing import Any

DEFAULT_MAX_HTML_LEN = 3900

_FENCE_OPEN_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})\s*([A-Za-z0-9_+#.-]*)\s*$")
_HEADING_RE = re.compile(r"^ {0,3}(#{1,6})\s+(.*)$")
_HR_RE = re.compile(r"^ {0,3}(?:[-*_]\s*){3,}$")
_TABLE_SEP_RE = re.compile(r"^\s*\|?(?:\s*:?-{2,}:?\s*\|)+\s*:?-{2,}:?\s*\|?\s*$")
_BULLET_RE = re.compile(r"^(\s*)[-*+]\s+(.*)$")
_CHECKBOX_RE = re.compile(r"^\[([ xX])\]\s+(.*)$")
_ORDERED_RE = re.compile(r"^(\s*)(\d+)[.)]\s+(.*)$")
_ALERT_RE = re.compile(r"^\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*(.*)$", re.IGNORECASE)

_INLINE_CODE_RE = re.compile(r"(`+)([^`]+?)\1")
_MD_LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
_BOLD_ITALIC_RE = re.compile(r"\*\*\*(.+?)\*\*\*")
_BOLD_STAR_RE = re.compile(r"\*\*(.+?)\*\*")
_BOLD_UNDER_RE = re.compile(r"(?<!\w)__(.+?)__(?!\w)")
_STRIKE_RE = re.compile(r"~~(.+?)~~")
_ITALIC_STAR_RE = re.compile(r"(?<!\*)\*(?!\s)(.+?)(?<!\s)\*(?!\*)")

_ALERT_LABELS: dict[str, str] = {
    "NOTE": "ℹ️ <b>Lưu ý</b>",
    "TIP": "💡 <b>Mẹo</b>",
    "IMPORTANT": "📌 <b>Quan trọng</b>",
    "WARNING": "⚠️ <b>Cảnh báo</b>",
    "CAUTION": "🚨 <b>Cẩn trọng</b>",
}


def _strip_tag(inner_html: str, tag: str) -> str:
    return re.sub(rf"</?{tag}>", "", inner_html)


def _wrap_bold(inner_html: str) -> str:
    """Wrap HTML in <b>...</b> without producing invalid nested <b> tags."""
    return f"<b>{_strip_tag(inner_html, 'b')}</b>"


def format_inline_html(text: str) -> str:
    """Convert inline Markdown formatting into safe Telegram HTML."""
    if not text:
        return ""

    placeholders: list[str] = []

    def _stash(rendered_html: str) -> str:
        idx = len(placeholders)
        placeholders.append(rendered_html)
        return f"\x00PH{idx}\x00"

    def _restore(s: str) -> str:
        out = s
        for _ in range(3):
            if "\x00PH" not in out:
                break
            for idx, value in enumerate(placeholders):
                out = out.replace(f"\x00PH{idx}\x00", value)
        return out

    # 1. Protect inline code spans first so inner symbols (*, _, <, >) stay untouched
    def _replace_code(match: re.Match[str]) -> str:
        code_inner = html.escape(match.group(2), quote=False)
        return _stash(f"<code>{code_inner}</code>")

    working = _INLINE_CODE_RE.sub(_replace_code, text)

    # 2. Extract Markdown links before escaping HTML so URLs stay clean
    def _replace_link(match: re.Match[str]) -> str:
        raw_label = match.group(1).strip()
        raw_url = match.group(2).strip()
        low_url = raw_url.lower()

        label_html = _format_inline_styles_escaped(raw_label, placeholders)

        if low_url.startswith(("http://", "https://")):
            safe_url = html.escape(raw_url, quote=True)
            return _stash(f'<a href="{safe_url}">{_restore(label_html)}</a>')
        if low_url.startswith(("file://", "conversation://")):
            # Telegram does not support clickable file:// URLs; show clean single <code> pill
            plain_label = re.sub(r"<[^>]+>", "", _restore(label_html)).strip() or html.escape(raw_label, quote=False)
            return _stash(f"<code>{plain_label}</code>")
        return _stash(_restore(label_html))

    working = _MD_LINK_RE.sub(_replace_link, working)

    # 3. Escape remaining HTML and apply bold / italic / strikethrough
    working = _format_inline_styles_escaped(working, placeholders)

    # 4. Restore stashed placeholders
    return _restore(working)


def _format_inline_styles_escaped(segment: str, _placeholders: list[str]) -> str:
    escaped = html.escape(segment, quote=False)
    escaped = _BOLD_ITALIC_RE.sub(r"<b><i>\1</i></b>", escaped)
    escaped = _BOLD_STAR_RE.sub(r"<b>\1</b>", escaped)
    escaped = _BOLD_UNDER_RE.sub(r"<b>\1</b>", escaped)
    escaped = _STRIKE_RE.sub(r"<s>\1</s>", escaped)
    escaped = _ITALIC_STAR_RE.sub(r"<i>\1</i>", escaped)
    return escaped


def _split_table_row(line: str) -> list[str]:
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    cells = re.split(r"(?<!\\)\|", stripped)
    return [c.replace(r"\|", "|").strip() for c in cells]


def _render_table_block(header_line: str, row_lines: list[str]) -> str:
    headers = _split_table_row(header_line)
    rows = [_split_table_row(r) for r in row_lines if r.strip()]
    if not headers:
        return format_inline_html(header_line)

    num_cols = len(headers)
    rendered_parts: list[str] = []

    if num_cols == 2:
        h0 = format_inline_html(headers[0])
        h1 = format_inline_html(headers[1])
        rendered_parts.append(_wrap_bold(f"{h0} — {h1}"))
        for row in rows:
            c0 = format_inline_html(row[0] if len(row) > 0 else "")
            c1 = format_inline_html(row[1] if len(row) > 1 else "")
            rendered_parts.append(f"• {_wrap_bold(c0 + ':')} {c1}" if c1 else f"• {c0}")
    else:
        for row in rows:
            padded = row + [""] * max(0, num_cols - len(row))
            primary = format_inline_html(padded[0])
            card_lines = [_wrap_bold(f"▸ {primary}")]
            for col_idx in range(1, num_cols):
                val = padded[col_idx].strip()
                if not val or val in ("—", "-"):
                    continue
                h_lbl = _strip_tag(format_inline_html(headers[col_idx]), "i")
                v_html = format_inline_html(val)
                card_lines.append(f"  • <i>{h_lbl}:</i> {v_html}")
            rendered_parts.append("\n".join(card_lines))

    inner = "\n\n".join(rendered_parts) if num_cols > 2 else "\n".join(rendered_parts)
    if len(rows) >= 7 or len(inner) > 1400:
        return f"<blockquote expandable>{inner}</blockquote>"
    return f"<blockquote>{inner}</blockquote>"


def _render_blockquote_block(raw_lines: list[str]) -> str:
    cleaned: list[str] = []
    for line in raw_lines:
        stripped = re.sub(r"^ {0,3}>\s?", "", line)
        cleaned.append(stripped)

    if cleaned:
        alert_m = _ALERT_RE.match(cleaned[0].strip())
        if alert_m:
            kind = alert_m.group(1).upper()
            rest = alert_m.group(2).strip()
            badge = _ALERT_LABELS.get(kind, f"<b>{kind}</b>")
            first = f"{badge}: {format_inline_html(rest)}" if rest else badge
            body_lines = [first] + [format_inline_html(x) for x in cleaned[1:]]
            inner = "\n".join(body_lines).strip()
            return f"<blockquote>{inner}</blockquote>"

    inner = "\n".join(format_inline_html(x) for x in cleaned).strip()
    if len(inner) > 1400:
        return f"<blockquote expandable>{inner}</blockquote>"
    return f"<blockquote>{inner}</blockquote>"


def _render_code_blocks(lang: str, code_lines: list[str], max_len: int) -> list[str]:
    clean_lang = re.sub(r"[^A-Za-z0-9_+-]", "", lang or "").lower()
    open_tag = f'<pre><code class="language-{clean_lang}">' if clean_lang else "<pre>"
    close_tag = "</code></pre>" if clean_lang else "</pre>"
    budget = max(400, max_len - len(open_tag) - len(close_tag) - 32)

    escaped_lines = [html.escape(line, quote=False) for line in code_lines]
    blocks: list[str] = []
    cur: list[str] = []
    cur_len = 0

    for line in escaped_lines:
        # Handle single ultra-long line safely
        while len(line) > budget:
            if cur:
                blocks.append(f"{open_tag}{chr(10).join(cur)}{close_tag}")
                cur = []
                cur_len = 0
            blocks.append(f"{open_tag}{line[:budget]}{close_tag}")
            line = line[budget:]

        add_len = len(line) + (1 if cur else 0)
        if cur and cur_len + add_len > budget:
            blocks.append(f"{open_tag}{chr(10).join(cur)}{close_tag}")
            cur = [line]
            cur_len = len(line)
        else:
            cur.append(line)
            cur_len += add_len

    if cur or not blocks:
        blocks.append(f"{open_tag}{chr(10).join(cur)}{close_tag}")
    return blocks


def _render_list_line(line: str) -> str | None:
    m_bul = _BULLET_RE.match(line)
    if m_bul:
        indent = m_bul.group(1)
        body = m_bul.group(2).strip()
        cb = _CHECKBOX_RE.match(body)
        if cb:
            icon = "☑️" if cb.group(1).lower() == "x" else "⬜"
            return f"{'  ' if len(indent) >= 2 else ''}{icon} {format_inline_html(cb.group(2))}"
        bullet = "  ◦" if len(indent) >= 2 else "•"
        return f"{bullet} {format_inline_html(body)}"

    m_ord = _ORDERED_RE.match(line)
    if m_ord:
        indent = m_ord.group(1)
        num = m_ord.group(2)
        body = m_ord.group(3).strip()
        prefix = "  " if len(indent) >= 2 else ""
        return f"{prefix}<b>{num}.</b> {format_inline_html(body)}"
    return None


def markdown_to_html_blocks(markdown_text: str, max_len: int = DEFAULT_MAX_HTML_LEN) -> list[str]:
    """Parse Markdown into a list of self-contained valid Telegram HTML blocks."""
    lines = (markdown_text or "").replace("\r\n", "\n").replace("\r", "\n").split("\n")
    n = len(lines)
    i = 0
    blocks: list[str] = []
    para_buf: list[str] = []

    def _flush_para() -> None:
        if not para_buf:
            return
        rendered = "\n".join(para_buf).strip()
        if rendered:
            blocks.append(rendered)
        para_buf.clear()

    while i < n:
        line = lines[i]
        stripped = line.strip()

        # Blank line separates paragraphs/blocks
        if not stripped:
            _flush_para()
            i += 1
            continue

        # 1. Fenced code block
        fence_m = _FENCE_OPEN_RE.match(line)
        if fence_m:
            _flush_para()
            fence_marker = fence_m.group(1)
            lang = fence_m.group(2)
            close_re = re.compile(rf"^ {{0,3}}{re.escape(fence_marker[0])}{{{len(fence_marker)},}}\s*$")
            code_lines: list[str] = []
            i += 1
            while i < n and not close_re.match(lines[i]):
                code_lines.append(lines[i])
                i += 1
            if i < n:
                i += 1  # consume closing fence
            blocks.extend(_render_code_blocks(lang, code_lines, max_len=max_len))
            continue

        # 2. Horizontal rule
        if _HR_RE.match(line):
            _flush_para()
            blocks.append("───────────────")
            i += 1
            continue

        # 3. Heading
        head_m = _HEADING_RE.match(line)
        if head_m:
            _flush_para()
            level = len(head_m.group(1))
            title_html = format_inline_html(head_m.group(2).strip())
            if level == 1:
                blocks.append(f"📌 {_wrap_bold(title_html)}")
            elif level == 2:
                blocks.append(_wrap_bold(f"▌ {title_html}"))
            elif level == 3:
                blocks.append(_wrap_bold(f"▸ {title_html}"))
            else:
                blocks.append(_wrap_bold(title_html))
            i += 1
            continue

        # 4. Blockquote / GitHub alert
        if stripped.startswith(">"):
            _flush_para()
            q_lines: list[str] = []
            while i < n and lines[i].lstrip().startswith(">"):
                q_lines.append(lines[i])
                i += 1
            blocks.append(_render_blockquote_block(q_lines))
            continue

        # 5. Markdown Table (header row + separator row)
        if "|" in line and i + 1 < n and _TABLE_SEP_RE.match(lines[i + 1]):
            _flush_para()
            header_line = line
            i += 2  # skip header and separator
            row_lines: list[str] = []
            while i < n and lines[i].strip() and "|" in lines[i]:
                row_lines.append(lines[i])
                i += 1
            blocks.append(_render_table_block(header_line, row_lines))
            continue

        # 6. List item (group consecutive list lines into one cohesive block)
        list_rendered = _render_list_line(line)
        if list_rendered is not None:
            para_buf.append(list_rendered)
            i += 1
            continue

        # 7. Normal paragraph line
        para_buf.append(format_inline_html(line))
        i += 1

    _flush_para()
    return blocks


def _split_oversized_html_block(block: str, max_len: int) -> list[str]:
    """Split a single HTML block exceeding max_len while preserving outer wrapper tags."""
    if len(block) <= max_len:
        return [block]

    # Detect outer wrapper tag like <blockquote>...</blockquote> or <blockquote expandable>...</blockquote>
    wrap_open = ""
    wrap_close = ""
    inner = block
    m_bq = re.match(r"^(<blockquote(?:\s+expandable)?>)(.*)(</blockquote>)$", block, re.DOTALL)
    if m_bq:
        wrap_open, inner, wrap_close = m_bq.group(1), m_bq.group(2), m_bq.group(3)

    budget = max(400, max_len - len(wrap_open) - len(wrap_close) - 16)
    parts: list[str] = []
    cur_lines: list[str] = []
    cur_len = 0

    for line in inner.split("\n"):
        if len(line) > budget:
            if cur_lines:
                parts.append(f"{wrap_open}{chr(10).join(cur_lines)}{wrap_close}")
                cur_lines = []
                cur_len = 0
            # Fall back to plain escaped split if an individual formatted line is gigantic
            plain_line = html.escape(re.sub(r"<[^>]+>", "", line), quote=False)
            for pos in range(0, len(plain_line), budget):
                parts.append(f"{wrap_open}{plain_line[pos : pos + budget]}{wrap_close}")
            continue
        add_len = len(line) + (1 if cur_lines else 0)
        if cur_lines and cur_len + add_len > budget:
            parts.append(f"{wrap_open}{chr(10).join(cur_lines)}{wrap_close}")
            cur_lines = [line]
            cur_len = len(line)
        else:
            cur_lines.append(line)
            cur_len += add_len

    if cur_lines:
        parts.append(f"{wrap_open}{chr(10).join(cur_lines)}{wrap_close}")
    return parts or [block[:max_len]]


def render_telegram_html_chunks(
    markdown_text: str,
    *,
    header_html: str = "",
    max_len: int = DEFAULT_MAX_HTML_LEN,
) -> list[str]:
    """Render Markdown to 1+ Telegram HTML chunks, every chunk <= max_len and tag-valid."""
    blocks = markdown_to_html_blocks(markdown_text, max_len=max_len - 40)
    if not blocks:
        base = header_html.strip() or "(Trống)"
        return [base]

    # Expand any single oversized block cleanly
    safe_blocks: list[str] = []
    for b in blocks:
        safe_blocks.extend(_split_oversized_html_block(b, max_len=max_len - 40))

    if header_html.strip():
        safe_blocks = [header_html.strip(), *safe_blocks]

    chunks: list[str] = []
    cur: list[str] = []
    cur_len = 0
    sep = "\n\n"
    effective_max = max_len - 24  # leave room for [1/N] prefix when multi-part

    for block in safe_blocks:
        add_len = len(block) + (len(sep) if cur else 0)
        if cur and cur_len + add_len > effective_max:
            chunks.append(sep.join(cur))
            cur = [block]
            cur_len = len(block)
        else:
            cur.append(block)
            cur_len += add_len
    if cur:
        chunks.append(sep.join(cur))

    if len(chunks) > 1:
        total = len(chunks)
        chunks = [f"<i>[{idx + 1}/{total}]</i>\n{chunk}" for idx, chunk in enumerate(chunks)]
    return chunks


def markdown_to_clean_plain(markdown_text: str) -> str:
    """Fallback clean plain-text cleaner if Telegram ever rejects HTML."""
    text = (markdown_text or "").replace("\r\n", "\n")
    text = re.sub(r"\[([^\]]+)\]\(file:///[^)]+\)", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r"\1 (\2)", text)
    text = re.sub(r"^ {0,3}#{1,6}\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"^ {0,3}[-*+]\s+", "• ", text, flags=re.MULTILINE)
    return text.strip()
