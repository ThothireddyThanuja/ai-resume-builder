# AI Resume Builder

An AI-powered resume optimization application that transforms an existing resume into a structured, ATS-friendly, professionally formatted resume tailored to a target job description.

The project combines PDF text extraction, structured LLM-based resume parsing, ATS analysis, AI-powered resume optimization, PDF generation, and a Streamlit user interface into an end-to-end resume improvement workflow.

## Features

- Upload an existing resume in PDF format
- Extract resume text from PDF files
- Convert unstructured resume content into a structured Pydantic schema
- Analyze the resume using an AI agent
- Provide a target job description for job-specific optimization
- Perform ATS-focused resume analysis
- Optimize resume content without inventing candidate information
- Generate a professionally formatted PDF resume
- Download the optimized resume directly from the Streamlit application
- Save intermediate AI outputs as JSON for debugging and inspection
- Support LangSmith tracing and observability

## Architecture

```text
User
  |
  v
Streamlit UI
  |
  +-- Upload Resume PDF
  +-- Enter Target Job Description
  |
  v
PDF Data Ingestion
  |
  v
Resume Text Extraction
  |
  v
Resume Parser Agent
  |
  v
Structured ResumeSchema
  |
  v
ATS Analysis Agent
  |
  v
ATS Analysis Report
  |
  v
Resume Optimizer Agent
  |
  +-- Resume Schema
  +-- ATS Analysis
  +-- Target Job Description
  |
  v
Optimized Resume Data
  |
  v
Python PDF Renderer
  |
  v
Optimized Resume PDF
  |
  v
Download
```

## Project Structure

```text
ai-resume-builder/
|
+-- app/
|   +-- agents/
|   |   +-- resume_parser_agent.py
|   |   +-- ats_analysis_agent.py
|   |   +-- resume_optimser_agent.py
|   |
|   +-- data_ingestion/
|   |   +-- pdf_parser.py
|   |
|   +-- schemas/
|   |   +-- resume_schema.py
|   |
|   +-- services/
|   |   +-- pdf_generation.py
|   |
|   +-- uploads/
|   +-- outputs/
|   +-- config.py
|   +-- main.py
|   +-- requirements.txt
|   +-- .env
|
+-- .gitignore
+-- README.md
```

> File names may differ slightly depending on the current implementation.

## End-to-End Workflow

### 1. Resume Upload

The user uploads an existing PDF resume through the Streamlit interface.

### 2. PDF Text Extraction

The `PdfParser` reads the uploaded PDF and extracts its text.

```python
pdf_parser = PdfParser(input_file_path)
resume_text = pdf_parser.load_pdf_file()
```

### 3. Structured Resume Parsing

The Resume Parser Agent converts unstructured resume text into a structured `ResumeSchema`.

The schema contains:

- Contact information
- Professional summary
- Skills
- Work experience
- Projects
- Education
- Certifications
- Achievements
- Languages
- Additional information

### 4. ATS Analysis

The ATS Analysis Agent evaluates the resume against the target job description and identifies:

- Relevant keywords
- Missing keywords
- Skills alignment
- Experience alignment
- Resume strengths
- Resume weaknesses
- ATS improvement opportunities

### 5. Resume Optimization

The Resume Optimizer Agent receives:

```text
Resume Schema
+
ATS Analysis
+
Target Job Description
```

It produces an optimized resume representation.

The optimizer should improve clarity and relevance without inventing experience, skills, education, certifications, projects, or achievements.

### 6. PDF Generation

Python is responsible for deterministic document rendering.

The LLM handles content understanding and optimization, while Python handles:

- Layout
- Typography
- Spacing
- Sections
- PDF generation
- File creation
- Download handling

This produces predictable and reproducible documents.

## AI Agents

### Resume Parser Agent

**Input**

```text
Raw resume text
```

**Output**

```text
ResumeSchema
```

Purpose: extract information from the resume without inventing or improving facts.

### ATS Analysis Agent

**Input**

```text
ResumeSchema
Target Job Description
```

**Output**

```text
ATS Analysis Report
```

Purpose: evaluate the resume against the target role.

### Resume Optimizer Agent

**Input**

```text
ResumeSchema
ATS Analysis
Target Job Description
```

**Output**

```text
Optimized Resume Structure
```

Purpose: create a clearer, stronger, job-targeted resume while preserving factual accuracy.

## Data Modeling

Pydantic models define the structure of resume information.

Example:

```python
from typing import Optional
from pydantic import BaseModel

class ContactInformation(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    portfolio: Optional[str] = None
```

The complete resume is represented by `ResumeSchema`.

Pydantic provides:

- Type validation
- Consistent structure
- Cleaner JSON serialization
- Easier agent-to-agent communication
- More predictable PDF rendering
- Early detection of invalid data

## Streamlit Application

The Streamlit interface provides the user-facing workflow:

1. Upload a resume
2. Enter a target job description
3. Start optimization
4. Run the AI analysis pipeline
5. Generate the optimized PDF
6. Download the final resume

Typical flow:

```text
Upload Resume
      |
      v
Enter Job Description
      |
      v
Generate Optimized Resume
      |
      v
AI Analysis
      |
      v
AI Optimization
      |
      v
PDF Generation
      |
      v
Download
```

## LangSmith Tracing

LangSmith can be used to monitor and debug the AI workflow.

Tracing helps inspect:

- Agent executions
- LLM calls
- Prompts
- Model responses
- Latency
- Errors
- Intermediate steps
- Token usage where supported

Example environment variables:

```env
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_api_key
LANGSMITH_PROJECT=ai-resume-builder
```

Never commit real API keys to GitHub.

## Environment Variables

Create a local `.env` file:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_PRIMARY_MODEL=your_supported_gemini_model
TEMPERATURE=0

LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_api_key
LANGSMITH_PROJECT=ai-resume-builder
```

The `.env` file should be excluded using `.gitignore`.

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/ThothireddyThanuja/ai-resume-builder.git
cd ai-resume-builder
```

### 2. Create a virtual environment

Windows:

```powershell
python -m venv .venv
.venv\Scripts\activate
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r app/requirements.txt
```

### 4. Configure environment variables

Create:

```text
app/.env
```

Add your Gemini and LangSmith configuration.

## Running the Application

From the project root:

```bash
streamlit run app/main.py
```

The terminal will display the local Streamlit URL.

## Output

The application generates a professionally formatted PDF resume, for example:

```text
outputs/
└── optimized_resume.pdf
```

The Streamlit application exposes the generated PDF through a download button.

Intermediate development outputs may include:

```text
resume_schema.json
ats_analysis.json
optimiser_analysis.json
```

## Design Principles

### Separation of Responsibilities

```text
AI
+-- Parse
+-- Analyze
+-- Optimize

Python
+-- Validate
+-- Render
+-- Save
+-- Download
```

### Factual Accuracy

The system should never fabricate:

- Jobs
- Companies
- Degrees
- Certifications
- Skills
- Projects
- Achievements
- Technologies

Only information supported by the source resume should be used.

### ATS-Friendly Output

The generated resume should favor:

- Clear section headings
- Standard resume sections
- Readable typography
- Consistent spacing
- Simple document structure
- Machine-readable text
- Relevant job-description keywords

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application logic |
| Streamlit | Web application UI |
| LangChain | Agent orchestration |
| Google Gemini | LLM-powered resume analysis |
| Pydantic | Structured data validation |
| PDF parser | Resume text extraction |
| ReportLab / PDF library | Resume PDF generation |
| python-dotenv | Environment configuration |
| LangSmith | LLM tracing and observability |
| Git / GitHub | Version control |

## Future Improvements

- Multiple professional resume templates
- Resume preview before download
- ATS score visualization
- Original vs optimized resume comparison
- Multiple target job descriptions
- User-selectable resume styles
- DOCX generation
- Cover-letter generation
- LinkedIn profile optimization
- Resume history and versioning
- Authentication and user accounts
- Cloud deployment
- Automated agent evaluation tests

## Limitations

The quality of the final result depends on:

- Source PDF quality
- Text extraction quality
- Resume completeness
- Target job description quality
- LLM model behavior
- PDF formatting limitations

AI-generated suggestions should always be reviewed before submitting a resume to an employer.

## Security

Never commit secrets to GitHub.

Do not commit:

```text
.env
API keys
Passwords
Private credentials
Personal uploaded resumes
Generated private documents
```

Use `.gitignore` to exclude local and sensitive files.

## License

Add your preferred license before publishing the project for public reuse.

For example:

```text
MIT License
```

## Author

**Thanuja Thothireddy**

AI Resume Builder — an end-to-end AI application for resume parsing, ATS analysis, resume optimization, and professional PDF generation.

## Project Summary

AI Resume Builder is an end-to-end AI application that takes an existing resume and a target job description, extracts and structures candidate information, analyzes ATS alignment, optimizes resume content using AI, and generates a professionally formatted PDF that the user can download.

The project demonstrates practical implementation of:

- LLM-powered applications
- LangChain agents
- Structured output with Pydantic
- Multi-agent pipelines
- ATS-oriented analysis
- Prompt engineering
- PDF processing
- Programmatic document generation
- Streamlit application development
- LangSmith observability
- Environment and secret management
- Git/GitHub project organization
