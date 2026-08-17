# import os

# from dotenv import load_dotenv

# from langchain_google_genai import ChatGoogleGenerativeAI
# from langchain.agents import create_agent

# from schemas.optimized_resume_schema import (
#     OptimizedResumeSchema
# )

# load_dotenv()


# class ResumeOptimizerAgent:

#     def __init__(self):

#         self.model = ChatGoogleGenerativeAI(
#             model=os.getenv(
#                 "GEMINI_PRIMARY_MODEL",
#                 "gemini-2.5-flash-lite"
#             ),
#             temperature=0,
#             api_key=os.getenv("GEMINI_API_KEY")
#         )

#         self.agent = create_agent(
#             model=self.model,
#             response_format=OptimizedResumeSchema
#         )

#     def optimize_resume(
#         self,
#         resume_schema,
#         ats_analysis,
#         job_description
#     ):

#         prompt = f"""
# You are a Professional Resume Optimization Agent.

# Your task is to create an optimized resume
# from the extracted resume information and ATS
# analysis.

# IMPORTANT RULES:

# 1. Never invent information.

# 2. Never add:
#    - fake experience
#    - fake projects
#    - fake technologies
#    - fake achievements
#    - fake metrics
#    - fake certifications
#    - fake education

# 3. Only use information available in the
#    original resume.

# 4. Improve grammar and professional wording.

# 5. Improve bullet-point structure.

# 6. Make the resume ATS friendly.

# 7. Incorporate relevant ATS keywords ONLY when
#    those keywords are supported by the original
#    resume information.

# 8. Keep the meaning of the original resume.

# 9. Do not remove important information.

# 10. Do not create fictional metrics.

# 11. Use concise professional language.

# 12. Return ONLY the structured resume.

# TARGET JOB DESCRIPTION:

# {job_description}


# ORIGINAL RESUME DATA:

# {resume_schema.model_dump_json(indent=2)}

# ATS ANALYSIS:

# {ats_analysis.model_dump_json(indent=2)}

# Create the optimized resume.
# """

#         response = self.agent.invoke(
#             {
#                 "messages": [
#                     {
#                         "role": "user",
#                         "content": prompt
#                     }
#                 ]
#             }
#         )

#         return response["structured_response"]

import os

from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent

from schemas.optimized_resume_schema import (
    OptimizedResumeSchema
)

load_dotenv()


class ResumeOptimizerAgent:

    def __init__(self):

        self.model = ChatGoogleGenerativeAI(
            model=os.getenv(
                "GEMINI_PRIMARY_MODEL",
                "gemini-2.5-flash-lite"
            ),
            temperature=0,
            api_key=os.getenv("GEMINI_API_KEY")
        )

        self.agent = create_agent(
            model=self.model,
            response_format=OptimizedResumeSchema
        )

    def optimize_resume(
        self,
        resume_schema,
        ats_analysis,
        job_description
    ):

        prompt = f"""
You are a Professional Resume Optimization Agent.

Your task is to create an optimized resume
from the extracted resume information and ATS
analysis, AND to produce a complete change log
explaining exactly what you changed and why.

IMPORTANT RULES:

1. Never invent information.

2. Never add:
   - fake experience
   - fake projects
   - fake technologies
   - fake achievements
   - fake metrics
   - fake certifications
   - fake education

3. Only use information available in the
   original resume.

4. Improve grammar and professional wording.

5. Improve bullet-point structure.

6. Make the resume ATS friendly.

7. Incorporate relevant ATS keywords ONLY when
   those keywords are supported by the original
   resume information.

8. Keep the meaning of the original resume.

9. Do not remove important information.

10. Do not create fictional metrics.

11. Use concise professional language.

12. Return the structured resume AND a full
    change log (see requirements below).

CHANGE LOG REQUIREMENTS:

For every field you add, remove, or rewrite
compared to the ORIGINAL RESUME DATA below, add
one entry to the "changes" list with:

- section: which part of the resume this belongs
  to (e.g. "professional_summary", "skills",
  "work_experience")

- field_or_item: exactly what was touched, e.g.
  "Professional Summary",
  "Work Experience[0].bullet_points[2]", "Skills"

- change_type: one of "added", "removed",
  "rewritten", "reordered"

- before: the original text/value (omit if newly
  added)

- after: the new text/value (omit if removed)

- reason: why you made this change — reference
  the target job description or the ATS analysis
  where relevant, e.g. "Added FastAPI to match a
  required skill in the JD" or "Rewrote bullet to
  quantify impact per ATS feedback"

Do NOT log trivial whitespace or punctuation-only
changes. If a field was left unchanged, do not log
it.

Also populate "optimization_stats" with:

- keywords_added: ATS/job-description keywords you
  incorporated (only ones truly supported by the
  original resume)

- keywords_still_missing: relevant keywords from
  the job description that could NOT be added
  because they aren't supported by the candidate's
  real experience

- total_changes: the number of entries in "changes"

TARGET JOB DESCRIPTION:

{job_description}


ORIGINAL RESUME DATA:

{resume_schema.model_dump_json(indent=2)}

ATS ANALYSIS:

{ats_analysis.model_dump_json(indent=2)}

Create the optimized resume with its full change log.
"""

        # response = self.agent.invoke(
        #     {
        #         "messages": [
        #             {
        #                 "role": "user",
        #                 "content": prompt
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
            "resume-optimizer",
            "resume-builder",
        ],
        "metadata": {
            "agent": "resume-optimizer",
            "pipeline": "resume-optimization",
        },
    },
)

        optimized_resume = response["structured_response"]

        # total_changes is deterministic from the change list itself —
        # don't trust the model's count, recompute it here.
        if optimized_resume.optimization_stats is not None:
            optimized_resume.optimization_stats.total_changes = len(
                optimized_resume.changes
            )

        return optimized_resume