from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    HRFlowable,
    ListFlowable,
    ListItem,
)
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics


class ResumePDFRenderer:

    def __init__(self, output_dir: str = "outputs"):

        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        self.page_width, self.page_height = A4

        self._register_fonts()
        self.styles = self._create_styles()

    # --------------------------------------------------
    # Fonts
    # --------------------------------------------------

    def _register_fonts(self):

        fonts_dir = Path("fonts")

        regular_font = fonts_dir / "DejaVuSans.ttf"
        bold_font = fonts_dir / "DejaVuSans-Bold.ttf"

        if regular_font.exists() and bold_font.exists():

            pdfmetrics.registerFont(
                TTFont(
                    "ResumeRegular",
                    str(regular_font)
                )
            )

            pdfmetrics.registerFont(
                TTFont(
                    "ResumeBold",
                    str(bold_font)
                )
            )

            self.regular_font = "ResumeRegular"
            self.bold_font = "ResumeBold"

        else:

            self.regular_font = "Helvetica"
            self.bold_font = "Helvetica-Bold"

    # --------------------------------------------------
    # Styles
    # --------------------------------------------------

    def _create_styles(self):

        styles = getSampleStyleSheet()

        return {

            "name": ParagraphStyle(
                "ResumeName",
                fontName=self.bold_font,
                fontSize=20,
                leading=24,
                alignment=TA_CENTER,
                spaceAfter=6,
            ),

            "contact": ParagraphStyle(
                "Contact",
                fontName=self.regular_font,
                fontSize=8.5,
                leading=12,
                alignment=TA_CENTER,
                spaceAfter=10,
            ),

            "section": ParagraphStyle(
                "Section",
                fontName=self.bold_font,
                fontSize=10.5,
                leading=14,
                spaceBefore=8,
                spaceAfter=4,
            ),

            "summary": ParagraphStyle(
                "Summary",
                fontName=self.regular_font,
                fontSize=9,
                leading=13,
                spaceAfter=5,
            ),

            "job_title": ParagraphStyle(
                "JobTitle",
                fontName=self.bold_font,
                fontSize=9.5,
                leading=13,
            ),

            "company": ParagraphStyle(
                "Company",
                fontName=self.regular_font,
                fontSize=8.5,
                leading=12,
            ),

            "body": ParagraphStyle(
                "Body",
                fontName=self.regular_font,
                fontSize=8.5,
                leading=12,
            ),

            "bullet": ParagraphStyle(
                "Bullet",
                fontName=self.regular_font,
                fontSize=8.5,
                leading=12,
                leftIndent=12,
                firstLineIndent=-6,
                spaceAfter=2,
            ),

        }

    # --------------------------------------------------
    # Helpers
    # --------------------------------------------------

    def _section_title(self, title):

        return [
            Spacer(1, 4),
            Paragraph(
                title.upper(),
                self.styles["section"]
            ),
            HRFlowable(
                width="100%",
                thickness=0.6,
                spaceBefore=0,
                spaceAfter=5,
            ),
        ]

    def _bullet_list(self, items):

        elements = []

        for item in items:

            if not item:
                continue

            elements.append(
                Paragraph(
                    f"• {item}",
                    self.styles["bullet"]
                )
            )

        return elements

    # --------------------------------------------------
    # Header
    # --------------------------------------------------

    def _build_header(self, resume):

        elements = []

        name = resume.name or "Resume"

        elements.append(
            Paragraph(
                name,
                self.styles["name"]
            )
        )

        contact_items = []

        if resume.email:
            contact_items.append(
                resume.email
            )

        if resume.phone:
            contact_items.append(
                resume.phone
            )

        if resume.location:
            contact_items.append(
                resume.location
            )

        if resume.linkedin:
            contact_items.append(
                resume.linkedin
            )

        if resume.github:
            contact_items.append(
                resume.github
            )

        if resume.portfolio:
            contact_items.append(
                resume.portfolio
            )

        contact_text = " | ".join(
            contact_items
        )

        if contact_text:

            elements.append(
                Paragraph(
                    contact_text,
                    self.styles["contact"]
                )
            )

        return elements

    # --------------------------------------------------
    # Summary
    # --------------------------------------------------

    def _build_summary(self, resume):

        elements = []

        if not resume.professional_summary:
            return elements

        elements.extend(
            self._section_title(
                "Professional Summary"
            )
        )

        elements.append(
            Paragraph(
                resume.professional_summary,
                self.styles["summary"]
            )
        )

        return elements

    # --------------------------------------------------
    # Skills
    # --------------------------------------------------

    def _build_skills(self, resume):

        elements = []

        if not resume.skills:
            return elements

        elements.extend(
            self._section_title("Skills")
        )

        skills_text = " • ".join(
            resume.skills
        )

        elements.append(
            Paragraph(
                skills_text,
                self.styles["body"]
            )
        )

        return elements

    # --------------------------------------------------
    # Experience
    # --------------------------------------------------

    def _build_experience(self, resume):

        elements = []

        if not resume.work_experience:
            return elements

        elements.extend(
            self._section_title(
                "Professional Experience"
            )
        )

        for experience in resume.work_experience:

            job_title = (
                experience.job_title
                or ""
            )

            company = (
                experience.company
                or ""
            )

            location = (
                experience.location
                or ""
            )

            start_date = (
                experience.start_date
                or ""
            )

            end_date = (
                experience.end_date
                or ""
            )

            dates = ""

            if start_date or end_date:

                dates = (
                    f"{start_date} - "
                    f"{end_date}"
                )

            elements.append(
                Paragraph(
                    job_title,
                    self.styles["job_title"]
                )
            )

            company_line = company

            if location:
                company_line += (
                    f" | {location}"
                )

            if dates:
                company_line += (
                    f" | {dates}"
                )

            elements.append(
                Paragraph(
                    company_line,
                    self.styles["company"]
                )
            )

            elements.extend(
                self._bullet_list(
                    experience.bullet_points
                )
            )

            if experience.technologies:

                technologies = (
                    "Technologies: "
                    + ", ".join(
                        experience.technologies
                    )
                )

                elements.append(
                    Paragraph(
                        technologies,
                        self.styles["body"]
                    )
                )

            elements.append(
                Spacer(1, 5)
            )

        return elements

    # --------------------------------------------------
    # Projects
    # --------------------------------------------------

    def _build_projects(self, resume):

        elements = []

        if not resume.projects:
            return elements

        elements.extend(
            self._section_title(
                "Projects"
            )
        )

        for project in resume.projects:

            if project.name:

                elements.append(
                    Paragraph(
                        project.name,
                        self.styles["job_title"]
                    )
                )

            elements.extend(
                self._bullet_list(
                    project.bullet_points
                )
            )

            if project.technologies:

                technologies = (
                    "Technologies: "
                    + ", ".join(
                        project.technologies
                    )
                )

                elements.append(
                    Paragraph(
                        technologies,
                        self.styles["body"]
                    )
                )

            if project.url:

                elements.append(
                    Paragraph(
                        project.url,
                        self.styles["body"]
                    )
                )

            elements.append(
                Spacer(1, 5)
            )

        return elements

    # --------------------------------------------------
    # Education
    # --------------------------------------------------

    def _build_education(self, resume):

        elements = []

        if not resume.education:
            return elements

        elements.extend(
            self._section_title(
                "Education"
            )
        )

        for education in resume.education:

            degree = education.degree or ""

            if education.field_of_study:

                degree += (
                    f" in "
                    f"{education.field_of_study}"
                )

            if degree:

                elements.append(
                    Paragraph(
                        degree,
                        self.styles["job_title"]
                    )
                )

            institution = (
                education.institution
                or ""
            )

            dates = ""

            if (
                education.start_date
                or education.end_date
            ):

                dates = (
                    f" | "
                    f"{education.start_date or ''}"
                    f" - "
                    f"{education.end_date or ''}"
                )

            elements.append(
                Paragraph(
                    institution + dates,
                    self.styles["company"]
                )
            )

            if education.grade:

                elements.append(
                    Paragraph(
                        f"Grade: {education.grade}",
                        self.styles["body"]
                    )
                )

            elements.append(
                Spacer(1, 4)
            )

        return elements

    # --------------------------------------------------
    # Certifications
    # --------------------------------------------------

    def _build_certifications(self, resume):

        elements = []

        if not resume.certifications:
            return elements

        elements.extend(
            self._section_title(
                "Certifications"
            )
        )

        elements.extend(
            self._bullet_list(
                resume.certifications
            )
        )

        return elements

    # --------------------------------------------------
    # Achievements
    # --------------------------------------------------

    def _build_achievements(self, resume):

        elements = []

        if not resume.achievements:
            return elements

        elements.extend(
            self._section_title(
                "Achievements"
            )
        )

        elements.extend(
            self._bullet_list(
                resume.achievements
            )
        )

        return elements

    # --------------------------------------------------
    # Languages
    # --------------------------------------------------

    def _build_languages(self, resume):

        elements = []

        if not resume.languages:
            return elements

        elements.extend(
            self._section_title(
                "Languages"
            )
        )

        elements.append(
            Paragraph(
                " • ".join(
                    resume.languages
                ),
                self.styles["body"]
            )
        )

        return elements

    # --------------------------------------------------
    # Additional Information
    # --------------------------------------------------

    def _build_additional_information(
        self,
        resume
    ):

        elements = []

        if not resume.additional_information:
            return elements

        elements.extend(
            self._section_title(
                "Additional Information"
            )
        )

        elements.extend(
            self._bullet_list(
                resume.additional_information
            )
        )

        return elements

    # --------------------------------------------------
    # Generate PDF
    # --------------------------------------------------

    def generate_pdf(
        self,
        resume,
        filename="optimized_resume.pdf"
    ):

        output_path = (
            self.output_dir / filename
        )

        document = SimpleDocTemplate(

            str(output_path),

            pagesize=A4,

            rightMargin=16 * mm,
            leftMargin=16 * mm,

            topMargin=14 * mm,
            bottomMargin=14 * mm,
        )

        story = []

        # Header
        story.extend(
            self._build_header(resume)
        )

        # Summary
        story.extend(
            self._build_summary(resume)
        )

        # Skills
        story.extend(
            self._build_skills(resume)
        )

        # Experience
        story.extend(
            self._build_experience(resume)
        )

        # Projects
        story.extend(
            self._build_projects(resume)
        )

        # Education
        story.extend(
            self._build_education(resume)
        )

        # Certifications
        story.extend(
            self._build_certifications(resume)
        )

        # Achievements
        story.extend(
            self._build_achievements(resume)
        )

        # Languages
        story.extend(
            self._build_languages(resume)
        )

        # Additional information
        story.extend(
            self._build_additional_information(
                resume
            )
        )

        document.build(story)

        return str(output_path)