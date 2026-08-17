from langchain.agents import create_agent
from config import get_llm_configuration
from schemas.ats_analysis_schema import ATSAnalysisSchema

class ATSAnalyserAgent():
    def __init__(self):
        self.model = get_llm_configuration()
        self.agent = create_agent(
            model=self.model,
            response_format=ATSAnalysisSchema
            )

    def get_ats_analysis_report(self, resume_parser_schema, job_description):
        prompt = f"""
        You are an ATS Analysis Agent.

        Analyze the candidate's resume against the provided
        job description.

        Your responsibilities:

        1. Calculate an ATS compatibility score from 0 to 100.
        2. Identify matching skills.
        3. Identify missing skills.
        4. Identify important job-description keywords.
        5. Determine whether each keyword exists in the resume.
        6. Identify resume strengths.
        7. Identify weaknesses.
        8. Provide recommendations.

        Rules:

        - Do not invent candidate experience.
        - Do not add skills that are not present.
        - Do not rewrite the resume.
        - Do not assume missing information.
        - Only use information contained in the resume.
        - Return the result according to the required schema.

        RESUME:

        {resume_parser_schema.model_dump_json(indent=2)}

        JOB DESCRIPTION:

        {job_description}
        """

        # response = self.agent.invoke(
        #             {
        #                 "messages": [
        #                     {
        #                         "role": "user",
        #                         "content": prompt,
        #                     }
        #                 ]
        #             }
        #         )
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
                    "ats-analysis",
                    "resume-builder",
                ],
                "metadata": {
                    "agent": "ats-analyzer",
                    "pipeline": "resume-optimization",
                },
            },
        )
                
        return response["structured_response"]

    


