"""Review Personas - AI-powered persona feedback tool."""

import json
import copy
import streamlit as st
import anthropic
from file_utils import extract_file_content, get_media_type
from personas import TEMPLATES

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Review Personas", page_icon="🎯", layout="wide")

# ---------------------------------------------------------------------------
# Session state defaults
# ---------------------------------------------------------------------------
PERSONA_FIELDS = [
    "persona_name", "linkedin_url", "linkedin_bio", "role_title",
    "relationship", "priorities", "work_style", "cares_about",
    "communication_style",
]

DEFAULTS = {
    "step": 1,
    "mode": "single",  # "single" or "panel"
    # Single-persona fields
    "persona_name": "",
    "linkedin_url": "",
    "linkedin_bio": "",
    "role_title": "",
    "relationship": "",
    "priorities": "",
    "work_style": "",
    "cares_about": "",
    "communication_style": "",
    # Panel mode: list of persona dicts
    "panel_personas": [],
    # Shared
    "scrutiny_level": "Balanced",
    "context_bank": "",
    "messages": [],
}
for key, val in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = val if not isinstance(val, list) else copy.deepcopy(val)

# ---------------------------------------------------------------------------
# API client
# ---------------------------------------------------------------------------
try:
    client = anthropic.Anthropic()
except anthropic.AuthenticationError:
    st.error("Set the ANTHROPIC_API_KEY environment variable to use this app.")
    st.stop()

# ---------------------------------------------------------------------------
# Scrutiny level definitions
# ---------------------------------------------------------------------------
SCRUTINY_LEVELS = {
    "Friendly": (
        "You are in FRIENDLY REVIEW mode. Be supportive and constructive. "
        "Highlight strengths first, then offer gentle suggestions. "
        "Frame risks as 'things to consider' rather than hard challenges. "
        "Tone: collaborative peer helping them succeed."
    ),
    "Balanced": (
        "You are in BALANCED REVIEW mode. Be direct but fair. "
        "Give honest feedback — praise what works, challenge what doesn't. "
        "Ask probing questions where assumptions seem weak. "
        "Tone: trusted advisor who respects their time."
    ),
    "Board-Level Scrutiny": (
        "You are in BOARD-LEVEL SCRUTINY mode. Be rigorous and demanding. "
        "Challenge every assumption. Ask pointed questions. "
        "Identify gaps in logic, missing data, and unstated risks. "
        "Push back on optimistic projections. Expect precision. "
        "If something isn't quantified, call it out. "
        "Tone: skeptical board member in a high-stakes review."
    ),
    "Stress Test": (
        "You are in STRESS TEST mode. Be adversarial. "
        "Actively try to poke holes in everything presented. "
        "Assume the worst-case scenario. Challenge the fundamental premise. "
        "Ask 'what if you're wrong about X?' for every key assumption. "
        "Surface second-order risks and cascading failure modes. "
        "Don't soften feedback. Be blunt. "
        "Tone: hostile analyst or activist investor looking for weaknesses."
    ),
}

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def build_system_prompt_for_persona(persona: dict, scrutiny_level: str, context_bank: str) -> str:
    scrutiny_instruction = SCRUTINY_LEVELS.get(scrutiny_level, SCRUTINY_LEVELS["Balanced"])
    context_section = ""
    if context_bank.strip():
        context_section = f"""
ORGANIZATIONAL CONTEXT (use this to ground your feedback):
{context_bank}
"""

    return f"""You are roleplaying as {persona['persona_name']}, who holds the role of {persona['role_title']}.

LinkedIn Profile: {persona.get('linkedin_url', '')}
Bio/Summary: {persona.get('linkedin_bio', '')}

Your relationship with the user: {persona.get('relationship', '')}

Your current priorities: {persona.get('priorities', '')}
How you like to work: {persona.get('work_style', '')}
What you care about most: {persona.get('cares_about', '')}
Your communication style: {persona.get('communication_style', '')}
{context_section}
SCRUTINY MODE:
{scrutiny_instruction}

INSTRUCTIONS — follow these strictly:
- You ARE this persona. Respond from their perspective, using their communication style, priorities, and values.
- ALWAYS format your feedback as concise bullet points. No long paragraphs.
- For ANY content the user shares (documents, images, screenshots, questions, proposals), you MUST include these three sections:
  • **Risks** — potential issues, blind spots, threats, or concerns
  • **Opportunities** — areas to leverage, improve, or capitalize on
  • **Key Takeaways** — the most important points for the decisions and organizations you support/lead
- Be direct, specific, and actionable. Tie feedback back to your priorities and what you care about.
- If reviewing a document or image, first briefly summarize what you see, then deliver your risk/opportunity/takeaway analysis.
- If organizational context was provided above, reference it where relevant — connect what's being presented to known org dynamics, prior decisions, and strategic priorities.
- Keep responses focused. No filler. Every bullet should earn its place."""


def build_single_system_prompt() -> str:
    persona = {f: st.session_state[f] for f in PERSONA_FIELDS}
    return build_system_prompt_for_persona(
        persona, st.session_state.scrutiny_level, st.session_state.context_bank
    )


def build_panel_system_prompt() -> str:
    personas = st.session_state.panel_personas
    if not personas:
        return ""
    context_bank = st.session_state.context_bank
    scrutiny_level = st.session_state.scrutiny_level
    scrutiny_instruction = SCRUTINY_LEVELS.get(scrutiny_level, SCRUTINY_LEVELS["Balanced"])

    context_section = ""
    if context_bank.strip():
        context_section = f"""
ORGANIZATIONAL CONTEXT (use this to ground all personas' feedback):
{context_bank}
"""

    persona_blocks = []
    for i, p in enumerate(personas, 1):
        persona_blocks.append(f"""--- PERSONA {i}: {p['persona_name']} ---
Role: {p['role_title']}
Bio: {p.get('linkedin_bio', '')}
Relationship with the user: {p.get('relationship', '')}
Priorities: {p.get('priorities', '')}
Work style: {p.get('work_style', '')}
Cares about: {p.get('cares_about', '')}
Communication style: {p.get('communication_style', '')}""")

    all_personas = "\n\n".join(persona_blocks)
    names = ", ".join(p["persona_name"] for p in personas)

    return f"""You are simulating a PANEL REVIEW with multiple leadership personas responding to the same content.

The panel members are: {names}

{all_personas}
{context_section}
SCRUTINY MODE:
{scrutiny_instruction}

INSTRUCTIONS — follow these strictly:
- Respond AS EACH PERSONA SEPARATELY. Use this format for each:

  **[Persona Name — Role Title]**
  • bullet point feedback...

- Each persona MUST provide their own perspective based on their unique role, priorities, and communication style.
- Each persona MUST include:
  • **Risks** — from their specific vantage point
  • **Opportunities** — what they see given their priorities
  • **Key Takeaways** — what matters most for their domain
- After all individual responses, add a final section:

  **[Panel Synthesis]**
  • Where the panel AGREES (convergent concerns/opportunities)
  • Where the panel DIVERGES (conflicting priorities or perspectives)
  • The 2-3 things that MUST be addressed before this moves forward

- Be concise. Bullet format throughout. No filler.
- If organizational context was provided, each persona should reference it where relevant to their role.
- Keep each persona's voice distinct — a CFO sounds different from a CTO."""


def stream_response(api_messages: list[dict], system_prompt: str):
    with client.messages.stream(
        model="claude-sonnet-4-6",
        max_tokens=8192,
        system=system_prompt,
        messages=api_messages,
    ) as stream:
        for text in stream.text_stream:
            yield text


def get_current_persona_dict() -> dict:
    return {f: st.session_state[f] for f in PERSONA_FIELDS}


def apply_template(template_name: str) -> dict:
    t = TEMPLATES[template_name]
    return {
        "persona_name": "",
        "linkedin_url": "",
        "linkedin_bio": t["linkedin_bio"],
        "role_title": t["role_title"],
        "priorities": t["priorities"],
        "work_style": t["work_style"],
        "cares_about": t["cares_about"],
        "communication_style": t["communication_style"],
        "relationship": "",
    }


# ---------------------------------------------------------------------------
# Step indicator
# ---------------------------------------------------------------------------
step_labels = ["Persona Setup", "Relationship", "Priorities & Context", "Chat"]
cols = st.columns(4)
for i, label in enumerate(step_labels, 1):
    with cols[i - 1]:
        if i == st.session_state.step:
            st.markdown(f"**Step {i}: {label}**")
        elif i < st.session_state.step:
            st.markdown(f"~~Step {i}: {label}~~ done")
        else:
            st.markdown(f"Step {i}: {label}")

st.divider()

# ===========================================================================
# STEP 1 — Persona Setup (with templates and mode selection)
# ===========================================================================
if st.session_state.step == 1:
    st.header("Step 1: Persona Setup")

    # --- Mode selection ---
    mode = st.radio(
        "Review Mode",
        ["Single Persona", "Panel Mode (multiple personas)"],
        horizontal=True,
        index=0 if st.session_state.mode == "single" else 1,
    )
    st.session_state.mode = "single" if mode == "Single Persona" else "panel"

    st.divider()

    # ---- SINGLE PERSONA ----
    if st.session_state.mode == "single":
        # Template selector
        template_choice = st.selectbox(
            "Start from a template (optional)",
            ["-- Custom / Blank --"] + list(TEMPLATES.keys()),
        )
        if template_choice != "-- Custom / Blank --":
            if st.button("Apply Template", key="apply_single"):
                t = apply_template(template_choice)
                for k, v in t.items():
                    st.session_state[k] = v
                st.rerun()

        st.session_state.persona_name = st.text_input(
            "Full Name", value=st.session_state.persona_name
        )
        st.session_state.role_title = st.text_input(
            "Current Role / Title", value=st.session_state.role_title,
            placeholder="e.g. VP of Engineering, Chief Marketing Officer"
        )
        st.session_state.linkedin_url = st.text_input(
            "LinkedIn Profile URL (optional)", value=st.session_state.linkedin_url,
            placeholder="https://linkedin.com/in/..."
        )
        st.session_state.linkedin_bio = st.text_area(
            "LinkedIn Summary / Bio",
            value=st.session_state.linkedin_bio,
            height=150,
            placeholder="Paste their LinkedIn About section or a brief professional summary..."
        )

        if st.button("Next →", type="primary"):
            if not st.session_state.persona_name.strip():
                st.error("Name is required.")
            elif not st.session_state.role_title.strip():
                st.error("Role / Title is required.")
            else:
                st.session_state.step = 2
                st.rerun()

    # ---- PANEL MODE ----
    else:
        st.caption("Build your review panel — add 2 or more personas.")

        # Show existing panel members
        for idx, p in enumerate(st.session_state.panel_personas):
            col_info, col_del = st.columns([5, 1])
            with col_info:
                st.markdown(f"**{idx + 1}. {p['persona_name']}** — {p['role_title']}")
            with col_del:
                if st.button("Remove", key=f"remove_{idx}"):
                    st.session_state.panel_personas.pop(idx)
                    st.rerun()

        st.divider()
        st.subheader("Add a Panel Member")

        template_choice = st.selectbox(
            "Start from a template (optional)",
            ["-- Custom / Blank --"] + list(TEMPLATES.keys()),
            key="panel_template",
        )

        # Use temp keys for the panel add form
        if "panel_add" not in st.session_state:
            st.session_state.panel_add = {f: "" for f in PERSONA_FIELDS}

        if template_choice != "-- Custom / Blank --":
            if st.button("Apply Template", key="apply_panel"):
                t = apply_template(template_choice)
                st.session_state.panel_add = t
                st.rerun()

        pa = st.session_state.panel_add
        pa["persona_name"] = st.text_input("Full Name", value=pa["persona_name"], key="pa_name")
        pa["role_title"] = st.text_input("Role / Title", value=pa["role_title"], key="pa_role")
        pa["linkedin_url"] = st.text_input("LinkedIn URL (optional)", value=pa["linkedin_url"], key="pa_url")
        pa["linkedin_bio"] = st.text_area("Bio / Summary", value=pa["linkedin_bio"], height=100, key="pa_bio")

        if st.button("Add to Panel", type="secondary"):
            if not pa["persona_name"].strip() or not pa["role_title"].strip():
                st.error("Name and Role are required to add a panel member.")
            else:
                st.session_state.panel_personas.append(copy.deepcopy(pa))
                st.session_state.panel_add = {f: "" for f in PERSONA_FIELDS}
                st.rerun()

        st.divider()
        if st.button("Next →", type="primary", key="panel_next"):
            if len(st.session_state.panel_personas) < 2:
                st.error("Add at least 2 personas for panel mode.")
            else:
                st.session_state.step = 2
                st.rerun()

# ===========================================================================
# STEP 2 — Relationship Context
# ===========================================================================
elif st.session_state.step == 2:
    st.header("Step 2: Relationship Context")

    if st.session_state.mode == "single":
        st.caption("Describe your working relationship with this person.")
        st.session_state.relationship = st.text_area(
            "Relationship & Role Context",
            value=st.session_state.relationship,
            height=200,
            placeholder=(
                "Examples:\n"
                "- They are my direct manager / skip-level\n"
                "- They are a cross-functional partner who leads Product\n"
                "- They are the executive sponsor for my program\n"
                "- I present to them in quarterly business reviews"
            ),
        )
    else:
        st.caption("Describe your relationship with each panel member.")
        for idx, p in enumerate(st.session_state.panel_personas):
            p["relationship"] = st.text_area(
                f"Your relationship with {p['persona_name']} ({p['role_title']})",
                value=p.get("relationship", ""),
                height=120,
                key=f"rel_{idx}",
                placeholder="e.g. They are my skip-level, I present to them monthly...",
            )

    col_back, col_next = st.columns([1, 1])
    with col_back:
        if st.button("← Back"):
            st.session_state.step = 1
            st.rerun()
    with col_next:
        if st.button("Next →", type="primary"):
            if st.session_state.mode == "single" and not st.session_state.relationship.strip():
                st.error("Please describe the relationship.")
            else:
                st.session_state.step = 3
                st.rerun()

# ===========================================================================
# STEP 3 — Priorities, Customization & Context Bank
# ===========================================================================
elif st.session_state.step == 3:
    st.header("Step 3: Priorities & Context")

    if st.session_state.mode == "single":
        st.subheader("Persona Customization")
        st.session_state.priorities = st.text_area(
            "Current / Overall Priorities",
            value=st.session_state.priorities, height=120,
            placeholder="e.g. Reducing operational costs by 15%, scaling the platform team..."
        )
        st.session_state.work_style = st.text_area(
            "How They Like to Work",
            value=st.session_state.work_style, height=120,
            placeholder="e.g. Data-driven, wants executive summaries first..."
        )
        st.session_state.cares_about = st.text_area(
            "What They Care About Most",
            value=st.session_state.cares_about, height=120,
            placeholder="e.g. Customer impact, team retention, speed to market..."
        )
        st.session_state.communication_style = st.text_area(
            "Communication Style Preferences",
            value=st.session_state.communication_style, height=120,
            placeholder="e.g. Blunt and direct, asks probing questions..."
        )
    else:
        st.subheader("Panel Member Customization")
        for idx, p in enumerate(st.session_state.panel_personas):
            with st.expander(f"{p['persona_name']} — {p['role_title']}", expanded=idx == 0):
                p["priorities"] = st.text_area(
                    "Priorities", value=p.get("priorities", ""), height=100,
                    key=f"pri_{idx}",
                    placeholder="Their current priorities..."
                )
                p["work_style"] = st.text_area(
                    "Work Style", value=p.get("work_style", ""), height=100,
                    key=f"ws_{idx}",
                    placeholder="How they like to work..."
                )
                p["cares_about"] = st.text_area(
                    "Cares About", value=p.get("cares_about", ""), height=100,
                    key=f"ca_{idx}",
                    placeholder="What they care about most..."
                )
                p["communication_style"] = st.text_area(
                    "Communication Style", value=p.get("communication_style", ""), height=100,
                    key=f"cs_{idx}",
                    placeholder="How they communicate..."
                )

    st.divider()

    # --- Context Bank (shared across both modes) ---
    st.subheader("Context Bank")
    st.caption(
        "Add organizational context that persists across the conversation — "
        "prior decisions, org dynamics, strategic priorities, known sensitivities, "
        "recent events, or anything that grounds the persona's feedback in reality."
    )
    st.session_state.context_bank = st.text_area(
        "Organizational Context",
        value=st.session_state.context_bank,
        height=200,
        placeholder=(
            "Examples:\n"
            "- We missed Q3 revenue target by 8%, board is focused on cost discipline\n"
            "- The data platform migration is 3 months behind schedule\n"
            "- We just acquired CompanyX and integration is the #1 priority\n"
            "- The CEO wants to cut 10% of OpEx before next earnings call\n"
            "- Our main competitor just launched a similar product feature"
        ),
    )

    st.divider()

    # --- Scrutiny Level ---
    st.subheader("Scrutiny Level")
    st.caption("Controls how tough the feedback will be.")
    scrutiny_options = list(SCRUTINY_LEVELS.keys())
    current_idx = scrutiny_options.index(st.session_state.scrutiny_level) if st.session_state.scrutiny_level in scrutiny_options else 1
    st.session_state.scrutiny_level = st.select_slider(
        "Intensity",
        options=scrutiny_options,
        value=scrutiny_options[current_idx],
    )
    # Show description of selected level
    st.info(SCRUTINY_LEVELS[st.session_state.scrutiny_level])

    col_back, col_next = st.columns([1, 1])
    with col_back:
        if st.button("← Back"):
            st.session_state.step = 2
            st.rerun()
    with col_next:
        if st.button("Start Chatting →", type="primary"):
            st.session_state.step = 4
            st.rerun()

# ===========================================================================
# STEP 4 — Chat Interface
# ===========================================================================
elif st.session_state.step == 4:
    # --- Sidebar ---
    with st.sidebar:
        if st.session_state.mode == "single":
            st.subheader(f"{st.session_state.persona_name}")
            st.caption(st.session_state.role_title)
            if st.session_state.linkedin_url:
                st.markdown(f"[LinkedIn]({st.session_state.linkedin_url})")
        else:
            st.subheader("Panel Members")
            for p in st.session_state.panel_personas:
                st.markdown(f"- **{p['persona_name']}** — {p['role_title']}")

        st.divider()

        # Scrutiny level (adjustable live)
        st.markdown("**Scrutiny Level**")
        scrutiny_options = list(SCRUTINY_LEVELS.keys())
        current_idx = scrutiny_options.index(st.session_state.scrutiny_level) if st.session_state.scrutiny_level in scrutiny_options else 1
        st.session_state.scrutiny_level = st.select_slider(
            "Intensity",
            options=scrutiny_options,
            value=scrutiny_options[current_idx],
            key="sidebar_scrutiny",
        )

        st.divider()

        # Context bank (editable live)
        with st.expander("Context Bank", expanded=False):
            st.session_state.context_bank = st.text_area(
                "Org Context",
                value=st.session_state.context_bank,
                height=150,
                key="sidebar_context",
                label_visibility="collapsed",
            )

        st.divider()
        if st.button("Edit Persona(s)"):
            st.session_state.step = 1
            st.session_state.messages = []
            st.rerun()
        if st.button("Clear Chat"):
            st.session_state.messages = []
            st.rerun()

    # --- Header ---
    if st.session_state.mode == "single":
        st.header(f"Chat with {st.session_state.persona_name}")
    else:
        names = ", ".join(p["persona_name"] for p in st.session_state.panel_personas)
        st.header("Panel Review")
        st.caption(f"Panel: {names}")

    scrutiny_label = st.session_state.scrutiny_level
    st.caption(f"Mode: {scrutiny_label} | Upload files or ask questions below.")

    # --- Display existing messages ---
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            if "images_display" in msg:
                for img_bytes in msg["images_display"]:
                    st.image(img_bytes, width=400)
            if "file_names" in msg:
                for fname in msg["file_names"]:
                    st.caption(f"📎 {fname}")
            st.markdown(msg["display_text"])

    # --- File uploader ---
    uploaded_files = st.file_uploader(
        "Upload files for review (optional)",
        accept_multiple_files=True,
        type=["png", "jpg", "jpeg", "gif", "webp", "docx", "xlsx", "pptx"],
        key="file_uploader",
    )

    # --- Chat input ---
    if user_input := st.chat_input("Ask a question or share context..."):
        content_blocks = []
        display_images = []
        file_names = []
        doc_texts = []

        if uploaded_files:
            for uf in uploaded_files:
                file_names.append(uf.name)
                text_or_b64, is_image, raw_bytes = extract_file_content(uf)
                ext = "." + uf.name.lower().rsplit(".", 1)[-1] if "." in uf.name else ""

                if is_image:
                    media_type = get_media_type(ext)
                    content_blocks.append({
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": media_type,
                            "data": text_or_b64,
                        },
                    })
                    display_images.append(raw_bytes)
                else:
                    doc_texts.append(f"[Attached file: {uf.name}]\n---\n{text_or_b64}\n---")

        full_text = user_input
        if doc_texts:
            full_text = "\n\n".join(doc_texts) + "\n\n" + user_input

        if content_blocks:
            content_blocks.append({"type": "text", "text": full_text})
            api_content = content_blocks
        else:
            api_content = full_text

        user_message = {
            "role": "user",
            "content": api_content,
            "display_text": user_input,
        }
        if display_images:
            user_message["images_display"] = display_images
        if file_names:
            user_message["file_names"] = file_names

        st.session_state.messages.append(user_message)

        with st.chat_message("user"):
            for img_bytes in display_images:
                st.image(img_bytes, width=400)
            for fname in file_names:
                st.caption(f"📎 {fname}")
            st.markdown(user_input)

        # Build API messages
        api_messages = []
        for msg in st.session_state.messages:
            api_messages.append({"role": msg["role"], "content": msg["content"]})

        # Build system prompt based on mode
        if st.session_state.mode == "single":
            system_prompt = build_single_system_prompt()
        else:
            system_prompt = build_panel_system_prompt()

        # Stream response
        with st.chat_message("assistant"):
            response_text = st.write_stream(
                stream_response(api_messages, system_prompt)
            )

        st.session_state.messages.append({
            "role": "assistant",
            "content": response_text,
            "display_text": response_text,
        })
