# 🎓 PEC-AccrediAI

### AI-Powered Gap Analysis and Compliance Assessment of Self-Assessment Reports

**Smarter Accreditation. Stronger Compliance.**

![Version](https://img.shields.io/badge/Version-1.0-blue)
![Python](https://img.shields.io/badge/Python-3.11-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-App-red)
![AI](https://img.shields.io/badge/AI-Google%20Gemini-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

## Hackathon Information

**PakAngel's Generative & Agentic AI Training**

- Cohort: 12
- Event: Midterm — Hackathon 1
- Project: PEC-AccrediAI
- Team Lead: Brig (R) Dr. Syed Waheed Ul Haq Aljilani
- Date: 20 December 2026

## 1. Project Overview

PEC-AccrediAI is an AI-powered accreditation preparation assistant designed to help Higher Education Institutions (HEIs) identify documentary gaps in their Self-Assessment Reports (SARs) against Pakistan Engineering Council (PEC) Level-II accreditation requirements.

The application uses Retrieval-Augmented Generation (RAG) and Google Gemini to compare accreditation requirements with institutional documentary evidence and generate actionable recommendations.

## 2. Problem Statement

Preparation of Self-Assessment Reports for engineering accreditation is a demanding and time-consuming activity.

Institutions often face challenges in:

- Interpreting accreditation requirements.
- Identifying missing information.
- Providing adequate supporting evidence.
- Ensuring consistency across accreditation criteria.
- Demonstrating Continuous Quality Improvement (CQI).
- Identifying documentary gaps before formal submission.

PEC-AccrediAI aims to simplify this process through AI-assisted document analysis.

## 3. Proposed Solution

The application enables users to upload PEC accreditation documents and institutional SARs.

It retrieves relevant accreditation requirements and corresponding SAR evidence, performs criterion-wise analysis, and generates a structured gap analysis report with source references and recommended corrective actions.

## 4. Key Features

- Multiple PEC reference document uploads.
- Multiple SAR and supporting document uploads.
- PDF and DOCX document processing.
- Best-effort OCR for scanned PDFs.
- Lightweight TF-IDF-based document retrieval.
- Retrieval-Augmented Generation (RAG).
- Google Gemini-powered gap analysis.
- Criterion-wise documentary assessment.
- Evidence and source traceability.
- Identification of missing or inadequate information.
- Prioritized corrective actions.
- Documentary readiness dashboard.
- Human validation of AI-generated findings.
- Downloadable CSV reports.

## 5. Accreditation Framework

The prototype focuses on PEC Level-II accreditation.

The initial assessment areas include:

1. Program Educational Objectives (PEOs).
2. Program Learning Outcomes (PLOs).
3. Curriculum and Learning Process.
4. Students.
5. Faculty and Support Staff.
6. Facilities and Infrastructure.
7. Institutional Support and Financial Resources.
8. Continuous Quality Improvement (CQI).
9. Industrial Linkages.

An additional SAR documentation completeness assessment is also included.

Actual requirements are retrieved from the uploaded PEC reference documents.

## 6. System Architecture

```mermaid
flowchart TD
    A[PEC Reference Documents] --> C[Document Processing]
    B[University SAR and Evidence] --> C
    C --> D[Text Extraction and OCR]
    D --> E[Document Chunking]
    E --> F[TF-IDF Retrieval]
    F --> G[Gemini AI Gap Analysis]
    G --> H[Source Reference Validation]
    H --> I[Dashboard and Gap Analysis Report]
    I --> J[Human Validation]
    J --> K[CSV Report Download]
```

## 7. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| User Interface | Streamlit |
| Generative AI | Google Gemini API |
| AI Methodology | Retrieval-Augmented Generation |
| Document Retrieval | TF-IDF and Cosine Similarity |
| PDF Processing | PyMuPDF |
| DOCX Processing | python-docx |
| OCR | Tesseract |
| Data Processing | Pandas |
| Machine Learning | Scikit-learn |
| Version Control | GitHub |
| Deployment | Streamlit Community Cloud |

## 8. Repository Structure

```text
PEC-AccrediAI/
├── app.py
├── document_processor.py
├── analysis_engine.py
├── requirements.txt
├── packages.txt
├── README.md
├── LICENSE
└── .gitignore
```

## 9. Application Workflow

1. Upload PEC reference documents.
2. Upload the university SAR and supporting evidence.
3. Select accreditation assessment areas.
4. Confirm authorization for external AI processing.
5. Run AI gap analysis.
6. Review the documentary readiness dashboard.
7. Examine detailed findings and source references.
8. Validate findings through human review.
9. Download the gap analysis report.

## 10. Documentary Assessment Status

| Status | Description |
|---|---|
| Compliant | Retrieved evidence appears to satisfy the identified requirement. |
| Partially Compliant | Evidence is available but may be incomplete. |
| Evidence Not Found | Relevant evidence was not found in retrieved excerpts. |
| Unable to Assess | Insufficient information for reliable assessment. |

These classifications represent preliminary documentary assessments rather than official accreditation decisions.

## 11. Installation and Local Execution

Clone the repository:

```bash
git clone https://github.com/Waheed-74/PEC-AccrediAI.git
cd PEC-AccrediAI
```

Install Python dependencies:

```bash
pip install -r requirements.txt
```

For scanned PDF processing, install Tesseract OCR and English language data on your operating system.

Create a local file:

```text
.streamlit/secrets.toml
```

Add your Gemini API key:

```toml
GEMINI_API_KEY = "YOUR_API_KEY"
```

Never commit the actual API key or secrets file to GitHub.

Run the application:

```bash
streamlit run app.py
```

## 12. Privacy and Responsible AI

- API credentials are managed through Streamlit Secrets.
- Uploaded documents are processed in memory.
- No persistent application database is required.
- Relevant document excerpts are transmitted to Gemini for AI analysis.
- Users must ensure authorization for external AI processing.
- Confidential and personal information should be removed before uploading.
- AI-generated findings require human verification.
- Missing retrieved evidence does not establish institutional non-compliance.
- Historical SARs should not be judged retrospectively against later requirements.

## 13. Limitations

- Free-tier AI API quotas may restrict analysis.
- OCR accuracy depends on document quality.
- Complex tables, diagrams and embedded images may require manual examination.
- TF-IDF retrieval may miss semantically relevant evidence.
- AI-generated findings may contain errors.
- The prototype does not provide exhaustive accreditation coverage.
- Documentary readiness scores are indicative and are not PEC-approved metrics.

## 14. Future Enhancements

- Semantic embedding-based retrieval.
- Advanced document and table extraction.
- Automated accreditation evidence mapping.
- Interactive accreditation question-answering.
- Enhanced criterion-wise compliance tracking.
- PDF and Word report generation.
- Institutional accreditation management dashboards.
- Support for additional accreditation frameworks.

## 15. Hackathon Deliverables

| Deliverable | Link |
|---|---|
| Source Code | https://github.com/Waheed-74/PEC-AccrediAI |
| Product Requirements Document | https://docs.google.com/document/d/14M75a-X-NTQcwu_7_N6Rv5LacNQaxmsk/edit?usp=sharing&ouid=109418764140472454741&rtpof=true&sd=true |
| Working Application | To be updated |
| Presentation Slides | To be updated |
| Presentation Video | To be updated |

## 16. Development Cost

PEC-AccrediAI has been designed using free and open-source software, free-tier AI services and free community hosting.

The target development and deployment cost for the hackathon prototype is zero, subject to platform usage limits.

## 17. Disclaimer

PEC-AccrediAI is an independent educational and research prototype developed for the PakAngel's Generative & Agentic AI Training Hackathon.

It is not an official Pakistan Engineering Council application and does not issue accreditation decisions.

Final accreditation assessment remains the responsibility of the authorized accreditation body and its evaluators.

## 18. License

The source code is released under the MIT License.

---

**PEC-AccrediAI**

*Human-Centered AI for Engineering Education*

*Smarter Accreditation. Stronger Compliance.*
