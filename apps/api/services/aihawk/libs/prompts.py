# This module contains the text prompts required by the llm_manager to function.
# Originally, these were in an external `ai_hawk.llm.prompts` library that is missing.
# Some of these represent core decision templates to format unstructured data.

summarize_prompt_template = """
# Summarize the following job description into key requirements.
{text}
"""

personal_information_template = """
Extract the personal contact information from the resume data. Format it properly.
{text}
"""

self_identification_template = """
Extract self-identification details (gender, race, veteran status, disability, etc.) from the text.
{text}
"""

legal_authorization_template = """
Extract work authorization status and visa requirements.
{text}
"""

work_preferences_template = """
Extract work preferences (remote, hybrid, on-site, salary, hours).
{text}
"""

education_details_template = """
Extract and format education history (institutions, degrees, dates, GPA).
{text}
"""

experience_details_template = """
Extract and format work experience (companies, titles, dates, generic responsibilities).
{text}
"""

projects_template = """
Extract project details (name, tech stack, description).
{text}
"""

availability_template = """
Extract availability and notice period.
{text}
"""

salary_expectations_template = """
Extract salary expectations.
{text}
"""

certifications_template = """
Extract certifications and licenses.
{text}
"""

languages_template = """
Extract spoken languages and proficiencies.
{text}
"""

interests_template = """
Extract interests and hobbies.
{text}
"""

coverletter_template = """
Write a compelling cover letter based on the provided resume and job description.
Resume: {resume}
Job Description: {job_description}
"""

determine_section_template = """
Determine which section of a resume or application this text belongs to.
{text}
"""

numeric_question_template = """
Answer the following numeric question based on the candidate's resume/profile. Return only a number.
Question: {question}
Resume: {resume}
"""

options_template = """
Answer the following multiple-choice question by selecting the best option based on the resume. Return ONLY the chosen option exactly as written.
Question: {question}
Options: {options}
Resume: {resume}
"""

resume_or_cover_letter_template = """
Generate text suitable for a resume or cover letter section as requested.
{text}
"""

is_relavant_position_template = """
Evaluate if the candidate's profile is relevant for this specific position. Respond with YES or NO, followed by a brief reason.
Position: {job_description}
Candidate Profile: {resume}
"""
