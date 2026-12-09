# Team Task Distribution

## 1. LLM Integration Developer

Branch: feature/llm

Responsible files:
- backend/llm.py

Tasks:
- Establish Python integration with Ollama.
- Implement model listing and selection.
- Integrate the three selected Qwen models.
- Implement thinking mode control.
- Implement streaming responses.
- Prepare system prompts.
- Handle model connection and execution errors.

Deliverable:
A functional LLM integration module.

## 2. Backend API Developer

Branch: feature/backend

Responsible files:
- backend/main.py
- backend/schemas.py
- backend/config.py

Tasks:
- Develop the FastAPI application.
- Implement REST API endpoints.
- Define request and response schemas.
- Implement input validation.
- Configure CORS.
- Handle API errors.
- Connect the application modules to the API.

Deliverable:
A functional and documented REST API.

## 3. Frontend Developer

Branch: feature/frontend

Responsible directory:
- frontend/

Tasks:
- Select a suitable frontend technology.
- Design and implement the chat interface.
- Display user and assistant messages.
- Implement model selection.
- Display conversation history.
- Implement new and delete conversation controls.
- Handle loading states and errors.
- Integrate the frontend with the backend API.
- Document frontend installation and execution.

Deliverable:
A functional and user-friendly chatbot interface.

## 4. Database and Conversation Management Developer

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

Deliverable:
A functional conversation management and storage system.

## 5. Performance and Advanced Features Developer

Branch: feature/extras

Responsible files:
- utils/performance.py
- utils/export.py

Tasks:
- Measure response generation time.
- Calculate token generation speed.
- Prepare model performance statistics.
- Implement conversation export in TXT and JSON formats.
- Implement temperature configuration.
- Implement maximum response length configuration.
- Coordinate advanced feature integration with
  frontend, backend and LLM developers.

Deliverable:
Performance monitoring and additional feature modules.

## 6. Testing and Model Evaluation

Branch: feature/testing

Responsible directory:
- tests/

Tasks:
- Develop automated Python tests.
- Test backend API endpoints.
- Test database operations.
- Prepare a standardized model evaluation dataset.
- Evaluate Turkish and English response quality.
- Evaluate conversation context retention.
- Compare model response times.
- Document experimental results.
- Report identified bugs to responsible developers.

Deliverable:
Test suite and model evaluation results.

## 7. Research and Documentation

Branch: docs/report

Responsible directory:
- docs/

Tasks:
- Conduct literature research.
- Collect and organize academic references.
- Coordinate the final project report.
- Prepare system architecture diagrams.
- Prepare the PowerPoint presentation.
- Organize the live demonstration scenario.
- Prepare installation and user documentation.
- Review documentation for consistency.

Deliverable:
Final project report, PowerPoint presentation,
and project documentation.

## Shared Responsibilities

Every team member must:

- Test their own implementation.
- Write the report section related to their contribution.
- Document their functions and modules.
- Participate in integration and debugging.
- Review relevant pull requests.
- Participate in the live demo preparation.

The documentation member is responsible for coordinating
and organizing the report, not writing every technical
section independently.

## Initial Project Setup

The initial project setup includes:

- GitHub repository creation.
- Project directory structure.
- Gitignore configuration.
- Initial README documentation.
- Initial API specification.
- Ollama installation.
- Initial model installation and testing.
- Team collaboration setup.

These activities are recognized as project contributions.

## GitHub Workflow

1. Work on the assigned branch.
2. Commit changes with descriptive messages.
3. Push changes to GitHub.
4. Open a pull request targeting main.
5. Request a code review.
6. Resolve identified issues.
7. Merge approved and tested changes.

Do not push development changes directly to main.

## Workload and Coordination

Tasks are distributed with the aim of maintaining
a balanced workload among all seven members.

Team members should communicate technical difficulties
and dependencies early.

Task distribution may be revised collectively
if significant workload differences arise.

Technology choices, API contracts and module interfaces
must be agreed upon before implementation.

## Submission Requirements

Deadline: December 18, 2026 - 23:59

Required deliverables:
- Final Project Report
- PowerPoint Presentation (.pptx)

Presentation requirements:
- 10-15 slides.
- Total duration: 10-15 minutes, including the demo.
- Greater emphasis on the live application demo.
- A functional application or prototype.

Only one team representative is required to submit
the final report and presentation.
