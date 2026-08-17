import os
import textwrap
import tempfile
import streamlit as st
from data_ingestion.pdf_parser import PdfParser
from agents.resume_parser_agent import ResumeParserAgent
from agents.ats_analysis_agent import ATSAnalyserAgent
from agents.resume_optimser_agent import ResumeOptimizerAgent
from services.pdf_generation import ResumePDFRenderer
from dotenv import load_dotenv
load_dotenv()

def html(text: str) -> str:
    lines = [line.strip() for line in textwrap.dedent(text).split("\n")]
    return "\n".join(lines)


def render(text: str):
    st.markdown(html(text), unsafe_allow_html=True)


def reset_everything():
    """Clear all Streamlit session state and restart the app."""
    st.session_state.clear()
    st.rerun()

# ============================================================
# OPTIMIZATION SUMMARY HELPERS
# ============================================================

def _to_dict(obj):
    """Normalize a Pydantic model / dict / anything into a plain dict."""
    if obj is None:
        return {}
    if hasattr(obj, "model_dump"):
        return obj.model_dump()
    if isinstance(obj, dict):
        return obj
    return {}


def _flatten(d, prefix=""):
    """Flatten nested dicts into dotted-path keys, leaving lists as-is."""
    items = {}
    if isinstance(d, dict):
        for k, v in d.items():
            items.update(_flatten(v, f"{prefix}{k}."))
    else:
        items[prefix.rstrip(".")] = d
    return items


def get_optimization_summary(original, optimized):
    """
    Returns a list of human-readable strings describing what changed
    between the parsed (original) resume and the optimized one.

    If your ResumeOptimizerAgent already returns an explicit summary
    field (e.g. "optimization_summary", "changes", "improvements"),
    that is used directly. Otherwise this falls back to a field-by-field
    diff between the two resume objects.
    """

    opt_dict = _to_dict(optimized)

    # 1) Prefer an explicit summary field from the agent, if present.
    for key in ("optimization_summary", "changes", "improvements", "changes_made", "summary"):
        value = opt_dict.get(key)
        if value:
            if isinstance(value, list):
                return [str(v) for v in value]
            return [str(value)]

    # 2) Fallback: diff original vs optimized field by field.
    orig_flat = _flatten(_to_dict(original))
    opt_flat = _flatten(opt_dict)

    changes = []

    for key, opt_val in opt_flat.items():
        orig_val = orig_flat.get(key)

        if orig_val == opt_val:
            continue
        if opt_val in (None, "", []):
            continue

        label = key.replace("_", " ").replace(".", " → ").title()

        if isinstance(opt_val, str) and len(opt_val) > 80:
            changes.append(f"**{label}** was rewritten for stronger, ATS-friendly phrasing.")
        elif isinstance(opt_val, list):
            changes.append(f"**{label}** was updated ({len(opt_val)} item(s) after optimization).")
        elif isinstance(opt_val, (str, int, float, bool)):
            if orig_val in (None, ""):
                changes.append(f"**{label}** was added: `{opt_val}`")
            else:
                changes.append(f"**{label}**: `{orig_val}` → `{opt_val}`")
        else:
            changes.append(f"**{label}** was updated.")

    return changes


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="AI Resume Builder",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ============================================================
# CUSTOM CSS
# ============================================================

render(
    """
    <style>

    /* ---------- GLOBAL ---------- */

    .stApp {
        background: linear-gradient(
            135deg,
            #f8fafc 0%,
            #eef2ff 50%,
            #f0f9ff 100%
        );
    }

    .block-container {
        max-width: 1200px;
        padding-top: 2rem;
        padding-bottom: 4rem;
    }


    /* ---------- HERO ---------- */

    .hero {
        text-align: center;
        padding: 3rem 1rem 2rem 1rem;
    }

    .hero-title {
        font-size: 3.2rem;
        font-weight: 800;
        color: #111827;
        margin-bottom: 0.5rem;
        letter-spacing: -1px;
    }

    .hero-title span {
        color: #4f46e5;
    }

    .hero-subtitle {
        font-size: 1.15rem;
        color: #64748b;
        max-width: 750px;
        margin: auto;
        line-height: 1.7;
    }


    /* ---------- PROCESS STEPS ---------- */

    .steps-container {
        display: flex;
        justify-content: center;
        align-items: center;
        margin: 2rem auto 3rem auto;
        max-width: 950px;
    }

    .step {
        display: flex;
        flex-direction: column;
        align-items: center;
        min-width: 120px;
    }

    .step-number {
        width: 45px;
        height: 45px;
        border-radius: 50%;
        background: #4f46e5;
        color: white;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 700;
        font-size: 1rem;
        box-shadow: 0 5px 15px rgba(79, 70, 229, 0.25);
    }

    .step-text {
        margin-top: 0.6rem;
        font-weight: 600;
        color: #334155;
    }

    .step-line {
        width: 90px;
        height: 2px;
        background: #cbd5e1;
        margin: 0 10px;
        margin-bottom: 30px;
    }


    /* ---------- CARDS ---------- */

    .custom-card {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 18px;
        padding: 1.8rem;
        box-shadow: 0 10px 30px rgba(15, 23, 42, 0.06);
        height: 100%;
    }

    .card-title {
        font-size: 1.25rem;
        font-weight: 700;
        color: #1e293b;
        margin-bottom: 0.5rem;
    }

    .card-description {
        color: #64748b;
        font-size: 0.95rem;
        line-height: 1.6;
        margin-bottom: 1.2rem;
    }


    /* ---------- SECTION TITLE ---------- */

    .section-title {
        font-size: 1.7rem;
        font-weight: 750;
        color: #0f172a;
        margin-top: 2rem;
        margin-bottom: 1rem;
    }


    /* ---------- BUTTON ---------- */

    .stButton > button {
        width: 100%;
        border-radius: 10px;
        border: none;
        padding: 0.7rem 1rem;
        font-weight: 600;
        background: #4f46e5;
        color: white;
    }

    .stButton > button:hover {
        background: #4338ca;
        color: white;
    }


    /* ---------- DOWNLOAD BUTTON ---------- */

    .stDownloadButton > button {
        width: 100%;
        border-radius: 10px;
        padding: 0.75rem 1rem;
        font-weight: 700;
    }


    /* ---------- SUCCESS BOX ---------- */

    .success-box {
        background: #ecfdf5;
        border: 1px solid #a7f3d0;
        border-radius: 14px;
        padding: 1.2rem;
        color: #065f46;
        margin-top: 1rem;
    }


    /* ---------- FOOTER ---------- */

    .footer {
        text-align: center;
        color: #94a3b8;
        margin-top: 4rem;
        padding-top: 2rem;
        border-top: 1px solid #e2e8f0;
    }

    </style>
    """
)


# ============================================================
# HERO
# ============================================================

render(
    """
    <div class="hero">
        <div class="hero-title">
            AI <span>Resume Builder</span>
        </div>
        <div class="hero-subtitle">
            Transform your existing resume into a professional,
            ATS-friendly resume using AI-powered analysis and optimization.
        </div>
    </div>
    """
)


# ============================================================
# PROCESS STEPS
# ============================================================

render(
    """
    <div class="steps-container">
        <div class="step">
            <div class="step-number">1</div>
            <div class="step-text">Upload</div>
        </div>
        <div class="step-line"></div>
        <div class="step">
            <div class="step-number">2</div>
            <div class="step-text">Analyze</div>
        </div>
        <div class="step-line"></div>
        <div class="step">
            <div class="step-number">3</div>
            <div class="step-text">ATS Score</div>
        </div>
        <div class="step-line"></div>
        <div class="step">
            <div class="step-number">4</div>
            <div class="step-text">Optimize</div>
        </div>
        <div class="step-line"></div>
        <div class="step">
            <div class="step-number">5</div>
            <div class="step-text">Download</div>
        </div>
    </div>
    """
)


# ============================================================
# INPUT SECTION
# ============================================================

render('<div class="section-title">Build Your Optimized Resume</div>')

col1, col2 = st.columns(2, gap="large")


# ============================================================
# RESUME UPLOAD
# ============================================================

with col1:
    render(
        """
        <div class="custom-card">
            <div class="card-title">📄 Upload Your Resume</div>
            <div class="card-description">
                Upload your existing resume in PDF format.
                We'll extract and analyze its content.
            </div>
        </div>
        """
    )

    uploaded_file = st.file_uploader(
        "Choose your resume",
        type=["pdf"],
        label_visibility="collapsed",
         key="resume_uploader"
    )


# ============================================================
# JOB DESCRIPTION
# ============================================================

with col2:
    render(
        """
        <div class="custom-card">
            <div class="card-title">🎯 Target Job Description</div>
            <div class="card-description">
                Paste the job description you're applying for.
                The AI will optimize your resume against it.
            </div>
        </div>
        """
    )

    job_description = st.text_area(
        "Job Description",
        placeholder=(
            "Paste the target job description here...\n\n"
            "Example:\n"
            "We are looking for a Python Developer with experience "
            "in FastAPI, Django, SQL, AWS and REST APIs..."
        ),
        height=220,
        label_visibility="collapsed",
        key="job_description"
    )


# ============================================================
# VALIDATION
# ============================================================

st.markdown("")

if uploaded_file is None:
    st.info("📄 Upload your resume PDF to get started.")
elif not job_description.strip():
    st.info("🎯 Add the target job description to optimize your resume.")


# ============================================================
# GENERATE BUTTON
# ============================================================

if uploaded_file is not None and job_description.strip():

    st.markdown("")

    generate_resume = st.button(
        "🚀 Analyze & Optimize My Resume",
        type="primary",
        use_container_width=True,
    )

    if generate_resume:

        try:

            # ------------------------------------------------
            # SAVE UPLOADED PDF TEMPORARILY
            # ------------------------------------------------

            UPLOAD_DIR = os.path.join(os.getcwd(), "uploads")
            os.makedirs(UPLOAD_DIR, exist_ok=True)

            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=".pdf",
                dir=UPLOAD_DIR,
            ) as temp_file:
                temp_file.write(uploaded_file.getbuffer())
                temp_pdf_path = temp_file.name

            print("Uploaded PDF saved at:", temp_pdf_path)

            # ------------------------------------------------
            # STEP 1 - PDF EXTRACTION
            # ------------------------------------------------

            progress = st.progress(0)
            status = st.empty()
            status.info("📄 Extracting resume content...")

            pdf_parser = PdfParser(temp_pdf_path)
            resume_text = pdf_parser.load_pdf_file()
            progress.progress(20)

            # ------------------------------------------------
            # STEP 2 - RESUME PARSER AGENT
            # ------------------------------------------------

            status.info("🤖 Parsing your resume...")

            resume_parser_agent = ResumeParserAgent()
            resume_schema = resume_parser_agent.parse_resume(resume_text)
            progress.progress(40)

            # ------------------------------------------------
            # STEP 3 - ATS ANALYSIS
            # ------------------------------------------------

            status.info("📊 Performing ATS analysis...")

            ats_analysis_agent = ATSAnalyserAgent()
            ats_analysis = ats_analysis_agent.get_ats_analysis_report(resume_schema, job_description)
            progress.progress(60)

            # ------------------------------------------------
            # STEP 4 - RESUME OPTIMIZATION
            # ------------------------------------------------

            status.info("✨ Optimizing your resume for the job...")

            optimizer_agent = ResumeOptimizerAgent()
            optimized_resume = optimizer_agent.optimize_resume(
                resume_schema,
                ats_analysis,
                job_description,
            )
            progress.progress(80)

            # ------------------------------------------------
            # STEP 5 - PDF GENERATION
            # ------------------------------------------------

            status.info("📝 Creating your professional resume PDF...")

            output_dir = os.path.join(os.getcwd(), "outputs")
            os.makedirs(output_dir, exist_ok=True)

            pdf_renderer = ResumePDFRenderer(output_dir=output_dir)
            pdf_path = pdf_renderer.generate_pdf(
                optimized_resume,
                filename="optimized_resume.pdf",
            )
            progress.progress(100)

            status.success("🎉 Your optimized resume is ready!")

            # ------------------------------------------------
            # SAVE RESULTS IN SESSION
            # ------------------------------------------------

            st.session_state["resume_schema"] = resume_schema
            st.session_state["ats_analysis"] = ats_analysis
            st.session_state["optimized_resume"] = optimized_resume
            st.session_state["pdf_path"] = pdf_path

            # ------------------------------------------------
            # CLEAN TEMP FILE
            # ------------------------------------------------

            try:
                os.remove(temp_pdf_path)
            except Exception:
                pass

        except Exception as e:
            st.error(f"❌ Something went wrong:\n\n{str(e)}")

# ============================================================
# RESET BUTTON
# ============================================================

st.markdown("")

reset_col1, reset_col2, reset_col3 = st.columns([1, 2, 1])

with reset_col2:
    if st.button(
        "🔄 Reset Everything",
        use_container_width=True,
        key="reset_everything",
    ):
        reset_everything()
# ============================================================
# RESULTS
# ============================================================

if "pdf_path" in st.session_state:

    st.markdown("---")
    render('<div class="section-title">🎉 Your Resume Is Ready</div>')

    # ========================================================
    # ATS RESULT
    # ========================================================

    if "ats_analysis" in st.session_state:
        ats_analysis = st.session_state["ats_analysis"]

        with st.expander("📊 View ATS Analysis", expanded=False):
            if hasattr(ats_analysis, "model_dump"):
                st.json(ats_analysis.model_dump())
            elif isinstance(ats_analysis, dict):
                st.json(ats_analysis)
            else:
                st.write(ats_analysis)

    # ========================================================
    # OPTIMIZED RESUME DATA
    # ========================================================

    if "optimized_resume" in st.session_state:
        optimized_resume = st.session_state["optimized_resume"]

        with st.expander("✨ View Optimized Resume Data", expanded=False):
            if hasattr(optimized_resume, "model_dump"):
                st.json(optimized_resume.model_dump())
            elif isinstance(optimized_resume, dict):
                st.json(optimized_resume)
            else:
                st.write(optimized_resume)

    # ========================================================
    # OPTIMIZATION SUMMARY (CHECKBOX)
    # ========================================================

    show_optimization = st.checkbox("🔍 What did we optimize?")

    if show_optimization:

        optimized_result = st.session_state.get("optimized_resume")
        opt_dict = _to_dict(optimized_result)

        render('<div class="section-title" style="font-size:1.3rem; margin-top:1rem;">✨ What We Optimized</div>')

        # Preferred path: agent returned structured `changes` (see
        # resume_optimizer_schema.py -> OptimizedResumeResult.changes)
        structured_changes = opt_dict.get("changes")

        if structured_changes:
            for change in structured_changes:
                section = change.get("section", "").title()
                field = change.get("field_or_item", "")
                reason = change.get("reason", "")
                before = change.get("before")
                after = change.get("after")

                with st.container():
                    st.markdown(f"**[{section}] {field}**")
                    st.caption(reason)
                    if before or after:
                        col_a, col_b = st.columns(2)
                        with col_a:
                            st.markdown(f"*Before:* {before or '_(none)_'}")
                        with col_b:
                            st.markdown(f"*After:* {after or '_(none)_'}")
                    st.markdown("---")

            stats = opt_dict.get("optimization_stats")
            if stats:
                added = stats.get("keywords_added") or []
                missing = stats.get("keywords_still_missing") or []
                if added:
                    st.success(f"✅ Keywords added: {', '.join(added)}")
                if missing:
                    st.warning(f"⚠️ Still missing: {', '.join(missing)}")

        else:
            # Fallback: agent doesn't return structured changes yet,
            # so fall back to a generic before/after diff.
            summary = get_optimization_summary(
                st.session_state.get("resume_schema"),
                optimized_result,
            )
            if summary:
                for item in summary:
                    st.markdown(f"- {item}")
            else:
                st.info("No specific changes were detected between the original and optimized resume.")

    # ========================================================
    # DOWNLOAD PDF
    # ========================================================

    pdf_path = st.session_state["pdf_path"]

    if os.path.exists(pdf_path):
        with open(pdf_path, "rb") as pdf_file:
            pdf_bytes = pdf_file.read()

        render(
            """
            <div class="success-box">
                <strong>✅ Professional resume generated successfully!</strong>
                <br>
                Your resume has been optimized for the target job description.
            </div>
            """
        )

        st.markdown("")

        st.download_button(
            label="📥 Download Optimized Resume",
            data=pdf_bytes,
            file_name="optimized_resume.pdf",
            mime="application/pdf",
            type="primary",
            use_container_width=True,
        )


# ============================================================
# FOOTER
# ============================================================

render(
    """
    <div class="footer">
        AI Resume Builder · Analyze · Optimize · Get Hired 🚀
    </div>
    """
)