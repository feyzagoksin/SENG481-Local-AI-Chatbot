# Team Task Distribution

## 1. LLM Integration Developer

Branch: feature/llm

Responsible files:
- backend/llm.py
- backend/model_routes.py (new file)

Tasks:
- Establish Python integration with Ollama.
- Implement model listing and selection logic.
- Implement the GET /api/models endpoint.
- Integrate the three selected Qwen models.
- Implement thinking mode control.
- Implement streaming responses.
- Prepare system prompts.
- Handle model connection and execution errors.
- Document LLM function interfaces.

Dependencies:
- No prior module implementation is required.
- Coordinate API schemas with the backend developer.

Deliverable:
A functional LLM integration module and model listing API.


## 2. Database and Conversation Management Developer

Branch: feature/database

Responsible files:
- database/db_manager.py
- backend/chatbot.py

Tasks:
- Design the SQLite database.
- Create conversations and messages tables.
- Implement conversation creation and deletion.
- Implement message storage and retrieval.
- Manage conversation context.
- Prepare previous messages for LLM requests.
- Handle database errors.
- Document database and conversation management functions.

Dependencies:
- No prior module implementation is required.
- Coordinate message formats with the LLM developer.

Deliverable:
A functional conversation management and storage system.


## 3. Backend API Developer

Branch: feature/backend

Responsible files:
- backend/main.py
- backend/schemas.py
- backend/config.py

Tasks:
- Develop the FastAPI application.
- Implement health, chat and conversation endpoints.
- Define request and response schemas.
- Implement input validation.
- Configure CORS.
- Handle API errors.
- Connect the LLM and database modules to the API.
- Register the model router created by Member 1.
- Document API endpoints and execution instructions.

Dependencies:
- Member 1: LLM integration.
- Member 2: Database and conversation management.
- Use mock functions until these modules are available.

Deliverable:
A functional and documented REST API.


## 4. Frontend Developer

Branch: feature/frontend

Responsible directory:
- frontend/ (core interface files)

Tasks:
- Select a suitable frontend technology.
- Establish the frontend project structure.
- Design and implement the main chat interface.
- Display user and assistant messages.
- Implement the conversation history interface.
- Implement new and delete conversation controls.
- Handle loading states and errors.
- Integrate the core frontend with the backend API.
- Document frontend installation and execution.

Dependencies:
- Member 3: Backend API.
- Coordinate frontend technology and component structure
  with Member 5.
- Use mock JSON responses until the API is available.

Deliverable:
A functional and user-friendly core chatbot interface.


## 5. Performance and Advanced Features Developer

Branch: feature/extras

Responsible files:
- utils/performance.py
- utils/export.py
- Advanced frontend components agreed with Member 4

Tasks:
- Measure response generation time.
- Calculate token generation speed.
- Prepare model performance statistics.
- Implement conversation export in TXT and JSON formats.
- Implement temperature configuration.
- Implement maximum response length configuration.
- Develop the model selection interface.
- Develop the thinking mode control interface.
- Develop advanced settings and performance display components.
- Coordinate feature integration with Members 1, 3 and 4.

Dependencies:
- Member 1: Model execution and metadata.
- Member 3: Backend API.
- Member 4: Frontend technology and component structure.

Deliverable:
Performance monitoring, conversation export and advanced
user interface components.


## 6. Testing and Model Evaluation

Branch: feature/testing

Responsible directory:
- tests/

Tasks:
- Develop automated Python tests.
- Test backend API endpoints.
- Test database operations.
- Prepare a standardized model evaluation dataset.
- Evaluate all three selected Qwen models.
- Evaluate Turkish and English response quality.
- Evaluate instruction-following performance.
- Evaluate conversation context retention.
- Compare model response times.
- Test offline functionality.
- Test application integration.
- Document experimental results.
- Report identified bugs to responsible developers.

Dependencies:
- Independent model evaluation can begin immediately.
- Full integration tests require the implemented modules.

Deliverable:
An automated test suite, model comparison tables and
documented evaluation results.


## 7. Research and Documentation

Branch: docs/report

Responsible directory:
- docs/ (report and presentation files)

Tasks:
- Conduct literature research.
- Collect and organize academic references.
- Coordinate the final project report.
- Prepare system architecture diagrams.
- Prepare the PowerPoint presentation.
- Organize the live demonstration scenario.
- Prepare installation and user documentation.
- Review documentation for consistency.
- Include model comparison and testing results.
- Organize screenshots of the completed application.

Dependencies:
- Literature research and report preparation can begin
  immediately.
- Final technical sections require contributions from
  all team members.
- Final results require Member 6's evaluation findings.

Deliverable:
Final project report, PowerPoint presentation,
and project documentation.


## Suggested Final Report Structure

The following structure is recommended because no specific
report template was stated in the submission announcement.

1. Cover Page
   - Project title, course information and team members.

2. Abstract
   - Brief summary of the project, methodology and results.

3. Introduction
   - Background, motivation and project context.

4. Project Objectives
   - Main objectives and expected outcomes.

5. Technologies and Tools
   - Python, Ollama, Qwen models, backend, frontend,
     database and development tools.

6. System Architecture
   - Architecture diagrams and communication between modules.

7. Implementation
   - Technical implementation of each project module.

8. User Interface
   - Interface design, features and application screenshots.

9. Model Comparison
   - Comparison of the selected language models.

10. Testing and Results
    - Testing methodology, experimental results and findings.

11. Limitations and Future Work
    - Current limitations and possible improvements.

12. Conclusion
    - Overall project outcomes and achievements.

13. References
    - Academic papers, official documentation and other
      relevant sources.

These headings are recommendations, not mandatory
requirements specified by the instructor.


## Shared Responsibilities

Every team member must:

- Implement their assigned tasks.
- Test their own implementation.
- Write the report section related to their contribution.
- Document their functions and modules.
- Participate in integration and debugging.
- Review relevant pull requests.
- Fix bugs related to their own implementation.
- Communicate technical dependencies early.
- Participate in the live demo preparation.
- Understand the overall system architecture.

The documentation member is responsible for coordinating
and organizing the report, not writing every technical
section independently.

System integration is a shared responsibility and must
not be assigned entirely to one team member.


## Completed Initial Project Setup

The following initial setup activities have already
been completed:

- GitHub repository creation.
- Project directory structure.
- Gitignore configuration.
- Initial README documentation.
- Initial API specification draft.
- Initial Ollama installation.
- Installation of three Qwen models.
- Initial model testing.
- Team member invitations.
- Creation of all seven development branches.

These activities are recognized as completed project
contributions and are excluded from the remaining
individual task distribution.

Developers must still configure their own local
development environments as necessary.


## Development Order and Dependencies

The integration priority is:

1. LLM Integration
2. Database and Conversation Management
3. Backend API Development
4. Frontend Development
5. Performance and Advanced Features
6. Testing and Model Evaluation
7. Research and Documentation

Members 1 and 2 provide the foundational modules.

Member 3 integrates these modules through the backend API.

Member 4 connects the user interface to the API.

Member 5 integrates performance monitoring and advanced
features into the application.

Member 6 verifies the functionality of the complete system.

Member 7 organizes the technical documentation,
experimental findings and final presentation.


## Parallel Development

The development order represents integration priorities,
not mandatory sequential working.

All team members should begin their tasks in parallel.

Mock data and temporary functions may be used until
dependent modules are available.

All temporary implementations must be replaced or
removed before the final application demonstration.


## Development Schedule

| Date | Target Milestone |
|---|---|
| December 10 | Finalize technologies and technical interfaces |
| December 11 | Complete initial LLM and database modules |
| December 12 | Complete core backend API |
| December 13 | Complete core frontend |
| December 14 | Complete advanced features |
| December 15 | System integration |
| December 16 | Testing and bug fixing |
| December 17 | Final report, presentation and demo rehearsal |
| December 18 | Final submission |

All members should begin their work before their
respective milestone dates.

Internal milestone dates may be adjusted collectively,
but the official submission deadline must be respected.


## GitHub Workflow

1. Accept the GitHub repository invitation.
2. Clone the repository.
3. Fetch the latest changes.
4. Switch to the assigned branch.
5. Update the branch with the latest main changes.
6. Implement the assigned tasks.
7. Test the implementation.
8. Commit changes with descriptive messages.
9. Push changes to the assigned branch.
10. Open a pull request targeting main.
11. Request a code review.
12. Resolve identified issues.
13. Merge approved and tested changes.

Do not push development changes directly to main.

Branch protection rules are not enforced under the
current repository plan. Therefore, all team members
must follow these collaboration rules manually.


## Workload and Coordination

Tasks are distributed with the aim of maintaining
a balanced workload among all seven members.

Estimated individual workload: approximately 8-12 hours,
depending on experience and implementation complexity.

Task distribution may be revised collectively if
significant workload differences arise.

Technology choices, API contracts, module interfaces
and database schemas must be agreed upon before
implementation.

FastAPI and SQLite are proposed technologies that
require team approval.

Frontend technology selection remains the responsibility
of the frontend developer.

Members must coordinate before modifying files assigned
to another team member.

The core application must be completed before optional
advanced features are prioritized.


## Submission Requirements

Deadline:
December 18, 2026 - 23:59

Required deliverables:
- Final Project Report
- Final Project PowerPoint Presentation (.pptx)

Submission platform:
Microsoft Teams

Presentation requirements:
- 10-15 slides.
- Total duration: 10-15 minutes, including the demo.
- Greater emphasis on the live application demo.
- A functional application or prototype.
- Demonstration of the user interface and key features.

Presentation weeks:
- December 21-27, 2026
- December 28, 2026 - January 3, 2027

Presentation order follows the official team
registration list.

Source code, application files and demo files are not
required to be uploaded to Microsoft Teams.

Only one team representative is required to submit
the final report and presentation.
