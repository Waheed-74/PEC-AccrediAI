"""
PEC-AccrediAI
AI-Powered Accreditation Gap Analysis
Version 1.0

PakAngel's Generative & Agentic AI Training
Cohort 12 | Midterm Hackathon 1
"""

import os

import pandas as pd
import streamlit as st

from document_processor import process_documents

from analysis_engine import (
    PEC_CRITERIA,
    DEFAULT_MODEL,
    run_gap_analysis,
    calculate_statistics
)


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="PEC-AccrediAI",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# CUSTOM STYLING
# ==========================================

st.markdown(
    """
    <style>

    .main-header {
        background: linear-gradient(
            120deg, #123B5D, #176B68
        );
        padding: 28px;
        border-radius: 12px;
        color: white;
        margin-bottom: 20px;
    }

    .main-header h1 {
        color: white;
        margin: 0;
        font-size: 38px;
    }

    .main-header p {
        color: #E3F2F5;
        margin-top: 8px;
    }

    .section-heading {
        color: #176B68;
        font-weight: bold;
        font-size: 22px;
        margin-top: 20px;
    }

    .stButton > button {
        border-radius: 8px;
        font-weight: bold;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ==========================================
# SESSION STATE
# ==========================================

defaults = {
    "findings": [],
    "summaries": [],
    "errors": [],
    "document_summaries": [],
    "document_warnings": [],
    "analysis_complete": False,
    "analysis_number": 0
}

for key, value in defaults.items():

    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================
# API KEY MANAGEMENT
# ==========================================

def get_api_key():

    try:

        key = st.secrets.get(
            "GEMINI_API_KEY", ""
        )

        if key:
            return key

    except Exception:
        pass

    return os.getenv(
        "GEMINI_API_KEY", ""
    )


api_key = get_api_key()
# ==========================================
# GEMINI MODEL DISCOVERY
# ==========================================

def discover_gemini_models(api_key):

    from google import genai

    client = genai.Client(api_key=api_key)

    available_models = []

    for item in client.models.list():

        actions = item.supported_actions or []

        if "generateContent" in actions:

            available_models.append(
                item.name.replace("models/", "")
            )

    return sorted(available_models)


# ==========================================
# APPLICATION HEADER
# ==========================================

st.markdown(
    """
    <div class="main-header">

    <h1>🎓 PEC-AccrediAI</h1>

    <p>
    AI-Powered Gap Analysis and Compliance
    Assessment of Self-Assessment Reports
    </p>

    <p>
    <b>Smarter Accreditation.
    Stronger Compliance.</b>
    </p>

    </div>
    """,
    unsafe_allow_html=True
)

st.caption(
    "PEC Level-II Accreditation | "
    "Version 1.0 | Hackathon Prototype"
)


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.title("⚙️ Configuration")

    st.markdown("### Accreditation Framework")

    st.info("PEC Level-II Accreditation")

    st.markdown("### AI Model")
    if st.button("Check Available Gemini Models"):

        if api_key:

            try:

                available_models = (
                    discover_gemini_models(api_key)
                )

                if available_models:

                    st.success(
                        f"{len(available_models)} models found"
                    )

                    for available_model in available_models:

                        st.code(available_model)

                else:

                    st.warning(
                        "No supported generation models found."
                    )

            except Exception as error:

                safe_error = str(error).replace(
                    api_key, "[REDACTED]"
                )

                st.error(safe_error)

        else:

            st.error("Gemini API key is missing.")

        model = st.text_input(
        "Gemini model",
        value=DEFAULT_MODEL,
        key="gemini_model_v2",
        help=(
            "Change this if the default model "
            "is unavailable under your API project."
        )
    ).strip()


    if api_key:

        st.success("Gemini API key configured")

    else:

        st.error(
            "Gemini API key not configured. "
            "Add it through Streamlit Secrets."
        )

    st.divider()

    st.markdown("### Document Processing")

    enable_ocr = st.checkbox(
        "Enable OCR for scanned PDFs",
        value=True,
        help=(
            "OCR is best-effort and may "
            "increase processing time."
        )
    )

    st.caption(
        "Supported formats: PDF and DOCX"
    )

    st.caption(
        "Maximum individual file size: 25 MB"
    )

    st.divider()

    st.markdown("### About the Project")

    st.markdown(
        """
        **PEC-AccrediAI**

        Developed for:

        PakAngel's Generative & Agentic
        AI Training

        **Cohort 12**

        **Midterm — Hackathon 1**

        **Team Lead:**

        Brig (R) Dr. Syed Waheed Ul Haq Aljilani
        """
    )

    st.markdown(
        "[GitHub Repository]"
        "(https://github.com/Waheed-74/PEC-AccrediAI)"
    )

    st.divider()

    st.caption(
        "Independent educational prototype. "
        "Not an official PEC application."
    )

    if st.button(
        "Clear Previous Analysis",
        use_container_width=True
    ):

        for key, value in defaults.items():

            if key != "analysis_number":
                st.session_state[key] = value

        st.session_state.analysis_number += 1

        st.rerun()


# ==========================================
# APPLICATION TABS
# ==========================================

tab_upload, tab_dashboard, tab_report, tab_help = st.tabs(
    [
        "📂 Upload & Analyze",
        "📊 Dashboard",
        "📋 Gap Analysis Report",
        "ℹ️ User Guide"
    ]
)


# ==========================================
# TAB 1: DOCUMENT UPLOAD
# ==========================================

with tab_upload:

    st.subheader(
        "Step 1 — Upload Accreditation Documents"
    )

    st.write(
        "Upload the applicable PEC reference "
        "documents and the university SAR."
    )

    col1, col2 = st.columns(2)

    with col1:

        st.markdown(
            "#### 📚 PEC Reference Documents"
        )

        pec_files = st.file_uploader(
            "Upload PEC manuals, checklists and rubrics",
            type=["pdf", "docx"],
            accept_multiple_files=True,
            key="pec_files"
        )

        st.caption(
            "Examples: Accreditation Manual, "
            "SAR Checklist and PEV Evaluation Rubrics."
        )

        if pec_files:

            st.success(
                f"{len(pec_files)} PEC document(s) selected"
            )

    with col2:

        st.markdown(
            "#### 📄 University SAR"
        )

        sar_files = st.file_uploader(
            "Upload SAR and supporting documents",
            type=["pdf", "docx"],
            accept_multiple_files=True,
            key="sar_files"
        )

        st.caption(
            "Upload the prepared Self-Assessment "
            "Report and relevant supporting evidence."
        )

        if sar_files:

            st.success(
                f"{len(sar_files)} SAR document(s) selected"
            )

    st.divider()

    # ======================================
    # CRITERION SELECTION
    # ======================================

    st.subheader(
        "Step 2 — Select Assessment Areas"
    )

    analysis_mode = st.radio(
        "Analysis mode",
        [
            "Selected Criteria",
            "Complete Accreditation Analysis"
        ],
        horizontal=True
    )

    if analysis_mode == "Selected Criteria":

        selected_criteria = st.multiselect(
            "Select one or more assessment areas",
            options=list(PEC_CRITERIA.keys()),
            default=["Criterion 8"],
            format_func=lambda item: (
                f"{item} — "
                f"{PEC_CRITERIA[item]['name']}"
            )
        )

    else:

        selected_criteria = list(
            PEC_CRITERIA.keys()
        )

        st.info(
            "All nine assessment criteria and "
            "the SAR documentation checklist "
            "will be analyzed."
        )

    st.caption(
        "For initial testing, select one criterion "
        "to conserve free-tier API usage."
    )

    st.divider()

    # ======================================
    # PRIVACY AND CONSENT
    # ======================================

    st.subheader(
        "Step 3 — Confirm Data Authorization"
    )

    st.warning(
        "Relevant excerpts from uploaded documents "
        "will be transmitted to the Google Gemini API. "
        "Use only documents authorized for external "
        "AI processing. Remove confidential, personal "
        "or restricted information before uploading."
    )

    consent = st.checkbox(
        "I confirm that I am authorized to process "
        "these documents using an external AI service."
    )

    st.caption(
        "The application does not intentionally "
        "store uploaded documents in a database. "
        "External service data-handling terms still apply."
    )

    st.divider()

    # ======================================
    # RUN ANALYSIS
    # ======================================

    st.subheader(
        "Step 4 — Run AI Gap Analysis"
    )

    run_button = st.button(
        "🚀 Run AI Gap Analysis",
        type="primary",
        use_container_width=True,
        disabled=not consent
    )

    if run_button:

        if not pec_files:

            st.error(
                "Please upload PEC reference documents."
            )

        elif not sar_files:

            st.error(
                "Please upload the university SAR."
            )

        elif not selected_criteria:

            st.error(
                "Please select an assessment area."
            )

        elif not api_key:

            st.error(
                "Gemini API key is missing. "
                "Configure Streamlit Secrets."
            )

        elif not model:

            st.error(
                "Please enter a valid Gemini model name."
            )

        else:

            st.session_state.findings = []
            st.session_state.summaries = []
            st.session_state.errors = []
            st.session_state.document_summaries = []
            st.session_state.document_warnings = []
            st.session_state.analysis_complete = False

            st.session_state.analysis_number += 1

            try:

                with st.spinner(
                    "Processing PEC reference documents..."
                ):

                    pec_chunks, pec_summary, pec_warnings = (
                        process_documents(
                            pec_files,
                            document_type="PEC",
                            enable_ocr=enable_ocr
                        )
                    )

                with st.spinner(
                    "Processing SAR documents..."
                ):

                    sar_chunks, sar_summary, sar_warnings = (
                        process_documents(
                            sar_files,
                            document_type="SAR",
                            enable_ocr=enable_ocr
                        )
                    )

                st.session_state.document_summaries = (
                    pec_summary + sar_summary
                )

                st.session_state.document_warnings = (
                    pec_warnings + sar_warnings
                )

                if not pec_chunks or not sar_chunks:

                    st.error(
                        "Insufficient readable document text. "
                        "Review document processing warnings."
                    )

                else:

                    st.success(
                        f"Documents processed successfully: "
                        f"{len(pec_chunks)} PEC chunks and "
                        f"{len(sar_chunks)} SAR chunks."
                    )

                    progress_bar = st.progress(0)

                    progress_message = st.empty()

                    def update_progress(value, message):

                        progress_bar.progress(
                            float(value)
                        )

                        progress_message.info(message)

                    findings, summaries, errors = (
                        run_gap_analysis(
                            pec_chunks=pec_chunks,
                            sar_chunks=sar_chunks,
                            api_key=api_key,
                            selected_criteria=selected_criteria,
                            model=model,
                            progress_callback=update_progress
                        )
                    )

                    st.session_state.findings = findings

                    st.session_state.summaries = summaries

                    st.session_state.errors = errors

                    st.session_state.analysis_complete = True

                    if findings:

                        st.success(
                            f"Analysis finished with "
                            f"{len(findings)} findings. "
                            "Open the Dashboard and "
                            "Gap Analysis Report tabs."
                        )

                    else:

                        st.warning(
                            "No findings were generated. "
                            "Review the analysis errors "
                            "and document processing warnings."
                        )

                    if errors:

                        st.warning(
                            "Some assessment areas could "
                            "not be completed."
                        )

            except Exception as error:

                st.session_state.errors.append(
                    type(error).__name__
                )

                st.error(
                    "Analysis could not be completed. "
                    "Check the uploaded documents, "
                    "API configuration and model availability."
                )

    # ======================================
    # DOCUMENT PROCESSING SUMMARY
    # ======================================

    if st.session_state.document_summaries:

        st.divider()

        st.subheader(
            "Document Processing Summary"
        )

        st.dataframe(
            pd.DataFrame(
                st.session_state.document_summaries
            ),
            use_container_width=True,
            hide_index=True
        )

    if st.session_state.document_warnings:

        with st.expander(
            "Document Processing Warnings"
        ):

            for warning in (
                st.session_state.document_warnings
            ):

                st.write(warning)

    if st.session_state.errors:

        with st.expander(
            "Analysis Errors",
            expanded=True
        ):

            for error in st.session_state.errors:

                # Avoid displaying raw API error details
                # that might contain sensitive information.

                safe_error = str(error)

                if api_key:
                    safe_error = safe_error.replace(
                        api_key, "[REDACTED]"
                    )

                lower_error = safe_error.lower()

                if (
                    "429" in lower_error
                    or "resource_exhausted" in lower_error
                ):

                    st.warning(
                        "API quota or rate limit reached. "
                        "Wait and retry with fewer criteria."
                    )

                elif (
                    "404" in lower_error
                    or "not_found" in lower_error
                ):

                    st.warning(
                        "The selected Gemini model "
                        "may be unavailable."
                    )

                elif (
                    "403" in lower_error
                    or "401" in lower_error
                    or "api_key_invalid" in lower_error
                ):

                    st.warning(
                        "API authentication or "
                        "permission error."
                    )

                else:

                    st.warning(
                        "An assessment request failed. "
                        "Check model availability, "
                        "API quota and configuration."
                    )


# ==========================================
# TAB 2: DASHBOARD
# ==========================================

with tab_dashboard:

    st.subheader(
        "📊 Accreditation Readiness Dashboard"
    )

    if not st.session_state.analysis_complete:

        st.info(
            "Upload documents and run the gap "
            "analysis to generate the dashboard."
        )

    else:

        findings = st.session_state.findings

        statistics = calculate_statistics(findings)

        st.caption(
            "Preliminary AI-generated documentary "
            "assessment. Not an official PEC evaluation."
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Findings",
            statistics["Total Findings"]
        )

        col2.metric(
            "Compliant",
            statistics["Compliant"]
        )

        col3.metric(
            "Partially Compliant",
            statistics["Partially Compliant"]
        )

        col4, col5, col6 = st.columns(3)

        col4.metric(
            "Evidence Not Found",
            statistics["Evidence Not Found"]
        )

        col5.metric(
            "Unable to Assess",
            statistics["Unable to Assess"]
        )

        col6.metric(
            "High Priority",
            statistics["High Priority"]
        )

        st.divider()

                # ==========================================
        # DOCUMENTARY READINESS AND COVERAGE
        # ==========================================

        score = statistics[
            "Documentary Readiness Score"
        ]

        total_findings = statistics["Total Findings"]
        unable_to_assess = statistics["Unable to Assess"]

        assessable_findings = (
            total_findings - unable_to_assess
        )

        assessment_coverage = (
            assessable_findings / total_findings * 100
            if total_findings > 0 else 0
        )

        unassessed_percentage = (
            unable_to_assess / total_findings * 100
            if total_findings > 0 else 0
        )

        st.subheader(
            "Documentary Readiness and Assessment Coverage"
        )

        readiness_col, coverage_col = st.columns(2)

        with readiness_col:

            if score is not None:

                st.metric(
                    "Readiness of Assessable Findings",
                    f"{score:.1f}%"
                )

                st.progress(
                    min(max(float(score) / 100, 0.0), 1.0)
                )

            else:

                st.metric(
                    "Readiness of Assessable Findings",
                    "N/A"
                )

            st.caption(
                "Weighted readiness score based only "
                "on assessable findings."
            )

        with coverage_col:

            st.metric(
                "Assessment Coverage",
                f"{assessment_coverage:.1f}%"
            )

            st.progress(
                assessment_coverage / 100
            )

            st.caption(
                f"{assessable_findings} out of "
                f"{total_findings} generated findings assessed."
            )

        if unable_to_assess > 0:

            st.warning(
                f"{unable_to_assess} finding(s), representing "
                f"{unassessed_percentage:.1f}% of generated "
                "findings, could not be assessed and require "
                "further investigation or human verification."
            )

        st.caption(
            "Readiness calculation: Compliant = 1; "
            "Partially Compliant = 0.5; "
            "Evidence Not Found = 0. "
            "Unable to Assess is excluded from readiness "
            "but included in the coverage calculation."
        )

        st.info(
            "These indicators are preliminary AI-generated "
            "documentary assessment metrics. They do not "
            "represent official PEC accreditation scores, "
            "complete SAR compliance or coverage of all "
            "PEC accreditation requirements."
        )

        st.divider()


        if findings:

            st.subheader(
                "Distribution of Documentary Findings"
            )

            chart_data = pd.DataFrame({

                "Status": [
                    "Compliant",
                    "Partially Compliant",
                    "Evidence Not Found",
                    "Unable to Assess"
                ],

                "Findings": [
                    statistics["Compliant"],
                    statistics["Partially Compliant"],
                    statistics["Evidence Not Found"],
                    statistics["Unable to Assess"]
                ]

            })

            st.bar_chart(
                chart_data.set_index("Status")
            )

        st.divider()

        st.subheader(
            "Criterion-wise Analysis Summary"
        )

        if st.session_state.summaries:

            summary_df = pd.DataFrame(
                st.session_state.summaries
            )

            st.dataframe(
                summary_df,
                use_container_width=True,
                hide_index=True
            )

            completed = sum(
                item["Analysis Status"] == "Completed"
                for item in st.session_state.summaries
            )

            st.caption(
                f"Assessment areas with findings: "
                f"{completed} of "
                f"{len(st.session_state.summaries)} "
                "selected areas."
            )

            if completed < len(
                st.session_state.summaries
            ):

                st.warning(
                    "Analysis coverage is incomplete. "
                    "Do not interpret the dashboard "
                    "as a complete accreditation assessment."
                )


# ==========================================
# TAB 3: GAP ANALYSIS REPORT
# ==========================================

with tab_report:

    st.subheader(
        "📋 Detailed Gap Analysis Report"
    )

    if not st.session_state.findings:

        st.info(
            "Run the AI gap analysis to "
            "generate the detailed report."
        )

    else:

        st.warning(
            "All findings require human verification "
            "against the original PEC documents and SAR."
        )

        df = pd.DataFrame(
            st.session_state.findings
        )

        st.markdown(
            "### Human Validation"
        )

        st.caption(
            "Review the findings and update the "
            "Human Validation column. Other columns "
            "contain the original AI-generated findings."
        )

        edited_df = st.data_editor(

            df,

            use_container_width=True,

            hide_index=True,

            num_rows="fixed",

            key=(
                "report_editor_"
                + str(
                    st.session_state.analysis_number
                )
            ),

            disabled=[
                column
                for column in df.columns
                if column != "Human Validation"
            ],

            column_config={

                "Human Validation":
                    st.column_config.SelectboxColumn(
                        "Human Validation",
                        options=[
                            "Pending",
                            "Verified",
                            "Requires Correction",
                            "Not Accepted"
                        ],
                        required=True
                    ),

                "PEC Requirement":
                    st.column_config.TextColumn(
                        width="large"
                    ),

                "SAR Evidence":
                    st.column_config.TextColumn(
                        width="large"
                    ),

                "Gap Identified":
                    st.column_config.TextColumn(
                        width="large"
                    ),

                "Recommended Action":
                    st.column_config.TextColumn(
                        width="large"
                    )

            }

        )

        st.divider()

        st.markdown(
            "### Filter Findings"
        )

        filter_col1, filter_col2 = st.columns(2)

        with filter_col1:

            status_filter = st.multiselect(
                "Filter by assessment status",
                options=list(
                    edited_df["Status"].unique()
                )
            )

        with filter_col2:

            priority_filter = st.multiselect(
                "Filter by priority",
                options=["High", "Medium", "Low"]
            )

        filtered_df = edited_df.copy()

        if status_filter:

            filtered_df = filtered_df[
                filtered_df["Status"].isin(
                    status_filter
                )
            ]

        if priority_filter:

            filtered_df = filtered_df[
                filtered_df["Priority"].isin(
                    priority_filter
                )
            ]

        st.dataframe(
            filtered_df,
            use_container_width=True,
            hide_index=True
        )

        st.markdown(
            "### Individual Findings"
        )

        for _, row in filtered_df.iterrows():

            title = (
                f"{row['Criterion']} | "
                f"{row['Status']} | "
                f"{row['Priority']} Priority"
            )

            with st.expander(title):

                st.write(
                    "**Assessment Area:**",
                    row["Assessment Area"]
                )

                st.write(
                    "**PEC Requirement:**",
                    row["PEC Requirement"]
                )

                st.write(
                    "**PEC Reference:**",
                    row["PEC Reference"]
                )

                st.write(
                    "**SAR Evidence:**",
                    row["SAR Evidence"]
                )

                st.write(
                    "**SAR Reference:**",
                    row["SAR Reference"]
                )

                st.write(
                    "**Gap Identified:**",
                    row["Gap Identified"]
                )

                st.write(
                    "**Recommended Action:**",
                    row["Recommended Action"]
                )

                st.write(
                    "**Human Validation:**",
                    row["Human Validation"]
                )

        # ==================================
        # CSV EXPORT
        # ==================================

        st.divider()

        st.subheader(
            "Download Analysis Reports"
        )

        def safe_csv(dataframe):

            safe_df = dataframe.copy()

            # Prevent spreadsheet formula injection.

            def sanitize(value):

                if isinstance(value, str):

                    if value.lstrip().startswith(
                        ("=", "+", "-", "@")
                    ):

                        return "'" + value

                return value

            for column in safe_df.columns:

                safe_df[column] = (
                    safe_df[column].map(sanitize)
                )

            return safe_df.to_csv(
                index=False
            ).encode("utf-8-sig")

        download_col1, download_col2 = st.columns(2)

        with download_col1:

            st.download_button(
                label="⬇️ Download Complete Gap Analysis",
                data=safe_csv(edited_df),
                file_name="PEC_AccrediAI_Gap_Analysis.csv",
                mime="text/csv",
                use_container_width=True
            )

        with download_col2:

            st.download_button(
                label="⬇️ Download Filtered Findings",
                data=safe_csv(filtered_df),
                file_name="PEC_AccrediAI_Filtered_Report.csv",
                mime="text/csv",
                use_container_width=True
            )

        if st.session_state.summaries:

            st.download_button(
                label="⬇️ Download Criterion Summary",
                data=safe_csv(
                    pd.DataFrame(
                        st.session_state.summaries
                    )
                ),
                file_name="PEC_AccrediAI_Summary.csv",
                mime="text/csv"
            )


# ==========================================
# TAB 4: USER GUIDE
# ==========================================

with tab_help:

    st.subheader(
        "How to Use PEC-AccrediAI"
    )

    st.markdown(
        """
        ### Purpose

        PEC-AccrediAI assists Higher Education
        Institutions in identifying documentary gaps
        in Self-Assessment Reports before submission
        for PEC Level-II accreditation.

        ### Instructions

        1. Upload applicable PEC reference documents.
        2. Upload the university SAR and evidence.
        3. Select the assessment criteria.
        4. Confirm authorization for AI processing.
        5. Run the AI gap analysis.
        6. Review the documentary readiness dashboard.
        7. Examine findings and source references.
        8. Verify findings against original documents.
        9. Update human validation status.
        10. Download the CSV gap analysis report.

        ### Assessment Status

        **Compliant:** Retrieved documentary evidence
        appears to satisfy the identified requirement.

        **Partially Compliant:** Some evidence exists,
        but further information may be required.

        **Evidence Not Found:** Relevant evidence was
        not found in the retrieved SAR excerpts.

        **Unable to Assess:** Insufficient information
        for a reliable documentary assessment.

        ### Technology Stack

        - Python
        - Streamlit
        - Google Gemini API
        - TF-IDF document retrieval
        - Retrieval-Augmented Generation (RAG)
        - PyMuPDF
        - python-docx
        - Tesseract OCR
        - Pandas

        ### Limitations

        - AI-generated findings may contain errors.
        - Retrieval may miss relevant evidence.
        - Scanned documents may not be fully readable.
        - Complex tables and embedded images may
          require manual examination.
        - Different editions of PEC documents may
          contain different requirements.
        - Older SARs should not be judged as
          retrospectively non-compliant.
        - Free-tier API quotas may restrict analysis.
        - Human validation is mandatory.

        ### Disclaimer

        PEC-AccrediAI is an independent educational
        hackathon prototype. It is not endorsed by PEC
        and does not issue accreditation decisions.

        Final accreditation assessment remains the
        responsibility of the relevant authorized
        accreditation body and its evaluators.
        """
    )


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "PEC-AccrediAI v1.0 | "
    "PakAngel's Cohort 12 — Midterm Hackathon 1 | "
    "Human-Centered AI for Engineering Education"
)
