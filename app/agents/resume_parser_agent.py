from langchain.agents import create_agent
from schemas.resume_parser_schema import ResumeSchema
from config import get_llm_configuration

class ResumeParserAgent():
    def __init__(self):
        self.model = get_llm_configuration()
        self.agent = create_agent(
                model=self.model,
                response_format = ResumeSchema
                )
    def parse_resume(self, resume_text: str):
        """
        Parse resume text using the LangChain Gemini agent.

        Args:
            resume_text: Text extracted from the resume PDF.

        Returns:
            Agent response containing the parsed resume information.
        """

        prompt = f"""
        You are a Resume Parser Agent.

        Your job is to analyze the resume text and identify:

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

        Rules:

        1. Do not improve the resume.
        2. Do not rewrite the resume.
        3. Do not invent information.
        4. Extract only information that exists in the resume.
        5. If information is not available, clearly indicate that it is not available.
        6. Preserve the original meaning of the resume.

        Resume:

        {resume_text}
        """

        # response = self.agent.invoke(
        #     {
        #         "messages": [
        #             {
        #                 "role": "user",
        #                 "content": prompt,
        #             }
        #         ]
        #     }
        # )

        response = self.agent.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": prompt,
            }
        ]
    },
    config={
        "tags": [
            "resume-parser",
            "resume-builder",
        ],
        "metadata": {
            "agent": "resume-parser",
            "pipeline": "resume-optimization",
        },
    },
)

        return response["structured_response"]
