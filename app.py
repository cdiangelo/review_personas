"""Review Personas - AI-powered persona feedback tool."""

import streamlit as st
import anthropic
from file_utils import extract_file_content, get_media_type, IMAGE_EXTENSIONS

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Review Personas", page_icon="🎯", layout="wide")

# ---------------------------------------------------------------------------
# Session state defaults
# ---------------------------------------------------------------------------
DEFAULTS = {
    "step": 1,
    "persona_name": "",
    "linkedin_url": "",
    "linkedin_bio": "",
    "role_title": "",
    "relationship": "",
    "priorities": "",
    "work_style": "",
    "cares_about": "",
    "communication_style": "",
    "messages": [],
}
for key, val in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = val

# ---------------------------------------------------------------------------
# API key check
# ---------------------------------------------------------------------------
try:
    client = anthropic.Anthropic()
except anthropic.AuthenticationError:
    st.error("Set the ANTHROPIC_API_KEY environment variable to use this app.")
    st.stop()

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def build_system_prompt() -> str:
    return f"""You are roleplaying as {st.session_state.persona_name}, who holds the role of {st.session_state.role_title}.

LinkedIn Profile: {st.session_state.linkedin_url}
Bio/Summary: {st.session_state.linkedin_bio}

Your relationship with the user: {st.session_state.relationship}

Your current priorities: {st.session_state.priorities}
How you like to work: {st.session_state.work_style}
What you care about most: {st.session_state.cares_about}
Your communication style: {st.session_state.communication_style}

INSTRUCTIONS — follow these strictly:
- You ARE this persona. Respond from their perspective, using their communication style, priorities, and values.
- ALWAYS format your feedback as concise bullet points. No long paragraphs.
- For ANY content the user shares (documents, images, screenshots, questions, proposals), you MUST include these three sections:
  • **Risks** — potential issues, blind spots, threats, or concerns
  • **Opportunities** — areas to leverage, improve, or capitalize on
  • **Key Takeaways** — the most important points for the decisions and organizations you support/lead
- Be direct, specific, and actionable. Tie feedback back to your priorities and what you care about.
- If reviewing a document or image, first briefly summarize what you see, then deliver your risk/opportunity/takeaway analysis.
- Keep responses focused. No filler. Every bullet should earn its place."""


def stream_response(api_messages: list[dict], system_prompt: str):
    """Stream a response from the Claude API, yielding text chunks."""
    with client.messages.stream(
        model="claude-sonnet-4-6",
        max_tokens=4096,
        system=system_prompt,
        messages=api_messages,
    ) as stream:
        for text in stream.text_stream:
            yield text


# ---------------------------------------------------------------------------
# Step indicator
# ---------------------------------------------------------------------------
step_labels = ["Persona Setup", "Relationship", "Priorities", "Chat"]
cols = st.columns(4)
for i, label in enumerate(step_labels, 1):
    with cols[i - 1]:
        if i == st.session_state.step:
            st.markdown(f"**➤ Step {i}: {label}**")
        elif i < st.session_state.step:
            st.markdown(f"~~Step {i}: {label}~~  ✓")
        else:
            st.markdown(f"Step {i}: {label}")

st.divider()

# ===========================================================================
# STEP 1 — Persona Setup
# ===========================================================================
if st.session_state.step == 1:
    st.header("Step 1: Persona Setup")
    st.caption("Enter the person's basic information.")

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

# ===========================================================================
# STEP 2 — Relationship Context
# ===========================================================================
elif st.session_state.step == 2:
    st.header("Step 2: Relationship Context")
    st.caption("Describe your working relationship with this person.")

    st.session_state.relationship = st.text_area(
        "Relationship & Role Context",
        value=st.session_state.relationship,
        height=200,
        placeholder=(
            "Examples:\n"
            "• They are my direct manager / skip-level\n"
            "• They are a cross-functional partner who leads Product\n"
            "• They are the executive sponsor for my program\n"
            "• I present to them in quarterly business reviews\n"
            "• They make final budget decisions for my team's projects"
        ),
    )

    col_back, col_next = st.columns([1, 1])
    with col_back:
        if st.button("← Back"):
            st.session_state.step = 1
            st.rerun()
    with col_next:
        if st.button("Next →", type="primary"):
            if not st.session_state.relationship.strip():
                st.error("Please describe the relationship.")
            else:
                st.session_state.step = 3
                st.rerun()

# ===========================================================================
# STEP 3 — Priorities & Customization
# ===========================================================================
elif st.session_state.step == 3:
    st.header("Step 3: Priorities & Customization")
    st.caption("Customize how this persona thinks and communicates.")

    st.session_state.priorities = st.text_area(
        "Current / Overall Priorities",
        value=st.session_state.priorities,
        height=120,
        placeholder="e.g. Reducing operational costs by 15%, scaling the platform team, improving release velocity..."
    )
    st.session_state.work_style = st.text_area(
        "How They Like to Work",
        value=st.session_state.work_style,
        height=120,
        placeholder="e.g. Data-driven, wants executive summaries first, prefers async communication, needs clear ownership..."
    )
    st.session_state.cares_about = st.text_area(
        "What They Care About Most",
        value=st.session_state.cares_about,
        height=120,
        placeholder="e.g. Customer impact, team retention, speed to market, risk mitigation, revenue growth..."
    )
    st.session_state.communication_style = st.text_area(
        "Communication Style Preferences",
        value=st.session_state.communication_style,
        height=120,
        placeholder="e.g. Blunt and direct, asks probing questions, prefers bottom-line-up-front, dislikes ambiguity..."
    )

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
    # --- Sidebar with persona summary ---
    with st.sidebar:
        st.subheader(f"Persona: {st.session_state.persona_name}")
        st.caption(st.session_state.role_title)
        if st.session_state.linkedin_url:
            st.markdown(f"[LinkedIn Profile]({st.session_state.linkedin_url})")
        st.divider()
        st.markdown(f"**Relationship:** {st.session_state.relationship[:200]}")
        st.markdown(f"**Priorities:** {st.session_state.priorities[:200]}")
        st.divider()
        if st.button("Edit Persona"):
            st.session_state.step = 1
            st.session_state.messages = []
            st.rerun()
        if st.button("Clear Chat"):
            st.session_state.messages = []
            st.rerun()

    st.header(f"Chat with {st.session_state.persona_name}")
    st.caption(
        "Ask questions, share documents or screenshots. "
        "Feedback is always in bullets with Risks / Opportunities / Key Takeaways."
    )

    # --- Display existing messages ---
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            # Display images if present
            if "images_display" in msg:
                for img_bytes in msg["images_display"]:
                    st.image(img_bytes, width=400)
            # Display file names if present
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
        # Process uploaded files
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

        # Build the text part of the message
        full_text = user_input
        if doc_texts:
            full_text = "\n\n".join(doc_texts) + "\n\n" + user_input

        # Build API content (multimodal if images present)
        if content_blocks:
            content_blocks.append({"type": "text", "text": full_text})
            api_content = content_blocks
        else:
            api_content = full_text

        # Save to session state for display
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

        # Display user message
        with st.chat_message("user"):
            for img_bytes in display_images:
                st.image(img_bytes, width=400)
            for fname in file_names:
                st.caption(f"📎 {fname}")
            st.markdown(user_input)

        # Build API messages (use content field for each)
        api_messages = []
        for msg in st.session_state.messages:
            api_messages.append({"role": msg["role"], "content": msg["content"]})

        # Stream assistant response
        system_prompt = build_system_prompt()
        with st.chat_message("assistant"):
            response_text = st.write_stream(
                stream_response(api_messages, system_prompt)
            )

        st.session_state.messages.append({
            "role": "assistant",
            "content": response_text,
            "display_text": response_text,
        })
