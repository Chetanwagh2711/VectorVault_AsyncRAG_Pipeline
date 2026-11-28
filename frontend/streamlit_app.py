"""
VectorVault - Scalable Document Intelligence
Obsidian & Champagne Gold Enterprise UI
Run: streamlit run frontend/streamlit_app.py
"""

import html
import math
import time
import requests
import streamlit as st


# =============================================================================
# STREAMLIT CONFIGURATION
# =============================================================================

st.set_page_config(
    page_title="VectorVault | Scalable Document Intelligence",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =============================================================================
# API CONFIGURATION
# =============================================================================

try:
    API_BASE_URL = st.secrets["API_BASE_URL"].rstrip("/")
    API_SECRET = st.secrets["API_SECRET"]

except (KeyError, FileNotFoundError):
    API_BASE_URL = ""
    API_SECRET = ""


def get_api_headers():
    """Return authentication headers for backend requests."""
    if not API_SECRET:
        raise RuntimeError("API_SECRET is missing from Streamlit Secrets.")

    return {"X-API-Key": API_SECRET}


# =============================================================================
# SESSION STATE
# =============================================================================

if "page" not in st.session_state:
    st.session_state.page = "Overview"

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None

if "upload_logs" not in st.session_state:
    st.session_state.upload_logs = []

if "uploader_version" not in st.session_state:
    st.session_state.uploader_version = 0

if "eval_result" not in st.session_state:
    st.session_state.eval_result = None


# =============================================================================
# SAFE HTML RENDERER
# =============================================================================

def render_html(markup):
    """Strip leading indentation before rendering HTML."""
    cleaned = "\n".join(
        line.strip()
        for line in markup.splitlines()
        if line.strip()
    )
    st.markdown(cleaned, unsafe_allow_html=True)


# =============================================================================
# CUSTOM CSS
# =============================================================================

bottom_bar_css = (
    """
    [data-testid="stBottom"],
    [data-testid="stBottom"] > div,
    [data-testid="stBottomBlockContainer"] {
        background: #08090D !important;
        background-color: #08090D !important;
        border-top: none !important;
    }
    """
    if st.session_state.page == "AI Assistant"
    else """
    [data-testid="stBottom"],
    [data-testid="stBottomBlockContainer"] {
        display: none !important;
    }
    """
)

CUSTOM_CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

:root {{
    --bg-main: #08090D;
    --bg-sidebar: #0C0E14;
    --bg-card: #12151E;
    --bg-card-elevated: #171B26;
    --border-subtle: rgba(226, 185, 59, 0.16);
    --border-strong: rgba(226, 185, 59, 0.48);
    --text-bright: #F8FAFC;
    --text-body: #E2E8F0;
    --text-muted: #94A3B8;
    --gold: #E2B93B;
    --gold-light: #F6E299;
    --gold-deep: #B5891C;
}}

html, body, .stApp, [class*="css"] {{
    font-family: 'Inter', sans-serif !important;
    color: var(--text-body) !important;
}}

.stApp {{
    background-color: var(--bg-main) !important;
    background-image:
        radial-gradient(circle at 12% 0%, rgba(226,185,59,0.09), transparent 42%),
        radial-gradient(circle at 88% 8%, rgba(181,137,28,0.07), transparent 38%) !important;
}}

#MainMenu, footer, .stDeployButton,
[data-testid="stToolbar"],
[data-testid="stDecoration"] {{
    display: none !important;
}}

/* FIX: Keep Streamlit header tall enough for sidebar controls. */

header[data-testid="stHeader"] {{
    background: rgba(8, 9, 13, 0.96) !important;
    height: 3.5rem !important;
    min-height: 3.5rem !important;
    visibility: visible !important;
    display: flex !important;
    opacity: 1 !important;
    z-index: 999999 !important;
}}

/* FIX: Keep sidebar expand/collapse controls visible. */

button[data-testid="stSidebarCollapseButton"],
button[data-testid="stSidebarExpandButton"],
[data-testid="stSidebarCollapsedControl"] {{
    display: flex !important;
    visibility: visible !important;
    opacity: 1 !important;
    pointer-events: auto !important;
    color: #E2B93B !important;
    z-index: 999999 !important;
}}

[data-testid="stSidebarCollapsedControl"] button {{
    visibility: visible !important;
    opacity: 1 !important;
    color: #E2B93B !important;
    background: #0C0E14 !important;
    border: 1px solid rgba(226,185,59,0.35) !important;
    border-radius: 8px !important;
}}

header[data-testid="stHeader"] button {{
    color: #E2B93B !important;
    visibility: visible !important;
    opacity: 1 !important;
}}

.block-container {{
    padding: 2rem 2.5rem 4.5rem 2.5rem !important;
    max-width: 1300px !important;
}}

[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li,
[data-testid="stMarkdownContainer"] span,
[data-testid="stMarkdownContainer"] strong {{
    color: var(--text-body) !important;
}}

[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] label {{
    color: var(--gold-light) !important;
    font-weight: 500 !important;
    font-size: 0.88rem !important;
}}

[data-testid="stMarkdownContainer"] code {{
    background: rgba(226,185,59,0.14) !important;
    color: var(--gold-light) !important;
    padding: 0.12rem 0.4rem !important;
    border-radius: 5px !important;
}}

[data-testid="stCaptionContainer"] p {{
    color: var(--text-muted) !important;
}}

/* SIDEBAR */

section[data-testid="stSidebar"] {{
    background-color: var(--bg-sidebar) !important;
    border-right: 1px solid var(--border-subtle) !important;
    min-width: 250px !important;
}}

section[data-testid="stSidebar"] > div {{
    background-color: var(--bg-sidebar) !important;
}}

section[data-testid="stSidebar"] .stButton > button {{
    width: 100%;
    display: flex;
    justify-content: flex-start !important;
    text-align: left !important;
    background: transparent !important;
    color: var(--text-muted) !important;
    border: 1px solid transparent !important;
    border-radius: 10px !important;
    padding: 0.6rem 0.9rem !important;
    font-weight: 500 !important;
}}

section[data-testid="stSidebar"] .stButton > button:hover {{
    background: rgba(226,185,59,0.07) !important;
    color: var(--text-bright) !important;
    border-color: var(--border-subtle) !important;
}}

section[data-testid="stSidebar"] .stButton > button[kind="primary"] {{
    background: linear-gradient(90deg, rgba(226,185,59,0.2), rgba(181,137,28,0.1)) !important;
    color: var(--gold-light) !important;
    border: 1px solid var(--border-strong) !important;
    font-weight: 600 !important;
}}

/* BRAND */

.brand-wrap {{
    padding-bottom: 1rem;
    margin-bottom: 1rem;
    border-bottom: 1px solid var(--border-subtle);
}}

.brand-row {{
    display: flex;
    align-items: center;
    gap: 11px;
}}

.brand-name {{
    font-size: 1.25rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    background: linear-gradient(90deg,#FFFBEB,#F6E299,#E2B93B);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}}

.brand-tag {{
    font-size: 0.72rem;
    color: var(--gold);
    font-weight: 500;
}}

.brand-desc {{
    font-size: 0.76rem;
    color: var(--text-muted);
    line-height: 1.45;
    margin-top: 0.65rem;
}}

/* HEADINGS */

.page-title {{
    font-size: 1.9rem;
    font-weight: 700;
    letter-spacing: -0.025em;
    background: linear-gradient(90deg,#FFFFFF,#F6E299,#E2B93B);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.25rem;
}}

.page-sub {{
    color: var(--text-muted);
    font-size: 0.92rem;
    margin-bottom: 1.4rem;
    line-height: 1.5;
}}

/* CARDS */

.stat-card {{
    background: var(--bg-card);
    border: 1px solid var(--border-subtle);
    border-radius: 14px;
    padding: 1.2rem 1.3rem;
    box-shadow: 0 6px 20px rgba(0,0,0,0.4);
    transition: 0.2s ease;
    height: 100%;
}}

.stat-card:hover {{
    border-color: var(--border-strong);
    transform: translateY(-2px);
}}

.stat-label {{
    font-size: 0.8rem;
    color: var(--text-muted);
    font-weight: 500;
}}

.stat-value {{
    font-size: 2rem;
    font-weight: 700;
    color: var(--gold-light);
    margin-top: 0.3rem;
}}

.stat-hint {{
    font-size: 0.74rem;
    color: #94A3B8;
    margin-top: 0.25rem;
    line-height: 1.4;
}}

.score-bar-track {{
    width: 100%;
    height: 7px;
    background: rgba(255, 255, 255, 0.08);
    border-radius: 999px;
    overflow: hidden;
    margin: 0.65rem 0 0.55rem 0;
}}

.score-bar-fill {{
    height: 100%;
    background: linear-gradient(90deg, #B5891C, #E2B93B, #F6E299);
    border-radius: 999px;
}}

.panel {{
    background: var(--bg-card);
    border: 1px solid var(--border-subtle);
    border-radius: 14px;
    padding: 1.25rem;
    margin-bottom: 1rem;
}}

.panel-title {{
    font-size: 1rem;
    font-weight: 600;
    color: var(--text-bright);
    margin-bottom: 0.8rem;
}}

.staged-row {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    background: var(--bg-card);
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
    padding: 0.65rem 0.95rem;
    margin-bottom: 0.45rem;
}}

/* TABLE */

.doc-table-wrap {{
    overflow-x: auto;
    border-radius: 12px;
    border: 1px solid var(--border-subtle);
    background: var(--bg-card);
}}

.doc-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 0.85rem;
}}

.doc-table th {{
    text-align: left;
    padding: 0.8rem 1rem;
    font-size: 0.71rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--gold);
    background: rgba(226,185,59,0.06);
    border-bottom: 1px solid var(--border-subtle);
}}

.doc-table td {{
    padding: 0.82rem 1rem;
    color: var(--text-bright);
    border-bottom: 1px solid rgba(255,255,255,0.05);
}}

.doc-table tr:hover td {{
    background: rgba(226,185,59,0.05);
}}

.mono {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.79rem;
    color: #CBD5E1;
}}

/* BADGES */

.badge {{
    display: inline-block;
    padding: 0.22rem 0.65rem;
    border-radius: 999px;
    font-size: 0.7rem;
    font-weight: 600;
    font-family: 'JetBrains Mono', monospace;
}}

.badge-completed {{
    background: rgba(16,185,129,0.16);
    color: #34D399;
    border: 1px solid rgba(16,185,129,0.4);
}}

.badge-processing {{
    background: rgba(56,189,248,0.16);
    color: #38BDF8;
    border: 1px solid rgba(56,189,248,0.4);
}}

.badge-queued {{
    background: rgba(226,185,59,0.16);
    color: #F6E299;
    border: 1px solid rgba(226,185,59,0.45);
}}

.badge-failed {{
    background: rgba(239,68,68,0.16);
    color: #F87171;
    border: 1px solid rgba(239,68,68,0.4);
}}

.type-pill {{
    background: rgba(255,255,255,0.06);
    color: var(--gold-light);
    border: 1px solid var(--border-subtle);
    padding: 0.16rem 0.5rem;
    border-radius: 6px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.71rem;
}}

/* BUTTONS */

.stMain .stButton > button {{
    background: var(--bg-card-elevated) !important;
    color: var(--text-bright) !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: 10px !important;
    font-weight: 500 !important;
    padding: 0.5rem 1rem !important;
}}

.stMain .stButton > button:hover {{
    border-color: var(--border-strong) !important;
    background: #1E2332 !important;
    color: var(--gold-light) !important;
}}

.stMain .stButton > button[kind="primary"] {{
    background: linear-gradient(135deg,#F6E299,#E2B93B,#B5891C) !important;
    border: none !important;
    color: #08090D !important;
    font-weight: 600 !important;
    box-shadow: 0 4px 16px rgba(226,185,59,0.25);
}}

/* FILE UPLOADER */

[data-testid="stFileUploader"] {{
    background: var(--bg-card) !important;
    border: 1.5px dashed var(--border-strong) !important;
    border-radius: 14px !important;
    padding: 1.1rem !important;
}}

[data-testid="stFileUploaderDropzone"] {{
    background: #0E1118 !important;
    border-radius: 10px !important;
    padding: 1.25rem !important;
}}

[data-testid="stFileUploaderDropzone"] button {{
    background: rgba(226,185,59,0.14) !important;
    color: var(--gold-light) !important;
    border: 1px solid var(--border-strong) !important;
    border-radius: 8px !important;
}}

[data-testid="stFileUploaderFile"] {{
    background: var(--bg-card-elevated) !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: 8px !important;
    color: var(--text-bright) !important;
}}

/* INPUTS */

[data-baseweb="select"] > div,
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea {{
    background-color: var(--bg-card-elevated) !important;
    border: 1px solid var(--border-subtle) !important;
    color: var(--text-bright) !important;
    border-radius: 10px !important;
}}

[data-testid="stTextArea"] textarea:focus,
[data-testid="stTextInput"] input:focus {{
    border-color: var(--border-strong) !important;
    box-shadow: 0 0 0 1px rgba(226, 185, 59, 0.35) !important;
}}

[data-testid="stTextArea"] textarea::placeholder {{
    color: var(--text-muted) !important;
}}

/* CHAT */

[data-testid="stChatMessage"] {{
    background: var(--bg-card) !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: 14px !important;
    padding: 1.1rem 1.3rem !important;
    margin-bottom: 0.85rem !important;
}}

[data-testid="stExpander"] {{
    background: #0D0F16 !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: 10px !important;
    margin-top: 0.6rem !important;
}}

[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary p {{
    color: var(--gold-light) !important;
}}

{bottom_bar_css}

[data-testid="stChatInput"],
[data-testid="stChatInput"] > div {{
    background: var(--bg-card) !important;
    border: 1px solid var(--border-strong) !important;
    border-radius: 14px !important;
}}

[data-testid="stChatInput"] textarea {{
    color: var(--text-bright) !important;
    background: transparent !important;
}}

[data-testid="stChatInputSubmitButton"] {{
    background: rgba(226,185,59,0.18) !important;
    color: var(--gold-light) !important;
    border-radius: 10px !important;
}}

.chat-empty {{
    text-align: center;
    padding: 2.5rem 1rem 1.5rem 1rem;
    max-width: 680px;
    margin: 0 auto;
}}

.source-item {{
    background: rgba(226,185,59,0.07);
    border: 1px solid rgba(226,185,59,0.22);
    border-radius: 8px;
    padding: 0.65rem 0.9rem;
    margin-bottom: 0.45rem;
    color: var(--text-bright);
    font-size: 0.84rem;
}}
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# =============================================================================
# VECTORVAULT LOGO
# =============================================================================

VECTORVAULT_LOGO = (
    '<svg width="40" height="40" viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<defs><linearGradient id="vvGold" x1="4" y1="4" x2="36" y2="36">'
    '<stop offset="0%" stop-color="#FFFBEB"/>'
    '<stop offset="45%" stop-color="#E2B93B"/>'
    '<stop offset="100%" stop-color="#9A7214"/>'
    '</linearGradient></defs>'
    '<rect x="1" y="1" width="38" height="38" rx="10" fill="#0B0D12" stroke="url(#vvGold)" stroke-width="1.5"/>'
    '<polygon points="20,6.5 31.5,13.2 31.5,26.8 20,33.5 8.5,26.8 8.5,13.2" '
    'stroke="url(#vvGold)" stroke-width="1.5" fill="rgba(226,185,59,0.08)"/>'
    '<polyline points="14,16 20,25.5 26,16" stroke="#F8FAFC" stroke-width="2.2" '
    'stroke-linecap="round" stroke-linejoin="round"/>'
    '<circle cx="20" cy="12" r="2" fill="#F6E299"/>'
    '</svg>'
)


# =============================================================================
# BACKEND API FUNCTIONS
# =============================================================================

def check_backend_health():
    try:
        if not API_BASE_URL or not API_SECRET:
            return False, "Backend URL or API secret is missing from Streamlit Secrets."

        res = requests.get(
            f"{API_BASE_URL}/health",
            headers=get_api_headers(),
            timeout=10
        )
        res.raise_for_status()
        return True, None

    except requests.RequestException as err:
        return False, f"Backend connection failed: {err}"

    except RuntimeError as err:
        return False, str(err)


def fetch_documents():
    try:
        res = requests.get(
            f"{API_BASE_URL}/documents",
            headers=get_api_headers(),
            timeout=10
        )
        res.raise_for_status()
        return res.json().get("documents", []), None

    except (requests.RequestException, RuntimeError) as err:
        return [], f"Failed to load documents: {err}"


def upload_single_document(uploaded_file):
    try:
        files = {
            "file": (
                uploaded_file.name,
                uploaded_file.getvalue(),
                uploaded_file.type or "application/octet-stream",
            )
        }

        res = requests.post(
            f"{API_BASE_URL}/upload",
            files=files,
            headers=get_api_headers(),
            timeout=60
        )

        if res.ok:
            return True, "Queued for background indexing"

        return False, f"HTTP {res.status_code}: {res.text[:140]}"

    except (requests.RequestException, RuntimeError) as err:
        return False, str(err)


def ask_rag_question(question):
    try:
        res = requests.post(
            f"{API_BASE_URL}/ask",
            json={"question": question},
            headers=get_api_headers(),
            timeout=90
        )
        res.raise_for_status()

        data = res.json()

        return (
            data.get("answer", "No answer returned."),
            data.get("sources") or [],
            None
        )

    except (requests.RequestException, RuntimeError) as err:
        return None, [], f"Request failed: {err}"


def evaluate_rag(question, reference_answer):
    """Send question and reference answer to RAGAS evaluation endpoint."""
    try:
        res = requests.post(
            f"{API_BASE_URL}/evaluate",
            json={
                "question": question,
                "reference_answer": reference_answer
            },
            headers=get_api_headers(),
            timeout=300
        )
        res.raise_for_status()
        return res.json(), None

    except (requests.RequestException, RuntimeError) as err:
        return None, str(err)


# =============================================================================
# FORMATTING HELPERS
# =============================================================================

def format_size(num_bytes):
    if num_bytes < 1024 * 1024:
        return f"{num_bytes / 1024:.1f} KB"
    return f"{num_bytes / (1024 * 1024):.2f} MB"


def get_status_counts(documents):
    counts = {
        "total": len(documents),
        "completed": 0,
        "processing": 0,
        "queued": 0,
        "failed": 0,
        "chunks": 0
    }

    for doc in documents:
        status = str(doc.get("status", "")).lower()

        if status in counts:
            counts[status] += 1

        chunks = doc.get("total_chunks")

        if isinstance(chunks, (int, float)):
            counts["chunks"] += int(chunks)

    counts["pending"] = counts["queued"] + counts["processing"]
    return counts


def status_badge(status):
    s = str(status or "unknown").upper()

    css_map = {
        "COMPLETED": "badge-completed",
        "PROCESSING": "badge-processing",
        "QUEUED": "badge-queued",
        "FAILED": "badge-failed",
    }

    return (
        f'<span class="badge {css_map.get(s, "badge-queued")}">'
        f'{html.escape(s)}</span>'
    )


def build_documents_table(documents, show_sections=False):
    rows = []

    for doc in documents:
        name = html.escape(str(doc.get("filename", "Untitled")))
        ftype = html.escape(str(doc.get("file_type", "-")).upper())

        date_str = html.escape(
            str(doc.get("uploaded_at", "-"))[:19].replace("T", " ")
        )

        status_raw = str(doc.get("status", "unknown"))
        badge = status_badge(status_raw)

        err_msg = doc.get("error_message")

        err_html = (
            f'<div style="color:#F87171;font-size:0.74rem;margin-top:3px;">'
            f'{html.escape(str(err_msg))}</div>'
            if status_raw.lower() == "failed" and err_msg
            else ""
        )

        sections = doc.get("total_sections")

        sec_str = (
            str(int(sections))
            if isinstance(sections, (int, float))
            else "-"
        )

        sec_cell = (
            f"<td class='mono'>{sec_str}</td>"
            if show_sections
            else ""
        )

        chunks = doc.get("total_chunks")

        chunks_str = (
            str(int(chunks))
            if isinstance(chunks, (int, float))
            else "-"
        )

        rows.append(
            f"<tr><td>{name}{err_html}</td>"
            f"<td><span class='type-pill'>{ftype}</span></td>"
            f"<td class='mono'>{date_str}</td>"
            f"<td>{badge}</td>{sec_cell}"
            f"<td class='mono'>{chunks_str}</td></tr>"
        )

    sec_header = "<th>Sections</th>" if show_sections else ""

    return (
        "<div class='doc-table-wrap'><table class='doc-table'>"
        f"<thead><tr><th>Filename</th><th>Type</th>"
        f"<th>Upload Date</th><th>Status</th>{sec_header}"
        f"<th>Chunks</th></tr></thead>"
        f"<tbody>{''.join(rows)}</tbody></table></div>"
    )


def render_sources(sources, label="View Sources"):
    """Safely render expandable source references."""
    if not sources:
        return

    with st.expander(f"{label} ({len(sources)})", expanded=False):
        for idx, src in enumerate(sources, start=1):

            if isinstance(src, dict):
                meta = (
                    src.get("metadata")
                    if isinstance(src.get("metadata"), dict)
                    else {}
                )

                filename = (
                    src.get("file")
                    or src.get("filename")
                    or src.get("source")
                    or meta.get("filename")
                    or f"Source {idx}"
                )

                page = (
                    src.get("page")
                    if src.get("page") is not None
                    else src.get("page_number", meta.get("page"))
                )

                page_txt = f" · Page {page}" if page is not None else ""

                render_html(
                    f"""
                    <div class="source-item">
                        <strong>[{idx}] {html.escape(str(filename))}</strong>
                        <span class="mono">{html.escape(page_txt)}</span>
                    </div>
                    """
                )

                if src.get("content"):
                    st.write(src["content"])

            else:
                render_html(
                    f"""
                    <div class="source-item">
                        <strong>[{idx}]</strong>
                        {html.escape(str(src))}
                    </div>
                    """
                )


# =============================================================================
# BACKEND STATUS & SIDEBAR NAVIGATION
# =============================================================================

backend_online, backend_error = check_backend_health()

with st.sidebar:

    render_html(
        f"""
        <div class="brand-wrap">
            <div class="brand-row">
                {VECTORVAULT_LOGO}
                <div>
                    <div class="brand-name">VectorVault</div>
                    <div class="brand-tag">Document Intelligence</div>
                </div>
            </div>
            <div class="brand-desc">
                Scalable asynchronous RAG system for high-throughput
                document ingestion and grounded AI knowledge retrieval.
            </div>
        </div>
        """
    )

    for page_name in [
        "Overview",
        "Knowledge Base",
        "AI Assistant",
        "Evaluation"
    ]:

        btn_type = (
            "primary"
            if st.session_state.page == page_name
            else "secondary"
        )

        if st.button(
            page_name,
            key=f"nav_{page_name}",
            type=btn_type,
            use_container_width=True
        ):
            st.session_state.page = page_name
            st.rerun()

    st.markdown(
        "<div style='height:1.5rem;'></div>",
        unsafe_allow_html=True
    )

    dot_color = "#34D399" if backend_online else "#F87171"
    status_label = "Connected" if backend_online else "Offline"

    render_html(
        f"""
        <div class="panel" style="padding:0.95rem;">
            <div style="font-size:0.71rem;color:#E2B93B;
                        letter-spacing:0.06em;margin-bottom:6px;">
                BACKEND STATUS
            </div>
            <div style="font-size:0.88rem;font-weight:600;
                        color:{dot_color};">
                ● {status_label}
            </div>
            <div class="mono" style="font-size:0.74rem;margin-top:4px;">
                {html.escape(API_BASE_URL)}
            </div>
        </div>
        """
    )


# =============================================================================
# PAGE 1: OVERVIEW
# =============================================================================

def render_overview():

    render_html(
        f"""
        <div style="display:flex;align-items:center;gap:14px;">
            {VECTORVAULT_LOGO}
            <div>
                <h1 class="page-title" style="margin:0;">
                    VectorVault Overview
                </h1>
                <div class="page-sub" style="margin:0;">
                    Asynchronous RAG pipeline telemetry, vector chunk metrics,
                    and document ingestion health.
                </div>
            </div>
        </div>
        <div style="height:1.2rem;"></div>
        """
    )

    if not backend_online:
        st.error(backend_error)

    documents, err = (
        fetch_documents()
        if backend_online
        else ([], None)
    )

    if err:
        st.warning(err)

    stats = get_status_counts(documents)

    c1, c2, c3, c4 = st.columns(4)

    cards = [
        (c1, "Total Documents", stats["total"], "Registered in workspace"),
        (c2, "Completed Documents", stats["completed"], "Indexed & queryable"),
        (c3, "Total Chunks", stats["chunks"], "Vectorized segments"),
        (c4, "Pending Documents", stats["pending"], "Queued or processing"),
    ]

    for col, label, value, hint in cards:
        with col:
            render_html(
                f"""
                <div class="stat-card">
                    <div class="stat-label">{label}</div>
                    <div class="stat-value">{value:,}</div>
                    <div class="stat-hint">{hint}</div>
                </div>
                """
            )

    st.markdown(
        "<div style='height:1.25rem;'></div>",
        unsafe_allow_html=True
    )

    left, right = st.columns([2, 1], gap="medium")

    with left:
        render_html(
            '<div class="panel-title">Recent Uploaded Documents</div>'
        )

        if documents:
            recent = sorted(
                documents,
                key=lambda d: str(d.get("uploaded_at", "")),
                reverse=True
            )[:6]

            render_html(build_documents_table(recent))

        else:
            st.info(
                "No documents uploaded yet. "
                "Open Knowledge Base to ingest files."
            )

    with right:
        render_html(
            f"""
            <div class="panel">
                <div class="panel-title">Processing Statistics</div>

                <div style="display:flex;justify-content:space-between;
                            padding:9px 0;
                            border-bottom:1px solid rgba(226,185,59,0.12);">
                    <span>Completed</span>
                    <span class="mono" style="color:#34D399;">
                        {stats["completed"]}
                    </span>
                </div>

                <div style="display:flex;justify-content:space-between;
                            padding:9px 0;
                            border-bottom:1px solid rgba(226,185,59,0.12);">
                    <span>Processing</span>
                    <span class="mono" style="color:#38BDF8;">
                        {stats["processing"]}
                    </span>
                </div>

                <div style="display:flex;justify-content:space-between;
                            padding:9px 0;
                            border-bottom:1px solid rgba(226,185,59,0.12);">
                    <span>Queued</span>
                    <span class="mono" style="color:#F6E299;">
                        {stats["queued"]}
                    </span>
                </div>

                <div style="display:flex;justify-content:space-between;
                            padding:9px 0;">
                    <span>Failed</span>
                    <span class="mono" style="color:#F87171;">
                        {stats["failed"]}
                    </span>
                </div>
            </div>
            """
        )


# =============================================================================
# PAGE 2: KNOWLEDGE BASE
# =============================================================================

def render_knowledge_base():

    render_html('<h1 class="page-title">Knowledge Base</h1>')

    render_html(
        '<div class="page-sub">Batch-upload PDF, DOCX, or TXT files into '
        'the asynchronous ingestion queue and track vector indexing.</div>'
    )

    if not backend_online:
        st.error(backend_error)

    render_html(
        """
        <div class="panel" style="margin-bottom:0.75rem;">
            <div style="display:flex;justify-content:space-between;
                        align-items:center;flex-wrap:wrap;gap:8px;">
                <div>
                    <div class="panel-title" style="margin:0;">
                        Ingest New Documents
                    </div>
                    <div style="font-size:0.8rem;color:#94A3B8;margin-top:3px;">
                        Each selected file is dispatched independently
                        to the background ingestion queue.
                    </div>
                </div>
                <div>
                    <span class="type-pill">PDF</span>
                    <span class="type-pill">DOCX</span>
                    <span class="type-pill">TXT</span>
                </div>
            </div>
        </div>
        """
    )

    selected_files = st.file_uploader(
        "Drag and drop files here or click Browse",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True,
        key=f"kb_uploader_{st.session_state.uploader_version}",
        label_visibility="collapsed",
    )

    if selected_files:

        total_size = sum(f.size for f in selected_files)

        render_html(
            f"""
            <div style="display:flex;justify-content:space-between;
                        margin:0.75rem 0 0.45rem 0;font-size:0.84rem;">
                <strong style="color:#F6E299;">
                    Ready to Upload ({len(selected_files)} files)
                </strong>
                <span class="mono">
                    Total Size: {format_size(total_size)}
                </span>
            </div>
            """
        )

        for file_obj in selected_files:
            ext = (
                file_obj.name.rsplit(".", 1)[-1].upper()
                if "." in file_obj.name
                else "FILE"
            )

            render_html(
                f"""
                <div class="staged-row">
                    <div>
                        <span class="type-pill">
                            {html.escape(ext)}
                        </span>
                        <strong style="margin-left:8px;">
                            {html.escape(file_obj.name)}
                        </strong>
                    </div>
                    <span class="mono">
                        {format_size(file_obj.size)}
                    </span>
                </div>
                """
            )

        btn_col1, btn_col2, _ = st.columns([2, 1.3, 3.5])

        with btn_col1:
            start_upload = st.button(
                f"Upload All ({len(selected_files)})",
                type="primary",
                disabled=not backend_online,
                use_container_width=True,
            )

        with btn_col2:
            if st.button("Clear Selection", use_container_width=True):
                st.session_state.uploader_version += 1
                st.rerun()

        if start_upload:
            progress = st.progress(0, text="Initializing upload...")
            logs = []

            for idx, file_obj in enumerate(selected_files, start=1):
                progress.progress(
                    idx / len(selected_files),
                    text=f"Uploading ({idx}/{len(selected_files)}): {file_obj.name}",
                )

                ok, msg = upload_single_document(file_obj)

                logs.append({
                    "name": file_obj.name,
                    "ok": ok,
                    "msg": msg
                })

            progress.empty()

            st.session_state.upload_logs = logs
            st.session_state.uploader_version += 1
            st.rerun()

    if st.session_state.upload_logs:
        render_html(
            '<div class="panel-title" style="margin-top:0.75rem;">'
            'Last Upload Batch Summary</div>'
        )

        for item in st.session_state.upload_logs:
            badge = (
                '<span class="badge badge-queued">QUEUED</span>'
                if item["ok"]
                else '<span class="badge badge-failed">FAILED</span>'
            )

            render_html(
                f"""
                <div class="staged-row">
                    <div>
                        <strong>{html.escape(item["name"])}</strong>
                        <div style="font-size:0.78rem;color:#94A3B8;
                                    margin-top:2px;">
                            {html.escape(item["msg"])}
                        </div>
                    </div>
                    {badge}
                </div>
                """
            )

        if st.button("Dismiss Upload Results"):
            st.session_state.upload_logs = []
            st.rerun()

    st.markdown(
        "<div style='height:1.3rem;'></div>",
        unsafe_allow_html=True
    )

    documents, err = (
        fetch_documents()
        if backend_online
        else ([], None)
    )

    stats = get_status_counts(documents)

    col_head, col_filter, col_btn = st.columns([3.5, 1.4, 1])

    with col_head:
        live_tag = (
            f'<span class="badge badge-processing" '
            f'style="margin-left:8px;">SYNCING ({stats["pending"]} ACTIVE)</span>'
            if backend_online and stats["pending"] > 0
            else ""
        )

        render_html(
            f'<div class="panel-title" style="padding-top:0.35rem;">'
            f'Document Registry ({stats["total"]}){live_tag}</div>'
        )

    with col_filter:
        status_filter = st.selectbox(
            "Status Filter",
            ["All", "Completed", "Processing", "Queued", "Failed"],
            label_visibility="collapsed",
        )

    with col_btn:
        if st.button("Refresh", use_container_width=True):
            st.rerun()

    if err:
        st.warning(err)

    elif documents:
        filtered = (
            documents
            if status_filter == "All"
            else [
                d for d in documents
                if str(d.get("status", "")).lower()
                == status_filter.lower()
            ]
        )

        if filtered:
            sorted_docs = sorted(
                filtered,
                key=lambda d: str(d.get("uploaded_at", "")),
                reverse=True
            )

            render_html(
                build_documents_table(
                    sorted_docs,
                    show_sections=True
                )
            )

        else:
            st.info(f"No documents with status '{status_filter}'.")

    else:
        st.info("No documents found in the registry yet.")

    if backend_online and stats["pending"] > 0:
        time.sleep(3)
        st.rerun()


# =============================================================================
# PAGE 3: AI ASSISTANT
# =============================================================================

def render_ai_assistant():

    col_title, col_clear = st.columns([5, 1])

    with col_title:
        render_html(
            '<h1 class="page-title">VectorVault Assistant</h1>'
        )

        render_html(
            '<div class="page-sub">Query your indexed knowledge base. '
            'Each question is answered through Retrieval Augmented Generation.</div>'
        )

    with col_clear:
        st.markdown(
            "<div style='height:0.4rem;'></div>",
            unsafe_allow_html=True
        )

        if st.button("Clear Chat", use_container_width=True):
            st.session_state.chat_history = []
            st.rerun()

    if not backend_online:
        st.error(backend_error)

    if not st.session_state.chat_history:
        render_html(
            f"""
            <div class="chat-empty">
                <div style="display:flex;justify-content:center;
                            margin-bottom:0.8rem;">
                    {VECTORVAULT_LOGO}
                </div>
                <h2 style="margin-bottom:0.4rem;color:#F6E299;">
                    Your documents. One intelligent vault.
                </h2>
                <p style="color:#94A3B8;font-size:0.93rem;">
                    Ask a question below or select a prompt to explore
                    your indexed knowledge base.
                </p>
            </div>
            """
        )

        suggestions = [
            "Summarize my uploaded documents.",
            "Explain the key concepts across my files.",
            "What are the main findings or conclusions?",
            "Compare important details across documents.",
        ]

        s_cols = st.columns(2)

        for idx, prompt_text in enumerate(suggestions):
            with s_cols[idx % 2]:
                if st.button(
                    prompt_text,
                    key=f"sug_{idx}",
                    use_container_width=True,
                    disabled=not backend_online
                ):
                    st.session_state.pending_question = prompt_text
                    st.rerun()

    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

            if msg["role"] == "assistant":
                render_sources(msg.get("sources", []))

    user_input = st.chat_input(
        "Ask VectorVault a question about your uploaded documents...",
        disabled=not backend_online,
    )

    question = (
        user_input
        or st.session_state.pop("pending_question", None)
    )

    if question:
        st.session_state.chat_history.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):
            with st.spinner(
                "Searching VectorVault and generating answer..."
            ):
                answer, sources, err = ask_rag_question(question)

            if err:
                st.error(err)

                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": f"Error: {err}",
                    "sources": []
                })

            else:
                st.markdown(answer)
                render_sources(sources)

                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources
                })


# =============================================================================
# PAGE 4: RAG EVALUATION
# =============================================================================

def render_evaluation():

    render_html(
        '<h1 class="page-title">RAG Performance Evaluation</h1>'
    )

    render_html(
        '<div class="page-sub">Measure the quality, relevance, and reliability '
        'of your Retrieval Augmented Generation pipeline using RAGAS metrics.</div>'
    )

    if not backend_online:
        st.error(backend_error)

    render_html(
        """
        <div class="panel">
            <div class="panel-title">Evaluation Overview</div>
            <div style="font-size:0.85rem;color:#94A3B8;">
                Evaluate your RAG-generated answer against an expected
                reference answer. The system calculates four RAGAS
                quality metrics.
            </div>
        </div>
        """
    )

    question = st.text_area(
        "Evaluation Question",
        placeholder="What is the main objective of this project?",
        height=100,
        key="evaluation_question",
    )

    reference_answer = st.text_area(
        "Reference Answer",
        placeholder="Enter the expected correct answer...",
        height=130,
        key="evaluation_reference",
    )

    if st.button(
        "Run RAG Evaluation",
        type="primary",
        use_container_width=True,
        disabled=not backend_online
    ):
        if not question.strip() or not reference_answer.strip():
            st.warning(
                "Please enter both the evaluation question "
                "and reference answer."
            )

        else:
            with st.spinner(
                "Retrieving documents and calculating RAGAS metrics..."
            ):
                result, error = evaluate_rag(
                    question.strip(),
                    reference_answer.strip()
                )

            if error:
                st.error(f"Evaluation failed: {error}")

            else:
                st.session_state.eval_result = result
                st.success("RAG evaluation completed successfully!")

    # Display persisted evaluation results.

    result = st.session_state.eval_result

    if result:
        scores = result.get("evaluation", {})

        metric_details = [
            (
                "Faithfulness",
                "faithfulness",
                "Whether the generated answer is supported by retrieved context."
            ),
            (
                "Answer Relevancy",
                "answer_relevancy",
                "Whether the generated answer directly addresses the question."
            ),
            (
                "Context Precision",
                "context_precision",
                "How relevant the retrieved chunks are to the query."
            ),
            (
                "Context Recall",
                "context_recall",
                "Whether retrieved context covers the reference answer."
            ),
        ]

        col_hdr, col_rst = st.columns([5, 1])

        with col_hdr:
            render_html(
                '<div class="panel-title" style="margin-top:1.25rem;">'
                'Evaluation Results</div>'
            )

        with col_rst:
            st.markdown(
                "<div style='height:0.9rem;'></div>",
                unsafe_allow_html=True
            )

            if st.button("Clear Results", use_container_width=True):
                st.session_state.eval_result = None
                st.rerun()

        columns = st.columns(4)

        for index, (label, key, description) in enumerate(metric_details):
            raw_score = scores.get(key)

            try:
                score = float(raw_score)
                is_valid = math.isfinite(score)

            except (TypeError, ValueError):
                score = 0.0
                is_valid = False

            if is_valid:
                clamped = max(0.0, min(1.0, score))
                display_val = f"{clamped * 100:.1f}%"
                bar_width = clamped * 100

            else:
                display_val = "N/A"
                bar_width = 0.0

            with columns[index]:
                render_html(
                    f"""
                    <div class="stat-card">
                        <div class="stat-label">{label}</div>
                        <div class="stat-value">{display_val}</div>

                        <div class="score-bar-track">
                            <div class="score-bar-fill"
                                 style="width:{bar_width:.1f}%;"></div>
                        </div>

                        <div class="stat-hint">{description}</div>
                    </div>
                    """
                )

        st.markdown(
            "<div style='height:1rem;'></div>",
            unsafe_allow_html=True
        )

        with st.expander("View Generated RAG Answer", expanded=True):
            st.markdown(
                result.get("rag_answer")
                or "No generated answer available."
            )

        sources = result.get("sources") or []

        if sources:
            render_sources(sources, label="View Retrieved Sources")

        else:
            st.info("No retrieved sources were returned.")

        st.caption(
            "RAGAS scores are automated evaluation indicators "
            "(0%–100%). Higher values indicate stronger alignment."
        )


# =============================================================================
# MAIN PAGE ROUTER
# =============================================================================

if st.session_state.page == "Overview":
    render_overview()

elif st.session_state.page == "Knowledge Base":
    render_knowledge_base()

elif st.session_state.page == "AI Assistant":
    render_ai_assistant()

elif st.session_state.page == "Evaluation":
    render_evaluation()