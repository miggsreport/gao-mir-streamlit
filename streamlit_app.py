import streamlit as st
import pandas as pd
import json
import re
import subprocess
import tempfile
import os
from io import BytesIO

# =============================================================================
# PAGE CONFIGURATION
# =============================================================================
st.set_page_config(
    page_title="GAO Month in Review",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =============================================================================
# CUSTOM CSS - EXACT AFR COPY
# =============================================================================
st.markdown("""
<style>
    /* Header styling - title and badge inline */
    .header-row {
        display: flex;
        align-items: center;
        gap: 15px;
        margin-bottom: 10px;
    }
    .header-title {
        color: #002147;
        font-size: 2rem;
        font-weight: 700;
        margin: 0;
    }
    
    /* Section header styling */
    .section-header {
        font-size: 1.3rem;
        font-weight: 600;
        color: #002147;
        margin-bottom: 8px;
    }
    
    /* Button styling to match AFR */
    .stButton > button {
        background-color: #3d6a99;
        color: white;
        border: none;
        padding: 4px 12px;
        border-radius: 4px;
        font-weight: 500;
        font-size: 0.9rem;
    }
    .stButton > button:hover {
        background-color: #002147;
        color: white;
    }
    
    /* Success message styling */
    .stSuccess {
        margin-bottom: 8px;
    }
    
    /* Sidebar - compressed */
    [data-testid="stSidebar"] {
        padding-top: 1rem !important;
    }
    [data-testid="stSidebar"] .element-container {
        margin-bottom: 0.1rem !important;
    }
    [data-testid="stSidebar"] h2 {
        font-size: 1.1rem !important;
        margin-bottom: 0.25rem !important;
        margin-top: 0 !important;
    }
    [data-testid="stSidebar"] p {
        margin-bottom: 0.15rem !important;
        margin-top: 0 !important;
        font-size: 0.85rem !important;
    }
    [data-testid="stSidebar"] hr {
        margin: 0.3rem 0 !important;
    }
    
    /* File uploader */
    [data-testid="stSidebar"] .stFileUploader {
        margin-bottom: 0.15rem !important;
    }
    [data-testid="stSidebar"] .stFileUploader label {
        font-size: 0.85rem !important;
        font-weight: 500 !important;
        margin-bottom: 0.2rem !important;
        text-align: left !important;
    }
    [data-testid="stSidebar"] .stFileUploader section {
        text-align: center !important;
        display: block !important;
    }
    [data-testid="stSidebar"] .stFileUploader section button {
        width: 100% !important;
        display: block !important;
    }
    [data-testid="stSidebar"] .stFileUploader [data-testid="stFileUploaderFileName"] {
        font-size: 0.85rem !important;
        padding-top: 0.4rem !important;
        padding-bottom: 0.4rem !important;
    }
    [data-testid="stSidebar"] .stFileUploader button {
        padding: 0.35rem 0.5rem !important;
        font-size: 0.85rem !important;
        width: 100% !important;
        text-align: center !important;
        font-weight: 500 !important;
        line-height: 1.5 !important;
        min-height: 2.5rem !important;
    }
    
    /* Custom status box */
    [data-testid="stSidebar"] .custom-status-box {
        background-color: #d4edda !important;
        border: 1px solid #c3e6cb !important;
        border-radius: 0.25rem !important;
        color: #155724 !important;
        padding: 0.35rem 0.5rem !important;
        margin-bottom: 0.2rem !important;
        margin-top: 0.15rem !important;
        font-size: 0.85rem !important;
        font-weight: 500 !important;
        text-align: center !important;
        line-height: 1.5 !important;
        min-height: 2.5rem !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
    }
    
    /* Download button */
    [data-testid="stSidebar"] .stDownloadButton {
        margin-top: 0.15rem !important;
        margin-bottom: 0.15rem !important;
    }
    [data-testid="stSidebar"] .stDownloadButton button {
        padding: 0.35rem 0.5rem !important;
        font-size: 0.85rem !important;
        width: 100% !important;
        text-align: center !important;
        font-weight: 500 !important;
        line-height: 1.5 !important;
        min-height: 2.5rem !important;
    }
    [data-testid="stSidebar"] .stDownloadButton button svg {
        display: none !important;
    }

    /* Pill-based topic selector */
    .pill-area {
        min-height: 44px;
        padding: 10px;
        background: #fafafa;
        border: 2px dashed #ccc;
        border-radius: 6px;
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        align-items: center;
        margin-bottom: 8px;
    }
    .pill-hint {
        color: #999;
        font-size: 13px;
        font-style: italic;
    }

    /* Pills */
    .pill {
        display: inline-flex;
        align-items: center;
        padding: 4px 10px;
        border-radius: 15px;
        font-size: 13px;
    }
    .pill.unchanged {
        background: #e3f2fd;
        color: #1565c0;
        border: 1px solid #1976d2;
    }
    .pill.added {
        background: #c8e6c9;
        color: #2e7d32;
        border: 1px solid #4CAF50;
        font-weight: bold;
    }
    .pill.removed {
        background: #eeeeee;
        color: #757575;
        border: 1px solid #9e9e9e;
        text-decoration: line-through;
    }

    /* Legend */
    .legend {
        display: flex;
        gap: 15px;
        margin-top: 4px;
        margin-bottom: 12px;
        font-size: 11px;
        color: #666;
    }
    .legend-item {
        display: flex;
        align-items: center;
        gap: 4px;
    }
    .legend-dot {
        width: 10px;
        height: 10px;
        border-radius: 50%;
        display: inline-block;
    }
    .legend-dot.unchanged {
        background: #1976d2;
    }
    .legend-dot.added {
        background: #4CAF50;
    }
    .legend-dot.removed {
        background: #9e9e9e;
    }

    /* Keep the topic box (and its open list) layered above the buttons */
    [data-testid="stElementContainer"]:has([data-testid="stBidiComponentIsolated"]) {
        position: relative;
        z-index: 1000;
    }

    /* No fade while the page refreshes */
    [data-stale="true"] {
        opacity: 1 !important;
        transition: none !important;
    }

    /* Reduce whitespace */
    .stMainBlockContainer {
        padding-top: 1rem !important;
    }
    .block-container {
        padding-top: 1rem !important;
        padding-bottom: 1rem !important;
    }
    .stMarkdown p {
        margin-bottom: 0.5rem !important;
    }
    .stProgress {
        margin-bottom: 0.5rem !important;
    }
    hr {
        margin-top: 0.5rem !important;
        margin-bottom: 0.5rem !important;
    }

    /* Report iframe styling */
    .pub-divider {
        border: none;
        border-top: 1px solid #e0e0e0;
        margin: 14px 0 14px 0;
    }
</style>

<script>
// Auto-save to localStorage after each publication
function autoSaveToLocalStorage(publications, currentIndex) {
    const saveData = {
        publications: publications,
        currentIndex: currentIndex,
        timestamp: new Date().toISOString()
    };
    localStorage.setItem('gao_mir_autosave', JSON.stringify(saveData));
    console.log('Auto-saved to localStorage:', currentIndex);
}

// Load from localStorage on page load
function loadFromLocalStorage() {
    const saved = localStorage.getItem('gao_mir_autosave');
    if (saved) {
        return JSON.parse(saved);
    }
    return null;
}

// Clear localStorage
function clearAutoSave() {
    localStorage.removeItem('gao_mir_autosave');
    console.log('Auto-save cleared from localStorage');
}
</script>
""", unsafe_allow_html=True)

# =============================================================================
# CONFIGURATION
# =============================================================================
# 31 topics per SOP 2026-07-14
ALL_TOPICS = [
    "Agriculture and Food",
    "Auditing & Financial Mgmt",
    "Budget & Spending",
    "Business Regulation & Consumer Protection",
    "Economic Development",
    "Education",
    "Employment",
    "Energy",
    "Equal Opportunity",
    "Financial Markets & Institutions",
    "GAO Mission & Operations",
    "Government Operations",
    "Health Care",
    "Homeland Security",
    "Housing",
    "Human Capital",
    "Information Management",
    "Information Security",
    "Information Technology",
    "International Affairs",
    "Justice & Law Enforcement",
    "National Defense",
    "Natural Resources & Environment",
    "Retirement Security",
    "Science & Technology",
    "Space",
    "Tax Policy & Administration",
    "Telecommunications",
    "Transportation",
    "Veterans",
    "Worker & Family Assistance"
]

TOPIC_MAP = {
    "AGRICULTURE AND FOOD": "Agriculture and Food",
    "AUDITING AND FINANCIAL MANAGEMENT": "Auditing & Financial Mgmt",
    "BUDGET AND SPENDING": "Budget & Spending",
    "BUSINESS REGULATION AND CONSUMER PROTECTION": "Business Regulation & Consumer Protection",
    "ECONOMIC DEVELOPMENT": "Economic Development",
    "EDUCATION": "Education",
    "EMPLOYMENT": "Employment",
    "ENERGY": "Energy",
    "EQUAL OPPORTUNITY": "Equal Opportunity",
    "FINANCIAL MARKETS AND INSTITUTIONS": "Financial Markets & Institutions",
    "GOVERNMENT OPERATIONS": "Government Operations",
    "HEALTH CARE": "Health Care",
    "HOMELAND SECURITY": "Homeland Security",
    "HOUSING": "Housing",
    "HUMAN CAPITAL": "Human Capital",
    "INFORMATION MANAGEMENT": "Information Management",
    "INFORMATION SECURITY": "Information Security",
    "INFORMATION TECHNOLOGY": "Information Technology",
    "INTERNATIONAL AFFAIRS": "International Affairs",
    "JUSTICE AND LAW ENFORCEMENT": "Justice & Law Enforcement",
    "NATIONAL DEFENSE": "National Defense",
    "NATURAL RESOURCES AND ENVIRONMENT": "Natural Resources & Environment",
    "RETIREMENT SECURITY": "Retirement Security",
    "SCIENCE AND TECHNOLOGY": "Science & Technology",
    "SPACE": "Space",
    "TAX POLICY AND ADMINISTRATION": "Tax Policy & Administration",
    "TELECOMMUNICATIONS": "Telecommunications",
    "TRANSPORTATION": "Transportation",
    "VETERANS": "Veterans",
    "WORKER AND FAMILY ASSISTANCE": "Worker & Family Assistance"
}

# Topic definitions for hover tooltips
TOPIC_DEFINITIONS = {
    "Agriculture and Food": "Farm programs, food safety, nutrition assistance, rural development",
    "Auditing & Financial Mgmt": "Financial audits, internal controls, accounting standards, improper payments",
    "Budget & Spending": "Federal budget process, appropriations, spending trends, fiscal policy",
    "Business Regulation & Consumer Protection": "Consumer protection, antitrust, trade practices, product safety",
    "Economic Development": "Economic growth initiatives, regional development, trade promotion",
    "Education": "K-12, higher education, student aid, workforce training programs",
    "Employment": "Labor markets, unemployment, workplace regulations, job training",
    "Energy": "Energy policy, fossil fuels, renewables, energy efficiency, utilities",
    "Equal Opportunity": "Civil rights, discrimination, accessibility, diversity programs",
    "Financial Markets & Institutions": "Banking, securities, insurance, financial regulation",
    "GAO Mission & Operations": "GAO internal operations, methodology, strategic planning",
    "Government Operations": "Federal management, procurement, grants, government efficiency",
    "Health Care": "Medicare, Medicaid, public health, health care delivery, FDA",
    "Homeland Security": "Border security, emergency management, counterterrorism, TSA",
    "Housing": "Housing programs, mortgage markets, homelessness, community development",
    "Human Capital": "Federal workforce, personnel management, training, benefits",
    "Information Management": "Records management, data governance, privacy, FOIA",
    "Information Security": "Cybersecurity, data protection, system vulnerabilities, risk management",
    "Information Technology": "IT management, modernization, software development, cloud computing",
    "International Affairs": "Foreign policy, diplomacy, international organizations, foreign aid",
    "Justice & Law Enforcement": "DOJ, FBI, federal courts, corrections, law enforcement programs",
    "National Defense": "DOD, military readiness, weapons systems, defense acquisition",
    "Natural Resources & Environment": "EPA, land management, water, wildlife, environmental protection",
    "Retirement Security": "Social Security, pensions, retirement savings, 401(k) plans",
    "Science & Technology": "R&D, scientific agencies, technology transfer, innovation policy",
    "Space": "NASA, space exploration, satellites, commercial space activities",
    "Tax Policy & Administration": "IRS, tax code, tax compliance, tax expenditures",
    "Telecommunications": "FCC, broadband, spectrum, media regulation, universal service",
    "Transportation": "DOT, aviation, highways, transit, rail, maritime",
    "Veterans": "VA, veterans benefits, health care, education, employment services",
    "Worker & Family Assistance": "Social services, welfare, child care, disability programs"
}

# =============================================================================
# TOPIC PILL BOX (custom component)
# Click the box to open/close the topic list. Blue = original, green = added,
# gray strikethrough = removed (stays in the box).
# =============================================================================
_CSS = """
.pill-area {
    min-height: 44px; padding: 10px; background: #fafafa; border: 2px dashed #ccc;
    border-radius: 6px; cursor: pointer; display: flex; flex-wrap: wrap; gap: 8px;
    align-items: center; box-sizing: border-box;
    font-family: "Source Sans Pro", "Source Sans 3", sans-serif;
}
.pill-area:hover { border-color: #2196F3; background: #f0f7ff; }
.pill-area.expanded { border-style: solid; border-color: #2196F3; }
.pill-hint { color: #999; font-size: 13px; font-style: italic; }
.pill {
    display: inline-flex; align-items: center; padding: 4px 10px; border-radius: 15px;
    font-size: 13px; cursor: default;
}
.pill.unchanged { background: #e3f2fd; color: #1565c0; border: 1px solid #1976d2; }
.pill.added { background: #c8e6c9; color: #2e7d32; border: 1px solid #4CAF50; font-weight: bold; }
.pill.removed { background: #eeeeee; color: #757575; border: 1px solid #9e9e9e; text-decoration: line-through; }
.pill .remove-btn { margin-left: 6px; font-weight: bold; opacity: 0.6; cursor: pointer; text-decoration: none; display: inline-block; }
.pill .remove-btn:hover { opacity: 1; }
.box-wrap { position: relative; }
.topic-picker {
    display: none; position: absolute; top: calc(100% + 4px); left: 0; right: 0; z-index: 1000;
    max-height: 360px; overflow-y: auto; padding: 10px; background: white;
    border: 1px solid #ddd; border-radius: 6px; box-shadow: 0 6px 18px rgba(0, 0, 0, 0.15);
    font-family: "Source Sans Pro", "Source Sans 3", sans-serif;
}
.topic-picker.show { display: block; }
.topic-list { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 4px; }
.topic-item {
    padding: 6px 10px; border-radius: 4px; cursor: pointer; font-size: 13px;
    border: 1px solid #eee; color: #31333f;
}
.topic-item:hover { background: #f0f7ff; }
.topic-item.unchanged { background: #e3f2fd; border-color: #1976d2; }
.topic-item.added { background: #c8e6c9; border-color: #4CAF50; }
.topic-item.removed { background: #eeeeee; border-color: #9e9e9e; color: #757575; text-decoration: line-through; }
.legend { display: flex; gap: 15px; margin-top: 6px; font-size: 11px; color: #666;
    font-family: "Source Sans Pro", "Source Sans 3", sans-serif; }
.legend-item { display: flex; align-items: center; gap: 4px; }
.legend-dot { width: 10px; height: 10px; border-radius: 50%; }
.legend-dot.unchanged { background: #1976d2; }
.legend-dot.added { background: #4CAF50; }
.legend-dot.removed { background: #9e9e9e; }
"""

_HTML = """
<div class="box-wrap">
  <div class="pill-area"></div>
  <div class="topic-picker"><div class="topic-list"></div></div>
</div>
<div class="legend">
  <div class="legend-item"><div class="legend-dot unchanged"></div> Original</div>
  <div class="legend-item"><div class="legend-dot added"></div> Added</div>
  <div class="legend-item"><div class="legend-dot removed"></div> Removed</div>
</div>
"""

_JS = """
const openState = (window.__gaoTopicBoxOpen = window.__gaoTopicBoxOpen || {});

export default function (component) {
    const { data, parentElement, setStateValue } = component;
    const area = parentElement.querySelector('.pill-area');
    const picker = parentElement.querySelector('.topic-picker');
    const list = parentElement.querySelector('.topic-list');

    const allTopics = data.topics;
    const defs = data.definitions || {};
    const original = new Set(data.original);
    const assigned = new Set(data.assigned);
    const boxId = data.box_id;

    function stateOf(name) {
        const o = original.has(name), a = assigned.has(name);
        if (a && !o) return 'added';
        if (o && !a) return 'removed';
        if (a && o) return 'unchanged';
        return 'none';
    }

    function render() {
        area.replaceChildren();
        let count = 0;
        for (const name of allTopics) {
            const s = stateOf(name);
            if (s === 'none') continue;
            count++;
            const pill = document.createElement('span');
            pill.className = 'pill ' + s;
            pill.title = defs[name] || '';
            pill.append(document.createTextNode(name));
            const x = document.createElement('span');
            x.className = 'remove-btn';
            x.textContent = '\\u00d7';
            x.title = s === 'removed' ? 'Restore' : 'Remove';
            x.addEventListener('click', (e) => { e.stopPropagation(); toggle(name); });
            pill.append(x);
            area.append(pill);
        }
        if (count === 0) {
            const hint = document.createElement('span');
            hint.className = 'pill-hint';
            hint.textContent = 'Click to assign topics';
            area.append(hint);
        }

        list.replaceChildren();
        for (const name of allTopics) {
            const s = stateOf(name);
            const item = document.createElement('div');
            item.className = 'topic-item' + (s !== 'none' ? ' ' + s : '');
            item.textContent = name;
            item.title = defs[name] || '';
            item.addEventListener('click', () => toggle(name));
            list.append(item);
        }

        const isOpen = !!openState[boxId];
        picker.classList.toggle('show', isOpen);
        area.classList.toggle('expanded', isOpen);
    }

    function toggle(name) {
        if (assigned.has(name)) assigned.delete(name); else assigned.add(name);
        render();
        setStateValue('selected', { box: boxId, topics: allTopics.filter((t) => assigned.has(t)) });
    }

    area.onclick = () => {
        openState[boxId] = !openState[boxId];
        render();
    };

    // Close the list when clicking anywhere outside the topic box
    const wrap = parentElement.querySelector('.box-wrap');
    const onDocClick = (e) => {
        if (!openState[boxId]) return;
        if (e.composedPath().includes(wrap)) return;
        openState[boxId] = false;
        render();
    };
    document.addEventListener('click', onDocClick, true);

    render();
    return () => document.removeEventListener('click', onDocClick, true);
}
"""

_topic_box = st.components.v2.component(
    "gao_topic_box", html=_HTML, css=_CSS, js=_JS
)


def topic_box_selection(key, box_id):
    """Selection stored in the topic box for this publication, or None if not changed yet."""
    state = st.session_state.get(key)
    if state is None:
        return None
    try:
        value = state["selected"]
    except (KeyError, TypeError):
        value = getattr(state, "selected", None)
    if isinstance(value, dict) and value.get("box") == box_id:
        return value.get("topics")
    return None


def save_and_move(step):
    """Button callback: save the current publication's topics, then move by step."""
    idx = st.session_state.current_index
    pubs = st.session_state.publications
    pub = pubs[idx]
    selection = topic_box_selection(TOPIC_BOX_KEY, f"pub_{idx}")
    if selection is None:
        selection = [t for t in pub.get('assigned_topics', pub['current_topics']) if t in ALL_TOPICS]
    pub['assigned_topics'] = [t for t in ALL_TOPICS if t in set(selection)]
    new_index = min(max(0, idx + step), len(pubs))
    if new_index == len(pubs):
        # Finished the last publication: show the completion page and
        # download the results automatically (once per finish).
        st.session_state.auto_download_token = st.session_state.get('auto_download_token_count', 0) + 1
        st.session_state.auto_download_token_count = st.session_state.auto_download_token
    st.session_state.current_index = new_index


def back_to_last_publication():
    """Completion page callback: return to the last publication to review it again."""
    st.session_state.current_index = len(st.session_state.publications) - 1


# Starts a file download in the browser without a click (used when the review is finished).
_auto_download = st.components.v2.component(
    "gao_auto_download",
    html="<div></div>",
    js="""
const started = (window.__gaoAutoDownloads = window.__gaoAutoDownloads || new Set());
export default function (component) {
    const { data } = component;
    if (!data || started.has(data.token)) return;
    started.add(data.token);
    const bytes = Uint8Array.from(atob(data.b64), (c) => c.charCodeAt(0));
    const url = URL.createObjectURL(new Blob([bytes], { type: data.mime }));
    const a = document.createElement('a');
    a.href = url;
    a.download = data.filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 10000);
}
""",
)


TOPIC_BOX_KEY = "topicbox"


def topic_box(all_topics, original, assigned, definitions, box_id):
    """Render the pill box for one publication. Returns the selected topics.

    One component instance is reused for every publication (constant key), so it is
    not rebuilt on navigation. Its state is tagged with box_id so a selection made on
    one publication is never applied to another.
    """
    current = topic_box_selection(TOPIC_BOX_KEY, box_id)
    if current is None:
        current = list(assigned)

    _topic_box(
        key=TOPIC_BOX_KEY,
        data={
            "topics": list(all_topics),
            "original": list(original),
            "assigned": list(current),
            "definitions": definitions,
            "box_id": box_id,
        },
        default={"selected": {"box": box_id, "topics": list(current)}},
        on_selected_change=lambda: None,
    )
    return [t for t in all_topics if t in set(current)]

# =============================================================================
# SESSION STATE INITIALIZATION
# =============================================================================
if 'publications' not in st.session_state:
    st.session_state.publications = None
if 'current_index' not in st.session_state:
    st.session_state.current_index = 0
if 'loaded_file' not in st.session_state:
    st.session_state.loaded_file = None
if 'restore_message' not in st.session_state:
    st.session_state.restore_message = None

# =============================================================================
# HELPER FUNCTIONS
# =============================================================================
def _topic_match_key(name):
    """Comparison key: ignores capitalization, spacing, and '&' vs 'and'."""
    name = name.lower().replace('&', ' and ')
    return ' '.join(name.split())


def normalize_topic_name(topic):
    """Normalize topic name from markdown to official GAO format.
    Exact names are mapped first; otherwise the name is matched ignoring
    capitalization and '&' vs 'and' (e.g. 'GAO MISSION AND OPERATIONS')."""
    if not topic:
        return topic
    if topic in TOPIC_MAP:
        return TOPIC_MAP[topic]
    key = _topic_match_key(topic)
    for name in ALL_TOPICS:
        if _topic_match_key(name) == key:
            return name
    for raw, official in TOPIC_MAP.items():
        if _topic_match_key(raw) == key:
            return official
    return topic

def parse_markdown(content):
    """Parse markdown content and extract publications."""
    # Clean table formatting if present (some MIR docs are wrapped in tables)
    raw_lines = content.split('\n')
    cleaned_lines = []
    for raw_line in raw_lines:
        # Remove table cell markers: | | content | | becomes content
        cleaned = raw_line.replace('| |', '').replace('|', '').strip()
        if cleaned and not cleaned.startswith('+---') and not cleaned.startswith('='):
            cleaned_lines.append(cleaned)
    
    lines = cleaned_lines
    
    current_topic = None
    pubs_dict = {}
    
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        
        if re.match(r'^\*\*[A-Z][A-Z\s&]+\*\*\\$', line):
            raw_topic = line.replace('**', '').replace('\\', '').strip()
            current_topic = normalize_topic_name(raw_topic)
            i += 1
            continue
        
        if (line.startswith('**') and 
            not re.match(r'^\*\*[A-Z][A-Z\s&]+\*\*\\$', line) and
            'Month in Review' not in line and
            'LEGAL PRODUCTS' not in line):
            
            # Collect title - may span multiple lines
            # First line starts with **, subsequent lines may not
            title_parts = []
            in_title = True
            
            while i < len(lines) and in_title:
                title_line = lines[i].strip()
                
                if not title_line:
                    break
                
                # Check if this is the GAO metadata line (don't include in title)
                if re.match(r'GAO-\d+-\d+', title_line):
                    break
                
                # Remove markdown formatting
                clean = title_line.replace('**', '').replace('\\', '').strip()
                
                if clean:  # Only add non-empty parts
                    title_parts.append(clean)
                
                # Check if this line ends the title
                if title_line.endswith('**\\'):
                    i += 1
                    break
                
                i += 1
            
            title = ' '.join(title_parts)
            
            gao_num = None
            date = None
            report_url = None
            
            while i < len(lines):
                next_line = lines[i].strip()
                if next_line:
                    gao_match = re.search(r'(GAO-\d+-\d+),\s*(.+)', next_line)
                    if gao_match:
                        gao_num = gao_match.group(1)
                        date = gao_match.group(2)
                    
                    url_match = re.search(r'https://www\.gao\.gov/products/(GAO-\d+-\d+)', next_line)
                    if url_match:
                        report_url = f"https://www.gao.gov/products/{url_match.group(1)}"
                        break
                i += 1
            
            if gao_num:
                if gao_num in pubs_dict:
                    if current_topic and current_topic not in pubs_dict[gao_num]['current_topics']:
                        pubs_dict[gao_num]['current_topics'].append(current_topic)
                else:
                    pubs_dict[gao_num] = {
                        'gao_number': gao_num,
                        'title': title,
                        'date': date,
                        'current_topics': [current_topic] if current_topic else [],
                        'report_url': report_url or f"https://www.gao.gov/products/{gao_num}",
                        'notes': ''
                    }
        
        i += 1
    
    publications = [pubs_dict[gao] for gao in sorted(pubs_dict.keys())]
    return publications

def convert_to_markdown(file_bytes, filename):
    """Convert an uploaded/default file's raw bytes to markdown text.
    Handles .docx (via pandoc) and .md (plain decode). Shared by the
    upload handler and the default-document auto-load."""
    if filename.endswith('.docx'):
        with tempfile.NamedTemporaryFile(delete=False, suffix='.docx') as tmp_docx:
            tmp_docx.write(file_bytes)
            tmp_docx_path = tmp_docx.name

        with tempfile.NamedTemporaryFile(delete=False, suffix='.md') as tmp_md:
            tmp_md_path = tmp_md.name

        try:
            subprocess.run([
                'pandoc',
                '--track-changes=all',
                tmp_docx_path,
                '-o', tmp_md_path
            ], check=True, capture_output=True)

            with open(tmp_md_path, 'r', encoding='utf-8') as f:
                markdown_content = f.read()

            os.unlink(tmp_docx_path)
            os.unlink(tmp_md_path)
            return markdown_content

        except subprocess.CalledProcessError as e:
            st.error(f"Error converting document: {e.stderr.decode()}")
            st.stop()
        except FileNotFoundError:
            st.error("Pandoc not found.")
            st.info("For Streamlit Cloud: Ensure packages.txt contains 'pandoc'")
            st.stop()
    else:
        return file_bytes.decode('utf-8')


def create_markdown_output(publications, all_topics):
    """Create markdown document from reviewed publications."""
    md_lines = []
    md_lines.append("**GAO Month in Review**\n")
    md_lines.append("Month YYYY\\\n\\")
    md_lines.append("")
    
    topics_dict = {}
    for pub in publications:
        assigned = pub.get('assigned_topics', pub['current_topics'])
        for topic in assigned:
            if topic not in topics_dict:
                topics_dict[topic] = []
            topics_dict[topic].append(pub)
    
    for topic in all_topics:
        if topic not in topics_dict or not topics_dict[topic]:
            continue
        
        md_lines.append(f"**{topic.upper()}**\\\n\\")
        
        pubs = sorted(topics_dict[topic], key=lambda x: x['title'])
        
        for pub in pubs:
            md_lines.append(f"**{pub['title']}**\\")
            md_lines.append(f"{pub['gao_number']}, {pub['date']}\n")
            md_lines.append(f"-   Report: [https://www.gao.gov/products/{pub['gao_number']}](https://www.gao.gov/products/{pub['gao_number']})\n")
    
    return '\n'.join(md_lines)

# =============================================================================
# PROGRESS FILES (.csv / .xlsx) - save and restore
# Excel files are written and read with the standard library only, so the
# app does not need an extra Excel package on Streamlit Cloud.
# =============================================================================
import zipfile
import datetime
from xml.sax.saxutils import escape as _xml_escape
import xml.etree.ElementTree as _ET

PROGRESS_COLUMNS = ['gao_number', 'title', 'date', 'original_topics',
                    'topics_added', 'topics_removed', 'notes', 'reviewed']


def progress_dataframe(publications, current_index, all_reviewed=False):
    """Table of the current work. 'reviewed' marks publications already passed."""
    rows = []
    for i, pub in enumerate(publications):
        original = list(pub['current_topics'])
        assigned = list(pub.get('assigned_topics', pub['current_topics']))
        rows.append({
            'gao_number': pub['gao_number'],
            'title': pub['title'],
            'date': pub['date'],
            'original_topics': ' | '.join(original),
            'topics_added': ' | '.join(t for t in assigned if t not in original),
            'topics_removed': ' | '.join(t for t in original if t not in assigned),
            'notes': pub.get('notes', ''),
            'reviewed': 'Y' if (all_reviewed or i < current_index) else '',
        })
    return pd.DataFrame(rows, columns=PROGRESS_COLUMNS)


def _col_letter(n):
    s = ''
    n += 1
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def dataframe_to_xlsx(df):
    """Write a DataFrame to .xlsx bytes (one sheet, all cells as text)."""
    def cell(ref, value):
        text = '' if value is None or (isinstance(value, float) and pd.isna(value)) else str(value)
        text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', text)
        return (f'<c r="{ref}" t="inlineStr"><is><t xml:space="preserve">'
                f'{_xml_escape(text)}</t></is></c>')

    rows_xml = []
    header = ''.join(cell(f'{_col_letter(j)}1', c) for j, c in enumerate(df.columns))
    rows_xml.append(f'<row r="1">{header}</row>')
    for i, row in enumerate(df.itertuples(index=False), start=2):
        cells = ''.join(cell(f'{_col_letter(j)}{i}', v) for j, v in enumerate(row))
        rows_xml.append(f'<row r="{i}">{cells}</row>')

    sheet = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
             '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
             '<sheetData>' + ''.join(rows_xml) + '</sheetData></worksheet>')
    files = {
        '[Content_Types].xml': (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
            '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
            '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
            '</Types>'),
        '_rels/.rels': (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
            '</Relationships>'),
        'xl/workbook.xml': (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            '<sheets><sheet name="Progress" sheetId="1" r:id="rId1"/></sheets></workbook>'),
        'xl/_rels/workbook.xml.rels': (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>'
            '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
            '</Relationships>'),
        'xl/styles.xml': (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            '<fonts count="1"><font><sz val="11"/><name val="Calibri"/></font></fonts>'
            '<fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills>'
            '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
            '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
            '<cellXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/></cellXfs>'
            '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>'
            '</styleSheet>'),
        'xl/worksheets/sheet1.xml': sheet,
    }
    buf = BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, content in files.items():
            z.writestr(name, content)
    return buf.getvalue()


def xlsx_to_dataframe(file_bytes):
    """Read the first sheet of an .xlsx file into a DataFrame of text values.
    Numbers in the 'date' column (Excel often turns "January 28" into a date)
    are converted back to "Month day"."""
    ns = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    rel_ns = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
    with zipfile.ZipFile(BytesIO(file_bytes)) as z:
        names = set(z.namelist())
        shared = []
        if 'xl/sharedStrings.xml' in names:
            root = _ET.fromstring(z.read('xl/sharedStrings.xml'))
            for si in root.findall('m:si', ns):
                shared.append(''.join(t.text or '' for t in si.iter('{%s}t' % ns['m'])))
        # first sheet listed in the workbook
        sheet_path = 'xl/worksheets/sheet1.xml'
        try:
            wb = _ET.fromstring(z.read('xl/workbook.xml'))
            first = wb.find('m:sheets/m:sheet', ns)
            rels = _ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
            for rel in rels:
                if rel.get('Id') == first.get(rel_ns):
                    target = rel.get('Target').lstrip('/')
                    sheet_path = target if target.startswith('xl/') else 'xl/' + target
        except (KeyError, AttributeError, _ET.ParseError):
            pass
        sheet = _ET.fromstring(z.read(sheet_path))

    def col_index(ref):
        letters = re.match(r'[A-Z]+', ref).group(0)
        n = 0
        for ch in letters:
            n = n * 26 + (ord(ch) - 64)
        return n - 1

    rows = []
    for row in sheet.iter('{%s}row' % ns['m']):
        values = {}
        for c in row.findall('m:c', ns):
            t = c.get('t')
            if t == 'inlineStr':
                val = ''.join(x.text or '' for x in c.iter('{%s}t' % ns['m']))
            else:
                v = c.find('m:v', ns)
                val = v.text if v is not None and v.text is not None else ''
                if t == 's' and val != '':
                    val = shared[int(val)]
            values[col_index(c.get('r'))] = val
        if values:
            width = max(values) + 1
            rows.append([values.get(j, '') for j in range(width)])
    if not rows:
        return pd.DataFrame()
    header = [str(h).strip() for h in rows[0]]
    body = [r + [''] * (len(header) - len(r)) for r in rows[1:]]
    df = pd.DataFrame([r[:len(header)] for r in body], columns=header)

    if 'date' in df.columns:
        def fix_date(v):
            try:
                serial = float(v)
            except (TypeError, ValueError):
                return v
            d = datetime.date(1899, 12, 30) + datetime.timedelta(days=int(serial))
            return f"{d.strftime('%B')} {d.day}"
        df['date'] = df['date'].map(fix_date)
    return df


def restore_publications(df):
    """Rebuild publications from a progress table.
    Returns (publications, resume_index, has_reviewed_column)."""
    def text(v):
        return '' if v is None or (isinstance(v, float) and pd.isna(v)) else str(v).strip()

    def split_topics(v):
        return [normalize_topic_name(t.strip()) for t in text(v).split('|') if t.strip()]

    required = {'gao_number', 'title', 'original_topics'}
    missing = required - set(df.columns)
    if missing:
        raise ValueError("missing column(s): " + ", ".join(sorted(missing)))

    has_reviewed = 'reviewed' in df.columns
    has_changes_cols = 'topics_added' in df.columns or 'topics_removed' in df.columns
    has_assigned = 'assigned_topics' in df.columns  # older format
    pubs, resume_index = [], 0
    for i, row in enumerate(df.to_dict('records')):
        original = split_topics(row.get('original_topics'))
        if has_changes_cols:
            # current format: original topics, plus added, minus removed
            removed = set(split_topics(row.get('topics_removed')))
            added = split_topics(row.get('topics_added'))
            assigned = [t for t in original if t not in removed]
            assigned += [t for t in added if t not in assigned]
        elif has_assigned:
            assigned = split_topics(row.get('assigned_topics')) or original.copy()
        else:
            assigned = original + [text(row[c]) for c in df.columns
                                   if c.startswith('additional_topic') and text(row[c])]
        notes = text(row.get('notes'))
        if has_reviewed:
            if text(row.get('reviewed')).upper() == 'Y':
                resume_index = i + 1
        elif set(assigned) != set(original) or notes:
            resume_index = i + 1
        gao = text(row.get('gao_number'))
        pubs.append({
            'gao_number': gao,
            'title': text(row.get('title')),
            'date': text(row.get('date')),
            'current_topics': original,
            'assigned_topics': assigned,
            'report_url': f"https://www.gao.gov/products/{gao}",
            'notes': notes,
        })
    if pubs:
        resume_index = min(resume_index, len(pubs) - 1)
    return pubs, resume_index, has_reviewed


# =============================================================================
# SIDEBAR - File Upload
# =============================================================================
def _file_id(f):
    """Identifier for an uploaded file, so each upload is processed only once."""
    return getattr(f, 'file_id', None) or f"{f.name}:{f.size}"


with st.sidebar:
    st.header("Document Management")

    uploaded_file = st.file_uploader(
        "Upload Month in Review",
        type=['docx', 'md'],
        help="Upload document (.docx or .md)",
    )

    restore_file = st.file_uploader(
        "Restore Progress",
        type=['csv', 'xlsx'],
        help="Upload a progress file you downloaded earlier (.csv or .xlsx) to continue where you left off",
        key="restore_file",
    )

    if st.session_state.publications:
        st.markdown("---")

        # Combined section header - use custom styled div instead of st.success
        st.markdown(
            '<div class="custom-status-box">Document Loaded</div>',
            unsafe_allow_html=True
        )
        st.markdown("**Backup Options**")
        st.caption("Auto-saved to browser after each publication")

        st.markdown(f"**File:** {st.session_state.loaded_file}")

        progress_df = progress_dataframe(st.session_state.publications,
                                         st.session_state.current_index)
        total_pubs = len(st.session_state.publications)
        progress_name = (f"progress_{min(st.session_state.current_index + 1, total_pubs)}"
                         f"_of_{total_pubs}")

        st.download_button(
            "Download Progress (.csv)",
            progress_df.to_csv(index=False),
            f"{progress_name}.csv",
            "text/csv",
            help="Manual backup - download work to your computer",
            use_container_width=True,
            key="download_progress_csv"
        )
        st.download_button(
            "Download Progress (.xlsx)",
            dataframe_to_xlsx(progress_df),
            f"{progress_name}.xlsx",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            help="Manual backup - download work to your computer",
            use_container_width=True,
            key="download_progress_xlsx"
        )

# =============================================================================
# FILE PROCESSING
# =============================================================================
# Each uploaded file is processed once (tracked by its id), so clicking around
# afterwards does not reload it and reset your place.
if uploaded_file and _file_id(uploaded_file) != st.session_state.get('doc_file_id'):
    st.session_state.doc_file_id = _file_id(uploaded_file)
    with st.spinner("Processing document..."):
        markdown_content = convert_to_markdown(uploaded_file.read(), uploaded_file.name)

        if markdown_content:
            pubs = parse_markdown(markdown_content)
            st.session_state.publications = pubs
            st.session_state.current_index = 0
            st.session_state.loaded_file = uploaded_file.name
            st.rerun()

if restore_file and _file_id(restore_file) != st.session_state.get('restore_file_id'):
    st.session_state.restore_file_id = _file_id(restore_file)
    try:
        data = restore_file.getvalue()
        if restore_file.name.lower().endswith('.xlsx'):
            restore_df = xlsx_to_dataframe(data)
        else:
            restore_df = pd.read_csv(BytesIO(data), dtype=str, keep_default_na=False)
        restored_pubs, resume_index, has_reviewed = restore_publications(restore_df)
        if not restored_pubs:
            raise ValueError("no publications found in the file")

        st.session_state.publications = restored_pubs
        st.session_state.current_index = resume_index
        st.session_state.loaded_file = f"Restored from {restore_file.name}"

        msg = (f"Restored {len(restored_pubs)} publications. "
               f"Resuming at #{resume_index + 1} of {len(restored_pubs)}.")
        if not has_reviewed:
            msg += " (Older file format - resume point based on detected changes only.)"
        st.session_state.restore_message = msg
        st.rerun()
    except Exception as e:
        st.sidebar.error(f"Could not restore from {restore_file.name}: {e}")


# =============================================================================
# HEADER
# =============================================================================
st.markdown('<p class="header-title">Month in Review - Topic Assignment</p>', unsafe_allow_html=True)
st.markdown("---")

if st.session_state.restore_message:
    st.success(st.session_state.restore_message)
    st.session_state.restore_message = None

# =============================================================================
# MAIN CONTENT
# =============================================================================
if st.session_state.publications is None:
    st.info("No document loaded. Please upload a file using the sidebar.")
    
    st.markdown('<p class="section-header">Getting Started</p>', unsafe_allow_html=True)
    st.markdown("""
    **What this tool does:**
    
    - Review publications one at a time
    - Assign to topic areas
    - Auto-save after each publication
    - Download results as .csv or .xlsx
    
    **Supported formats**: .docx, .md
    
    **To begin**: Open the sidebar and upload your document.
    
    **To continue earlier work**: Upload a saved progress file (.csv or .xlsx) under Restore Progress.
    """)

elif st.session_state.current_index >= len(st.session_state.publications):
    total = len(st.session_state.publications)
    df = progress_dataframe(st.session_state.publications,
                            st.session_state.current_index, all_reviewed=True)
    xlsx_bytes = dataframe_to_xlsx(df)
    results_xlsx = "publications_reviewed.xlsx"

    # Download the results automatically, once, right after the last Save & Next
    token = st.session_state.pop('auto_download_token', None)
    if token:
        import base64
        _auto_download(
            key=f"auto_download_{token}",
            data={
                "token": token,
                "filename": results_xlsx,
                "mime": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                "b64": base64.b64encode(xlsx_bytes).decode("ascii"),
            },
        )

    st.success(
        f"Review complete. All {total} publications are saved.\n\n"
        f"Your results were downloaded automatically as **{results_xlsx}**. "
        "If the download did not start, use the buttons below."
    )

    st.markdown('<p class="section-header">Download Results</p>', unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.download_button(
            "Download .xlsx",
            xlsx_bytes,
            results_xlsx,
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )
    with col2:
        st.download_button(
            "Download .csv",
            df.to_csv(index=False),
            "publications_reviewed.csv",
            "text/csv",
            use_container_width=True
        )
    with col3:
        md_output = create_markdown_output(st.session_state.publications, ALL_TOPICS)
        st.download_button(
            "Download Markdown",
            md_output,
            "month_review_updated.md",
            "text/markdown",
            use_container_width=True
        )

    # Go back to review or change something; the results can be downloaded again after
    col_back, col_new = st.columns(2)
    with col_back:
        st.button("⬅ Previous", use_container_width=True, on_click=back_to_last_publication)
    with col_new:
        if st.button("Start New Review", use_container_width=True):
            st.session_state.publications = None
            st.session_state.current_index = 0
            st.session_state.loaded_file = None
            st.session_state.doc_file_id = None
            st.session_state.restore_file_id = None
            st.rerun()

    with st.expander("View Changes"):
        changes = []
        for pub in st.session_state.publications:
            orig = pub['current_topics']
            assigned = pub.get('assigned_topics', pub['current_topics'])
            for topic in assigned:
                if topic not in orig:
                    changes.append(f"Added: {pub['gao_number']} - {topic}")
            for topic in orig:
                if topic not in assigned:
                    changes.append(f"Removed: {pub['gao_number']} - {topic}")

        if changes:
            st.write(f"**{len(changes)} changes:**")
            for change in changes:
                st.text(change)
        else:
            st.info("No changes made")

else:
    pub = st.session_state.publications[st.session_state.current_index]
    
    # Progress info above progress bar (1-based counting for display)
    progress_pct = int(((st.session_state.current_index + 1) / len(st.session_state.publications)) * 100)
    col_a, col_b = st.columns(2)
    with col_a:
        st.caption(f"**Publications:** {len(st.session_state.publications)}")
    with col_b:
        # Show 1-based progress (publication 1 of 85, not 0 of 85)
        current_pub_number = st.session_state.current_index + 1
        st.caption(f"**Progress:** {current_pub_number} / {len(st.session_state.publications)} ({progress_pct}%)")
    
    # Progress bar (0-based is fine for the bar itself)
    progress = st.session_state.current_index / len(st.session_state.publications)
    st.progress(progress)

    # Publication title, report number, and link to the report
    # (gao.gov blocks embedding its pages, so the report opens in a new browser tab)
    title_col, link_col = st.columns([2, 1], vertical_alignment="center")
    with title_col:
        st.markdown(f'<div class="pub-title">{pub["title"]}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="pub-meta"><strong>{pub["gao_number"]}</strong> • {pub["date"]}</div>', unsafe_allow_html=True)
    with link_col:
        st.link_button("Open Report in Browser", pub['report_url'], use_container_width=True)

    st.markdown('<hr class="pub-divider">', unsafe_allow_html=True)

    st.markdown('<p class="section-header">Select Topics</p>', unsafe_allow_html=True)

    original_topics = [t for t in pub['current_topics'] if t in ALL_TOPICS]
    current_assigned = [t for t in pub.get('assigned_topics', pub['current_topics']) if t in ALL_TOPICS]

    selected_topics = topic_box(
        ALL_TOPICS,
        original_topics,
        current_assigned,
        TOPIC_DEFINITIONS,
        box_id=f"pub_{st.session_state.current_index}",
    )

    col1, col2, col3 = st.columns([1, 1, 1.5])

    # Buttons use on_click callbacks so the page renders once with the new publication
    with col1:
        st.button("⬅ Previous", disabled=st.session_state.current_index == 0,
                  use_container_width=True, on_click=save_and_move, args=(-1,))
    with col2:
        st.button("No Changes →", use_container_width=True,
                  on_click=save_and_move, args=(1,))
    with col3:
        st.button("Save & Next", type="primary", use_container_width=True,
                  on_click=save_and_move, args=(1,))

    # Auto-save to browser localStorage after any button click
    import json
    publications_json = json.dumps(st.session_state.publications)
    st.components.v1.html(
        f"""
        <script>
        autoSaveToLocalStorage({publications_json}, {st.session_state.current_index});
        </script>
        """,
        height=0
    )