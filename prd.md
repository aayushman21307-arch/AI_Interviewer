Product Requirements Document (PRD)
AI-Powered Resume-Based Interview Platform
Document version: 1.0
Status: Initial product specification
Project type: Final-year academic project
Proposed implementation language: Python
Primary LLM provider: Groq
Video avatar provider: Beyond Presence
1. Product Overview
The AI Interview Platform is a Python-based application that helps a
user practise for a job interview using their own resume and a selected
job role. The user provides their name, selects the role they are
applying for, uploads a PDF resume, and chooses either a text-based
interview or a video interview with an AI avatar.

The application analyses the resume, uses the selected role and
extracted resume information to prepare relevant interview questions,
conducts the interview, evaluates the answers, and produces a scorecard
at the end.

The project is intended to demonstrate practical use of:
- Python application development
- Large Language Models (LLMs)
- Chatbot and conversational AI design
- API integration
- PDF processing and information extraction
- A video-avatar experience through Beyond Presence
The platform is an interview-practice and feedback tool. Its scorecard
is an AI-generated estimate for learning purposes, not a guaranteed
prediction of hiring outcomes.
2. Problem Statement
Candidates may find it difficult to practise interviews that are
relevant to a particular job role and their own experience. Generic
question lists do not always reflect the skills, projects, education, or
experience described in a candidate's resume.

This project aims to provide a guided practice experience in which
interview questions are generated from both the candidate's resume and
their selected role. The candidate can practise through text or a
video-avatar interface and receive structured feedback after the
session.
3. Product Goals
3.1 Primary goals
1. Allow a user to start an interview session by entering their name.
2. Capture the job role the user wants to practise for.
3. Accept a resume in PDF format.
4. Extract and analyse relevant information from the resume.
5. Generate role-specific and resume-aware interview questions using an
   LLM.
6. Offer two interview modes:
   - Text interview
   - Video interview with an avatar powered by Beyond Presence,
     subject to API and integration availability.
7. Evaluate the user's answers using defined criteria.
8. Generate a final scorecard with scores, strengths, improvement
   areas, and an overall summary.
3.2 Learning and technical goals
The implementation should clearly demonstrate the following skills:
  Skill                               Planned use in the project
  Python                              Backend logic, application flow,
file handling, evaluation
orchestration

  LLM                                 Resume understanding, question
generation, follow-up questions,
answer evaluation

  Chatbot                             Managing the interview conversation
and maintaining session context

  APIs                                Calling Groq and integrating Beyond
Presence; optionally exposing
application endpoints

  PDF processing                      Extracting text from uploaded
resumes
Data handling                       Storing session data and interview
results
3.3 Out of scope for the initial version
- Real recruitment, hiring, rejection, or candidate-ranking decisions.
- Claims that an AI score predicts whether a company will hire a
  candidate.
- Automatic verification of the truth of resume claims.
- Multi-user enterprise administration and recruiter dashboards.
- Native mobile applications.
- Support for every resume file format; the initial version accepts
  PDF only.
- Emotion, personality, honesty, or character inference from a
  candidate's face or voice.
- Biometric identification or face recognition.
4. Target Users
Primary user
A student, fresher, or job seeker who wants to practise for an interview
for a selected job role.
Example roles
- Python Developer
- Web Developer
- Data Analyst
- Java Developer
- AI/ML Intern
- Software Developer
The initial application may allow the user to enter a role as free text.
A predefined role list can be added later.
5. User Journey and Main Workflow
The main workflow follows the supplied flowchart.
1. Enter name: The user enters their name to create an interview
   session.
2. Select job role: The user enters or selects the role they are
   applying for.
3. Upload resume: The user uploads their resume as a PDF.
4. AI reads the resume: The application extracts the PDF text and
   asks the LLM to identify relevant information.
5. Choose interview mode: The user chooses a text interview or a
   video interview.
6. Conduct interview: The AI asks questions, receives answers, and
   asks relevant follow-up questions where appropriate.
7. Generate scorecard: The application evaluates the session and
   displays a final report.
8. End session: The user can finish the session and, if
   implemented, start another one.
High-level flow
```mermaid
flowchart TD
    A([Start]) --> B[Enter name]
    B --> C[Enter or select job role]
    C --> D[Upload PDF resume]
    D --> E[Extract and analyse resume]
    E --> F{Choose interview mode}
    F -->|Text| G[Text chatbot interview]
    F -->|Video| H[Video interview with Beyond Presence avatar]
    G --> I[Evaluate interview answers]
    H --> I
    I --> J[Generate scorecard]
    J --> K([End])
```
6. Functional Requirements
FR-01: User name entry
- The application must provide a field for the user's name.
- The name must be associated with the current interview session.
- The application should validate that the field is not empty.
- The name may be displayed on the final scorecard.
- The application should not require account registration for the
  initial version.
Acceptance criteria - A user cannot proceed with a blank name. - The
entered name is retained throughout the current session.
FR-02: Job role entry
- The application must allow the user to enter the role they want to
  practise for.
- The role must be retained for resume analysis, question generation,
  and evaluation.
- The application should reject an empty role.
Acceptance criteria - The selected or entered role is available to
the interview-generation component. - The role appears in the session
summary and final scorecard.
FR-03: PDF resume upload
- The application must accept a PDF resume.
- The application should validate the file type and apply a
  configurable file-size limit.
- The application should show a useful error if the file cannot be
  read.
- The initial version should support text-based PDFs.
- Scanned/image-only PDFs may require OCR and should be treated as a
  later enhancement unless OCR is deliberately added.
Acceptance criteria - A valid, readable PDF can be uploaded. -
Unsupported, corrupt, empty, or unreadable files produce a clear
error. - The raw resume should not be sent to unrelated services.
FR-04: Resume text extraction and analysis
The application should extract text from the PDF using a Python
PDF-processing library. It should then use Groq to structure the
information into useful fields.

Suggested extracted fields:
- Candidate name, if present
- Contact details, if needed for display (avoid retaining them
  unnecessarily)
- Education
- Skills
- Work experience or internships
- Projects
- Certifications
- Tools and technologies
- Relevant achievements
The LLM should return structured data, preferably JSON, rather than an
unstructured paragraph.

The application should distinguish between: - Information explicitly
present in the resume - Information that is missing - Information
inferred by the LLM

The system must not invent experience, skills, qualifications, or
projects that are not supported by the resume.

Acceptance criteria - The extracted resume text is available to the
analysis component. - The analysis result is structured and can be used
by question generation. - If the resume has little or no extractable
text, the user receives an understandable message. - The user can review
the extracted summary before beginning the interview (recommended).
FR-05: Interview mode selection
After resume analysis, the application must show two choices:
1. Text interview: The interview takes place in a chat interface.
2. Video interview: The interview uses a video/avatar experience
   through Beyond Presence, if the required API access and integration
   are available.
The user must be able to choose one mode before the interview starts.

Acceptance criteria - Both choices are clearly displayed. - The
selected mode is stored in the session. - If the video service is
unavailable or not configured, the application explains this and offers
the text mode as a fallback.
FR-06: AI question generation
The LLM should generate questions using: - The selected job role -
Skills and technologies found in the resume - Projects and experience in
the resume - The intended interview difficulty - The interview stage or
question category

Question categories may include: - Introduction and background -
Resume-based questions - Project-based questions - Role-specific
technical questions - Problem-solving or scenario questions -
Behavioural questions

The initial version should use a configurable question count and
interview duration. These values should be set during implementation
rather than assumed to be fixed product requirements.

Questions should be clear, relevant, and suitable for the user's
experience level. The system should avoid asking the same question
repeatedly.

Acceptance criteria - Questions relate to the selected role. - At
least some questions refer to details actually extracted from the
resume. - The application can handle an LLM response that is malformed
or incomplete. - Questions are presented one at a time in the interview.
FR-07: Interview chatbot and conversation management
The interview chatbot is responsible for conducting the session.

It should: - Introduce the interview and explain how to answer. - Ask
one question at a time. - Receive the user's answer. - Maintain relevant
conversation context. - Ask a follow-up question when an answer needs
clarification or deeper explanation. - Move to the next question when
appropriate. - Keep the interview within the configured question count
or time limit. - End the interview politely.

The chatbot should behave like an interviewer, not like a
general-purpose assistant that gives away answers during the assessment.

The application should maintain a structured record of: - Questions
asked - Answers received - Follow-up questions - Answers to follow-ups -
Question category - Any evaluation data associated with the question

Acceptance criteria - The chatbot maintains context during one
interview session. - The user can submit multiple answers in sequence. -
The interview ends when the configured completion condition is met. - A
temporary LLM/API failure does not silently erase the conversation.
FR-08: Text interview
- The user sees the interview question in a chat-style interface.
- The user enters an answer in a text field.
- The application submits the answer to the backend.
- The chatbot decides whether to ask a relevant follow-up or continue.
- The application records the exchange for final evaluation.
Acceptance criteria - The user can read each question and submit an
answer. - The submitted answer is associated with the correct question
and session. - The user can see the conversation history for the current
session.
FR-09: Video interview with Beyond Presence
The video interview mode is intended to provide an AI interviewer
represented by an avatar using Beyond Presence.

The exact implementation depends on the current Beyond Presence API,
SDK, account access, supported input/output modes, and usage terms.
These must be verified before committing to a specific integration
design.

The desired user experience is: 1. The application starts or joins a
video-avatar session. 2. The avatar presents the interview question. 3.
The user responds through the supported interaction method. 4. The
user's response is converted into text if speech recognition is part of
the selected integration. 5. The response is passed to the interview
chatbot and evaluation workflow. 6. The next question is delivered
through the avatar.

Potential supporting components, depending on Beyond Presence
capabilities: - Microphone input - Speech-to-text (STT) - Text-to-speech
(TTS) - Avatar video/audio streaming - Session lifecycle management

These are integration requirements to investigate, not confirmed
features of the selected provider.

Acceptance criteria - The video mode can start and end a provider
session when credentials and API access are configured. - The user
receives clear permission and microphone instructions before recording
or transmitting audio. - If the avatar service fails, the application
communicates the failure and offers text interview as a fallback. - API
keys and secrets are kept on the backend and are never exposed in
frontend code.
FR-10: Answer evaluation
The LLM should evaluate each answer against the question, role, and
relevant resume context.

Suggested evaluation dimensions:
  Dimension                           What it measures
  Relevance                           Whether the answer addresses the
question

  Technical correctness               Accuracy of technical concepts,
where applicable

  Clarity                             Whether the answer is
understandable and organised

  Completeness                        Whether important parts of the
answer are covered
Problem-solving                     Quality of reasoning, where the
question tests it
Evaluation should be based on the content of the answer. The system
should not infer a candidate's personality, honesty, intelligence, or
suitability from appearance, accent, or other sensitive characteristics.

The evaluation prompt should instruct the LLM to: - Use a consistent
scoring rubric. - Explain the reason for each score. - Avoid rewarding
length alone. - Avoid inventing facts. - Mark an answer as insufficient
when evidence is missing. - Return machine-readable structured output.

Acceptance criteria - Each evaluated answer has a score and
explanation. - The evaluation is connected to the question asked. - The
application handles missing or invalid evaluation output. - Scores are
presented as practice feedback, not objective hiring judgments.
FR-11: Final scorecard
At the end of the interview, the application must generate a final
scorecard.

Suggested scorecard contents:
- Candidate name
- Job role
- Interview date/time
- Interview mode
- Number of questions answered
- Overall practice score
- Category-wise scores
- Strong answers or demonstrated strengths
- Areas to improve
- Suggested topics to revise
- A short overall feedback summary
Suggested scoring categories: 1. Technical knowledge 2. Relevance and
completeness 3. Communication clarity (based on answer content, not
accent) 4. Problem-solving, where assessed 5. Resume and project
understanding

A 0--100 overall score may be used if a consistent rubric and weighting
scheme are defined. The weights must be documented and applied
consistently. Do not present an arbitrary LLM-generated number as a
precise measurement.

Acceptance criteria - A scorecard is generated after the interview
ends. - The scorecard includes explanations, not just numbers. - The
scorecard is associated with the correct session. - If evaluation fails
for one answer, the report identifies the missing evaluation rather than
fabricating a score.
7. Non-Functional Requirements
7.1 Usability
- The interface should be simple and understandable for a first-time
  user.
- The workflow should clearly indicate the current step.
- Errors should explain what the user can do next.
- The interview interface should make the current question and answer
  input easy to identify.
7.2 Performance
- PDF extraction should complete quickly for normal resume sizes.
- LLM requests should show a loading state.
- The application should handle slow API responses and timeouts.
- Question generation and final evaluation should avoid unnecessary
  repeated LLM calls.
Actual response-time targets should be selected after a working
prototype is measured.
7.3 Reliability
- Handle missing API keys, network errors, rate limits, timeouts, and
  invalid provider responses.
- Provide a text-mode fallback if the video integration is
  unavailable.
- Avoid losing interview answers when an API request fails.
- Log technical errors without logging unnecessary resume or personal
  information.
7.4 Security and privacy
- Keep Groq and Beyond Presence API credentials in environment
  variables or a secrets manager.
- Never hard-code API keys in source code or commit them to version
  control.
- Validate uploaded files and restrict accepted file types.
- Limit file size and handle files safely.
- Do not expose uploaded resumes or session data publicly.
- Do not retain resumes, audio, video, or transcripts longer than
  necessary for the chosen product behaviour.
- Explain what information is sent to external AI/video providers.
- Obtain clear user consent before sending resume data to an external
  LLM or using microphone/video features.
- Provide a way to end the session and clear temporary session data.
- Use HTTPS when deployed.
7.5 Maintainability
- Separate the user interface, business logic, LLM service, PDF
  processing, and video-provider integration.
- Keep prompts in dedicated files or modules so they can be updated.
- Use configuration values for question count, limits, and scoring
  weights.
- Keep provider-specific code behind service interfaces so providers
  can be changed later.
8. Proposed Technology Stack
  Layer                   Proposed technology     Purpose
  Programming language    Python                  Main application and
backend

  User interface          To be selected          Collect user input and
display interview

  LLM provider            Groq API                Resume analysis,
question generation,
follow-ups, evaluation

  Chatbot logic           Python + Groq           Interview conversation
management

  Resume input            PDF upload              Candidate resume

  PDF text extraction     PyMuPDF or pypdf        Extract text from PDF

  Video avatar            Beyond Presence         AI interviewer avatar,
subject to API
verification

  API communication       HTTP client / provider  Communicate with
SDK                     external services

  Configuration           Environment variables   Store API credentials
(.env locally)        and settings

  Session storage         In-memory initially;    Store interview state
SQLite if persistence   and results
is needed               
Data format             JSON                    Structured LLM outputs
and session data
Technology decisions still to confirm
- Frontend/framework: The project is Python-based, but the
  interface framework has not yet been selected. Streamlit is a
  possible simple Python-first option; FastAPI with a separate
  frontend is another option.
- Groq model: Select an available model after checking current
  Groq documentation, model availability, context limits, and rate
  limits.
- Beyond Presence integration: Confirm API access, SDK, streaming
  method, authentication, and whether the provider supports the
  required real-time avatar workflow.
- Speech recognition and speech output: Select providers or
  libraries only after confirming what Beyond Presence supplies
  natively.
- Database: SQLite is a reasonable initial choice if interview
  history must persist. It is not mandatory for a first prototype.
9. Proposed System Architecture
The application should use a modular architecture.
```mermaid
flowchart TD
    U[User Interface] --> B[Python Application / Backend]
    B --> S[Interview Session Manager]
    B --> P[PDF Resume Processor]
    P --> L[Groq LLM Service]
    S --> L
    L --> Q[Question Generation and Evaluation]
    S --> T[Text Interview Interface]
    S --> V[Beyond Presence Integration]
    V --> S
    Q --> R[Scorecard Generator]
    R --> UI[Final Scorecard]
```
Module responsibilities
1. User interface - Collect name and role. - Accept PDF upload. -
Show resume summary. - Present mode selection. - Display text or video
interview. - Display the final scorecard.

2. Resume processor - Validate PDF. - Extract text. - Clean
unnecessary whitespace. - Pass relevant text to the LLM service. -
Return structured resume information.

3. Groq LLM service - Analyse resume content. - Generate interview
questions. - Generate follow-up questions. - Evaluate answers. - Produce
final feedback.

4. Interview session manager - Create and manage session state. -
Track current question. - Store answers and conversation history. -
Control interview completion. - Handle retries and errors.

5. Beyond Presence adapter - Manage provider authentication and
session calls. - Send or receive the data supported by the provider. -
Handle provider errors. - Keep provider-specific implementation separate
from chatbot logic.

6. Scorecard generator - Combine answer evaluations. - Apply the
documented scoring rubric. - Generate the final report.
10. Suggested Python Project Structure
The exact structure can change with the selected UI framework.
ai-interview-platform/
│
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
├── config/
│   └── settings.py
│
├── modules/
│   ├── resume_parser.py
│   ├── resume_analyzer.py
│   ├── question_generator.py
│   ├── interview_manager.py
│   ├── answer_evaluator.py
│   └── scorecard_generator.py
│
├── services/
│   ├── groq_service.py
│   └── beyond_presence_service.py
│
├── prompts/
│   ├── resume_analysis.txt
│   ├── question_generation.txt
│   ├── follow_up.txt
│   └── answer_evaluation.txt
│
├── models/
│   └── session_models.py
│
├── storage/
│   └── (session data or database files, if enabled)
│
└── tests/
    ├── test_resume_parser.py
    ├── test_question_generator.py
    └── test_scorecard.py
Do not commit .env, uploaded resumes, private transcripts, or
generated session data to a public repository.
11. LLM Design
11.1 Resume analysis prompt
The resume-analysis prompt should ask the model to: - Extract only
information supported by the supplied resume text. - Return a
predictable JSON structure. - Use empty arrays or null values for
missing information. - Identify skills, projects, education, experience,
and technologies. - Avoid making assumptions about missing
qualifications.
11.2 Question generation prompt
The question-generation prompt should include: - Selected job role -
Structured resume summary - Candidate experience level, if supported by
the resume - Desired question categories - Question count and difficulty
settings

It should request a structured list of questions, including each
question's category, purpose, and relevant resume evidence where
applicable.
11.3 Follow-up prompt
The follow-up prompt should receive: - Original question - Candidate's
answer - Relevant resume information - Conversation context

It should decide whether a follow-up is useful. Follow-ups should
clarify or deepen the answer rather than repeat the original question.
11.4 Answer evaluation prompt
The evaluation prompt should receive: - Question - Candidate's answer -
Role - Relevant evaluation criteria

It should return structured scores and evidence-based feedback. The
model should not award points for claims that are not present in the
answer.
11.5 Structured output
Where supported by the selected Groq model/API, request JSON or use a
structured-output mechanism. Validate every response in Python before
using it. If parsing fails, retry safely or show an error; do not assume
the model always returns valid JSON.
12. Data Model (Initial Proposal)
A single interview session may contain:
{
  "session_id": "generated-session-id",
  "candidate_name": "Candidate name",
  "job_role": "Python Developer",
  "resume": {
    "file_name": "resume.pdf",
    "extracted_summary": {},
    "skills": [],
    "projects": [],
    "education": [],
    "experience": []
  },
  "interview_mode": "text",
  "questions": [
    {
      "question_id": "q1",
      "category": "technical",
      "question": "Example interview question",
      "answer": "Candidate response",
      "follow_ups": [],
      "evaluation": {}
    }
  ],
  "scorecard": {},
  "status": "in_progress"
}
This is an illustrative schema, not a requirement to store every field
permanently. Avoid storing unnecessary personal information.
13. Scorecard and Scoring Rubric
A possible initial rubric is:

  Category                          Suggested weight
  Technical correctness                          30%
Relevance and completeness                     25%
Problem-solving and reasoning                  20%
Communication clarity                          15%
Resume/project understanding                   10%
Total                                 100%

These weights are a proposed starting point and should be reviewed
against the types of questions used. For roles where a category is not
assessed, the application should adjust the calculation transparently
rather than assigning an artificial zero.

Each category should include: - Score - Short explanation - Evidence
from the user's answers - One or more improvement suggestions

The final score should be labelled AI practice score or practice
performance score.
14. Error Handling
The application should handle at least these cases:
  Scenario                            Expected behaviour
  Name is empty                       Ask the user to enter a name

  Job role is empty                   Ask the user to enter a role

  Invalid file type                   Reject the upload with a clear
message

  Corrupt or unreadable PDF           Explain that another PDF is needed

  Scanned PDF with no extractable     Explain the limitation; OCR can be
text                                a later enhancement

  Groq API key missing                Show a configuration error to the
developer/user

  Groq rate limit or service error    Show a retry message and preserve
session data

  Invalid LLM JSON                    Validate, retry where appropriate,
and fail safely

  Beyond Presence unavailable         Explain the issue and offer text
interview

  User exits interview                End or mark the session incomplete
Evaluation fails                    Mark the affected answer as not
evaluated; do not invent a score
15. Testing Requirements
Unit testing
- PDF validation and text extraction
- Resume text cleaning
- Session creation and state updates
- Question and answer association
- JSON response validation
- Score calculation
Integration testing
- Groq API connection
- Resume-analysis flow
- Question-generation flow
- Follow-up generation
- Answer evaluation
- Beyond Presence connection and session lifecycle, once API access is
  confirmed
End-to-end testing
Test the complete user journey: 1. Enter name. 2. Enter job role. 3.
Upload a valid PDF. 4. Review resume analysis. 5. Choose text interview.
6. Answer the questions. 7. Complete the interview. 8. View the
scorecard.

Repeat the relevant journey for video mode when the avatar integration
is ready.
Quality checks
- Questions should be relevant to the role.
- Resume-based questions should refer to real extracted details.
- Evaluation should be consistent for the same test cases as far as
  practical.
- The application should not crash on common input or API errors.
- No API keys should appear in logs, browser output, or source
  control.
16. Development Phases
A phased approach reduces integration risk.
Phase 1: Basic application flow
- Create the Python project.
- Build name and role input.
- Add PDF upload.
- Add basic navigation and session state.
Deliverable: User can enter details and upload a resume.
Phase 2: Resume processing
- Add PDF text extraction.
- Validate files.
- Integrate Groq.
- Generate a structured resume summary.
Deliverable: Application can read and summarise a text-based PDF
resume.
Phase 3: LLM interview engine
- Generate role-specific questions.
- Add chatbot conversation management.
- Add follow-up questions.
- Store questions and answers.
Deliverable: A working text interview.
Phase 4: Evaluation and scorecard
- Create evaluation prompts and rubric.
- Evaluate each answer.
- Calculate category and overall scores.
- Generate the final report.
Deliverable: Complete text interview with scorecard.
Phase 5: Beyond Presence video mode
- Verify Beyond Presence API access and documentation.
- Build a small standalone integration test.
- Confirm avatar input/output and session behaviour.
- Connect the avatar to the interview session manager.
- Add required audio transcription/speech output components if needed.
- Add fallback to text mode.
Deliverable: Video-avatar interview, subject to provider
capabilities and access.
Phase 6: Testing and polish
- Test complete workflows.
- Improve error handling and interface.
- Add privacy notices and session cleanup.
- Prepare README, screenshots, architecture diagram, and project
  demonstration.
Deliverable: Final-year project ready for demonstration.
17. Success Criteria
The initial project can be considered successful when:
1. A user can enter their name and job role.
2. A valid PDF resume can be uploaded and read.
3. The system creates a useful structured resume summary.
4. Groq generates relevant interview questions based on the role and
   resume.
5. The text chatbot can conduct a complete interview.
6. The system evaluates answers using a documented rubric.
7. A final scorecard is generated with explanations and improvement
   suggestions.
8. The video-avatar mode is integrated and tested if provider access
   and technical capabilities permit.
9. Common errors are handled without losing the session.
10. The project demonstrates Python, LLM, chatbot, and API integration
    in a clear, modular implementation.
18. Risks and Dependencies
  Risk/dependency         Impact                  Mitigation
  Groq free-tier limits   Requests may be         Check current limits,
or model availability   rate-limited or a model keep model name
change                  may become unavailable  configurable, handle
rate limits, and avoid
depending on unlimited
free usage

  LLM produces inaccurate Weak questions or       Use clear prompts,
or inconsistent output  unreliable feedback     structured output
validation,
evidence-based scoring,
and test cases

  Beyond Presence access  Video mode may take     Verify documentation,
or API capabilities are longer or require a     access, pricing/limits,
uncertain               different integration   and a proof of concept
before building the
full video flow

  Real-time audio         Video interview may     Build and test each
integration is complex  have latency or         audio/avatar component
transcription issues    separately

  Resume PDF contains     Resume analysis may     Explain the limitation;
little extractable text fail                    consider OCR as a later
enhancement

  External services are   Interview cannot        Preserve session state
unavailable             proceed in the affected and provide a text-mode
mode                    fallback
Sensitive data is sent  Privacy risk            Disclose data flow,
to external services                            request consent,
minimise data, and
avoid unnecessary
retention
19. Assumptions and Open Decisions
The following points have not yet been specified and must be decided
during implementation:
1. User interface: Streamlit, another Python UI framework, or a
   separate frontend with a Python backend.
2. Groq model: The exact model will be selected based on current
   availability, capability, and free-tier limits.
3. Beyond Presence: Exact API/SDK, account access, supported
   real-time workflow, and any usage charges or limits must be
   confirmed.
4. Audio handling: Whether speech-to-text and text-to-speech are
   supplied by Beyond Presence or need separate services.
5. Interview length: Question count and time limit.
6. Difficulty: Whether the user can choose beginner, intermediate,
   or advanced.
7. Persistence: Whether the first version stores past interviews or
   only keeps the current session.
8. Export: Whether the scorecard should be downloadable as PDF.
9. Authentication: The initial proposal does not require user
   accounts.
10. Deployment: Local demonstration or cloud deployment.
20. Final Product Definition
The planned product is a Python-based AI interview-practice platform
that reads a candidate's PDF resume, understands the job role they
select, and conducts a personalised interview through either a text
chatbot or a Beyond Presence video avatar. Groq provides the LLM
capabilities for resume analysis, question generation, conversational
follow-ups, and answer evaluation. At the end, the platform generates an
explainable practice scorecard with scores, strengths, and areas for
improvement.

The core implementation priority should be a complete, reliable text
interview workflow first. The Beyond Presence video mode should then
be added through a separate integration layer after its API capabilities
and access