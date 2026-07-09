# ui/app.py
import streamlit as st
import requests
import json

# ── Page Config ──────────────────────────────────────────────────
st.set_page_config(
    page_title = "Healthcare AI Assistant",
    page_icon  = "🏥",
    layout     = "wide"
)

BASE_URL = "http://localhost:8000"

# ── Custom CSS ───────────────────────────────────────────────────
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #1e3a5f, #2980b9);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 20px;
    }
    .agent-badge {
        background: #2980b9;
        color: white;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: bold;
    }
    .source-badge {
        background: #27ae60;
        color: white;
        padding: 2px 8px;
        border-radius: 10px;
        font-size: 11px;
        margin: 2px;
    }
    .warning-box {
        background: #fff3cd;
        border-left: 4px solid #ffc107;
        color: #000000;
        padding: 10px;
        border-radius: 5px;
        margin: 10px 0;
    }
    .abnormal-box {
        background: #ffeeba;
        color: #000000;
        border-left: 4px solid #dc3545;
        padding: 10px;
        border-radius: 5px;
        margin: 5px 0;
    }
    .normal-box {
        background: #d4edda;
        border-left: 4px solid #28a745;
        padding: 10px;
        border-radius: 5px;
        margin: 5px 0;
    }
    .chat-user {
        background: #e3f2fd;
        color: #000000;
        padding: 12px;
        border-radius: 10px;
        margin: 5px 0;
        border-left: 4px solid #2196F3;
    }
    .chat-assistant {
        background: #f5f5f5;
        color: #000000;
        padding: 12px;
        border-radius: 10px;
        margin: 5px 0;
        border-left: 4px solid #4CAF50;
    }
</style>
""", unsafe_allow_html=True)

# ── Header ───────────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1>🏥 Healthcare AI Assistant</h1>
</div>
""", unsafe_allow_html=True)

# ── Initialize Session State ─────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "selected_tab" not in st.session_state:
    st.session_state.selected_tab = "Chat"

# ── Sidebar ──────────────────────────────────────────────────────
with st.sidebar:
    st.image("https://img.icons8.com/color/96/hospital.png", width=80)
    st.title("Navigation")

    tab = st.radio(
        "Select Feature",
        [
            "💬 Chat Assistant",
            "💊 Drug Information",
            "🔬 Lab Report Analyzer",
            "📅 Appointment Booking",
            "📚 Medical Research",
            "🤖 Multi-Agent Mode",
        ]
    )

    st.divider()
    st.markdown("### Active Agents")
    agents = [
        ("🧠", "Medical Knowledge"),
        ("💊", "Drug Information"),
        ("🔬", "Document Analysis"),
        ("📅", "Appointment"),
        ("📚", "Research"),
    ]
    for icon, name in agents:
        st.markdown(f"{icon} {name} Agent ✅")

    st.divider()
    if st.button("🗑️ Clear Chat History"):
        st.session_state.messages = []
        st.rerun()

    st.divider()
    st.markdown("### ⚠️ Disclaimer")
    st.caption(
        "This AI assistant provides information only. "
        "Always consult a qualified healthcare provider "
        "for medical decisions."
    )

# ════════════════════════════════════════════════════════════════
# TAB 1 — CHAT ASSISTANT
# ════════════════════════════════════════════════════════════════
if tab == "💬 Chat Assistant":
    st.subheader("💬 Chat with Healthcare Assistant")

    # Quick question buttons
    st.markdown("**Quick Questions:**")
    col1, col2, col3, col4 = st.columns(4)

    quick_q = None
    with col1:
        if st.button("🩺 Diabetes symptoms"):
            quick_q = "What are the symptoms of diabetes?"
    with col2:
        if st.button("❤️ Heart disease"):
            quick_q = "What causes heart disease?"
    with col3:
        if st.button("💊 Metformin info"):
            quick_q = "Tell me about Metformin"
    with col4:
        if st.button("🏥 Hospital FAQ"):
            quick_q = "What are hospital visiting hours?"

    st.divider()

    # Display chat history
    for msg in st.session_state.messages:
        if msg["role"] == "user":
            st.markdown(
                f'<div class="chat-user">👤 <b>You:</b> {msg["content"]}</div>',
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                f'<div class="chat-assistant">🤖 <b>Assistant:</b> {msg["content"]}</div>',
                unsafe_allow_html=True
            )
            if msg.get("agent"):
                st.markdown(
                    f'<span class="agent-badge">🤖 {msg["agent"]} Agent</span>',
                    unsafe_allow_html=True
                )
            if msg.get("sources"):
                for src in msg["sources"]:
                    st.markdown(
                        f'<span class="source-badge">📄 {src}</span>',
                        unsafe_allow_html=True
                    )

    # Chat input
    user_input = st.chat_input("Ask a healthcare question...")

    # Handle quick questions
    if quick_q:
        user_input = quick_q

    if user_input:
        # Add user message
        st.session_state.messages.append({
            "role":    "user",
            "content": user_input
        })

        # Call API
        with st.spinner("🔍 Analyzing your question..."):
            try:
                response = requests.post(
                    f"{BASE_URL}/query",
                    json={"query": user_input},
                    timeout=30
                )
                data = response.json()

                if data.get("success"):
                    st.session_state.messages.append({
                        "role":    "assistant",
                        "content": data["answer"],
                        "agent":   data.get("agent", ""),
                        "sources": data.get("sources", [])
                    })
                else:
                    st.error(f"Error: {data.get('error')}")

            except requests.exceptions.ConnectionError:
                st.error(
                    "Cannot connect to API. "
                    "Make sure `python run_api.py` is running."
                )

        st.rerun()

# ════════════════════════════════════════════════════════════════
# TAB 2 — DRUG INFORMATION
# ════════════════════════════════════════════════════════════════
elif tab == "💊 Drug Information":
    st.subheader("💊 Drug Information Lookup")

    common_drugs = [
        "Metformin", "Amlodipine", "Paracetamol",
        "Aspirin", "Atorvastatin", "Lisinopril",
        "Omeprazole", "Amoxicillin"
    ]

    col1, col2 = st.columns([2, 1])

    with col1:
        drug_query = st.text_input(
            "Enter drug name or question:",
            placeholder="e.g. Tell me about Metformin"
        )

    with col2:
        selected_drug = st.selectbox(
            "Or select common drug:",
            [""] + common_drugs
        )

    if selected_drug:
        drug_query = f"Tell me about {selected_drug}"

    if st.button("🔍 Get Drug Information", type="primary"):
        if drug_query:
            with st.spinner("Fetching drug information..."):
                try:
                    response = requests.post(
                        f"{BASE_URL}/drug",
                        json={"query": drug_query},
                        timeout=30
                    )
                    data = response.json()

                    if data.get("success") and data.get("answer"):
                        st.success("✅ Drug information retrieved")
                        st.markdown("### 💊 Drug Information")
                        st.markdown(
                            f'<div style="background:#262730; padding:16px; '
                            f'border-radius:10px; border-left:5px solid #2980b9; '
                            f'color:black !important; '
                            f'-webkit-text-fill-color:black !important;">'
                            f'<span style="color:black !important; '
                            f'-webkit-text-fill-color:black !important;">'
                            f'{data["answer"]}'
                            f'</span>'
                            f'</div>',
                            unsafe_allow_html=True
                        )
                        st.markdown(
                            '<div class="warning-box">'
                            '<span style="color:black !important;">'
                            '⚠️ <b>Important:</b> Never change your '
                            'medication without consulting your doctor '
                            'or pharmacist.'
                            '</span></div>',
                            unsafe_allow_html=True
                        )
                        st.caption(f"Source: {', '.join(data.get('sources', []))}")
                        # ── Clickable source verification link ──────────────────
                        verification_url = data.get("verification_url")
                        product_title    = data.get("product_title")
                        
                        if verification_url:
                            st.markdown(
                                f'<p style="color:white !important; margin-top:10px;">'
                                f'📄 <b>Product:</b> {product_title}<br>'
                                f'🔗 <a href="{verification_url}" target="_blank" '
                                f'style="color:#5dade2 !important; text-decoration:underline;">'
                                f'View official source label on DailyMed</a>'
                                f'</p>',
                                unsafe_allow_html=True
                            )
                    else:
                        st.warning(
                            data.get("answer") or
                            data.get("error") or
                            "No information returned for this drug."
                        )

                except Exception as e:
                    st.error(f"Error: {e}")
        else:
            st.warning("Please enter a drug name")

# ════════════════════════════════════════════════════════════════
# TAB 3 — LAB REPORT ANALYZER
# ════════════════════════════════════════════════════════════════
elif tab == "🔬 Lab Report Analyzer":
    st.subheader("🔬 Lab Report Analyzer")
    st.caption("Upload a PDF blood test or lab report for AI analysis")

    st.markdown(
        '<div class="warning-box">'
        '⚠️ This tool extracts and explains lab values. '
        'It does NOT provide medical diagnosis. '
        'Always consult your doctor for interpretation.'
        '</div>',
        unsafe_allow_html=True
    )

    uploaded_file = st.file_uploader(
        "Upload Lab Report (PDF)",
        type=["pdf"]
    )

    query = st.text_input(
        "Question about your report (optional):",
        value="Analyze the attached laboratory report and extract all available information in a structured JSON format. Identify and capture: patient demographics (name, age, gender, patient ID), laboratory details, report date, specimen type, test names, test categories, measured values, units, reference ranges, abnormal/high/low/critical flags, interpretation comments, methodology (if available), and physician information. Normalize test names where possible, preserve original values exactly as written, and detect duplicate or repeated tests. For each test, determine whether the result is Normal, High, Low, Critical High, Critical Low, Positive, Negative, Reactive, Non-Reactive, or Inconclusive based on the provided reference range. Calculate derived insights such as trends, ratios, and clinically relevant observations when sufficient data exists. Return all extracted data, abnormalities, missing values, OCR uncertainties, summary findings, and recommended follow-up tests in a machine-readable format. Do not omit any test, note, footnote, comment, table entry, or reference value present in the report."

    )

    if uploaded_file and st.button("🔬 Analyze Report", type="primary"):
        with st.spinner("📄 Extracting and analyzing lab values..."):
            try:
                response = requests.post(
                    f"{BASE_URL}/analyze/lab",
                    files={"file": (
                        uploaded_file.name,
                        uploaded_file.getvalue(),
                        "application/pdf"
                    )},
                    data={"query": query},
                    timeout=60
                )
                data = response.json()

                if data.get("success"):
                    st.success("✅ Lab report analyzed successfully")

                    # Summary metrics
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric(
                            "Total Values Found",
                            data.get("abnormal_count", 0) +
                            data.get("normal_count", 0)
                        )
                    with col2:
                        st.metric(
                            "⚠️ Abnormal",
                            data.get("abnormal_count", 0),
                            delta=None
                        )
                    with col3:
                        st.metric(
                            "✅ Normal",
                            data.get("normal_count", 0)
                        )

                    # Abnormal findings
                    if data.get("abnormal_findings"):
                        st.markdown("### ⚠️ Abnormal Findings — Source Verified")
                        for f in data["abnormal_findings"]:
                            confidence = f.get("confidence_score", "N/A")
                            source_url = f.get("range_source_url", "")
                            source_text = f.get("range_source", "")
                            source_html = (
                                f'<a href="{source_url}" target="_blank" style="color:#5dade2 !important;">{source_text}</a>'
                                if source_url else source_text
                            )

                            st.markdown(
                                f'<div class="abnormal-box">'
                                f'<span style="color:white !important;">'
                                f'<b>{f["test"].upper()}</b>: {f["value"]} {f.get("unit","")} '
                                f'({f["flag"]})<br>'
                                f'<b>Normal range:</b> {f.get("normal_range","")} '
                                f'<i>(Source: {source_html})</i><br>'
                                f'<b>📍 Found at:</b> {f.get("found_at","")}<br>'
                                f'<b>📄 Original text:</b> "{f.get("exact_text","")}"<br>'
                                f'<b>🎯 Extraction confidence:</b> {confidence}%'
                                f'</span></div>',
                                unsafe_allow_html=True
                            )

                    # AI explanation
                    st.markdown("### 🤖 AI Explanation")
                    st.write(data["answer"])

                else:
                    st.error(data.get("error"))

            except Exception as e:
                st.error(f"Error: {e}")

# ════════════════════════════════════════════════════════════════
# TAB 4 — APPOINTMENT BOOKING
# ════════════════════════════════════════════════════════════════
elif tab == "📅 Appointment Booking":
    st.subheader("📅 Book a Doctor Appointment")

    specialties = [
        "Cardiology", "Neurology", "Diabetology",
        "Orthopedics", "Oncology", "General"
    ]

    col1, col2 = st.columns(2)
    with col1:
        specialty = st.selectbox("Select Specialty:", specialties)
    with col2:
        doctor_name = st.text_input(
            "Doctor name (optional):",
            placeholder="e.g. Dr. Sharma"
        )

    if st.button("🔍 Find Available Doctors", type="primary"):
        query = f"Find appointment with {specialty} doctor"
        if doctor_name:
            query += f" named {doctor_name}"

        with st.spinner("Searching for available doctors..."):
            try:
                response = requests.post(
                    f"{BASE_URL}/appointment",
                    json={"query": query},
                    timeout=30
                )
                data = response.json()

                if data.get("success"):
                    st.success("✅ Doctors found!")
                    st.write(data["answer"])

                    # Show appointment cards
                    appointments = data.get("appointments", [])
                    if appointments:
                        st.markdown("### 📋 Available Appointments")
                        for appt in appointments:
                            with st.expander(
                                f"👨‍⚕️ {appt['doctor']} — "
                                f"⭐ {appt['rating']}/5.0"
                            ):
                                st.write(f"🏥 **Hospital:** {appt['hospital']}")
                                st.write(f"🩺 **Specialty:** {appt['specialty']}")
                                st.write("**Available Slots:**")
                                for slot in appt.get("available_slots", []):
                                    st.write(
                                        f"  📅 {slot['date']} "
                                        f"at 🕐 {slot['time']}"
                                    )
                                st.info(appt.get("booking_note", ""))

            except Exception as e:
                st.error(f"Error: {e}")

# ════════════════════════════════════════════════════════════════
# TAB 5 — MEDICAL RESEARCH
# ════════════════════════════════════════════════════════════════
elif tab == "📚 Medical Research":
    st.subheader("📚 Medical Research Search")
    st.caption("Powered by PubMed / NCBI API")

    research_topic = st.text_input(
        "Enter research topic:",
        placeholder="e.g. Type 2 Diabetes treatment 2024"
    )

    col1, col2 = st.columns(2)
    with col1:
        max_papers = st.slider("Number of papers:", 1, 10, 5)
    with col2:
        st.write("")
        search_btn = st.button("🔍 Search Research", type="primary")

    if search_btn and research_topic:
        with st.spinner("Searching PubMed database..."):
            try:
                response = requests.post(
                    f"{BASE_URL}/research",
                    json={"query": research_topic},
                    timeout=30
                )
                data = response.json()

                if data.get("success"):
                    st.success(
                        f"✅ Found {data.get('paper_count', 0)} papers"
                    )
                    st.write(data["answer"])

                    # Show papers
                    papers = data.get("papers", [])
                    if papers:
                        st.markdown("### 📄 Research Papers")
                        for i, paper in enumerate(papers, 1):
                            with st.expander(
                                f"Paper {i}: {paper['title'][:70]}..."
                            ):
                                st.write(f"**Title:** {paper['title']}")
                                st.write(
                                    f"**Authors:** "
                                    f"{', '.join(paper['authors'])}"
                                )
                                st.write(f"**Journal:** {paper['journal']}")
                                st.write(f"**Date:** {paper['date']}")
                                st.markdown(
                                    f"**Link:** [Read on PubMed]"
                                    f"({paper['link']})"
                                )

            except Exception as e:
                st.error(f"Error: {e}")

# ════════════════════════════════════════════════════════════════
# TAB 6 — MULTI-AGENT MODE
# ════════════════════════════════════════════════════════════════
elif tab == "🤖 Multi-Agent Mode":
    st.subheader("🤖 Multi-Agent Analysis")
    st.caption(
        "Runs multiple AI agents simultaneously "
        "for comprehensive answers"
    )

    multi_query = st.text_area(
        "Enter your question:",
        placeholder="e.g. Tell me about diabetes and recent research",
        height=100
    )

    if st.button("🚀 Run Multi-Agent Analysis", type="primary"):
        if multi_query:
            with st.spinner(
                "Running multiple agents simultaneously..."
            ):
                try:
                    response = requests.post(
                        f"{BASE_URL}/query/multi",
                        json={"query": multi_query},
                        timeout=60
                    )
                    data = response.json()

                    if data.get("success"):
                        # Show agents used
                        st.markdown("### 🤖 Agents Used")
                        cols = st.columns(
                            len(data.get("agents_used", []))
                        )
                        for i, agent in enumerate(
                            data.get("agents_used", [])
                        ):
                            with cols[i]:
                                st.success(f"✅ {agent.title()} Agent")

                        st.divider()
                        st.markdown("### 📋 Combined Analysis")
                        st.write(data["answer"])

                    else:
                        st.error(data.get("error"))

                except Exception as e:
                    st.error(f"Error: {e}")
        else:
            st.warning("Please enter a question")