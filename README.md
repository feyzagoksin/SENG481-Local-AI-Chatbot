# SENG481 - Local AI Chatbot

## Project Overview

This project is developed as part of the SENG 481 -
Introduction to Generative AI course at Ankara Bilim University.

The aim of this project is to develop a local AI chatbot
using large language models through Ollama. The application
will allow users to interact with AI models without relying
on external cloud-based AI services.

## Project Objectives

- Develop a locally running AI chatbot.
- Integrate multiple large language models.
- Maintain conversation context.
- Store and manage conversation history.
- Provide a user-friendly interface.
- Compare the performance of different AI models.

## Planned Features

- Interactive chat interface
- Multiple model selection
- Conversation context management
- Conversation history
- Create and delete conversations
- Offline AI inference
- Thinking mode control
- Model performance evaluation

## Technologies

| Technology | Purpose |
|---|---|
| Python | Backend development |
| FastAPI (proposed) | REST API |
| Ollama | Local LLM execution |
| SQLite (proposed) | Conversation storage |
| Frontend (TBD) | User interface |
| Git and GitHub | Version control and collaboration |

## Supported AI Models

- Qwen 2.5 1.5B
- Qwen 2.5 3B
- Qwen 3 4B

## Project Structure

    SENG481-Local-AI-Chatbot/
    ├── frontend/
    ├── backend/
    ├── database/
    ├── utils/
    ├── tests/
    ├── docs/
    ├── assets/
    ├── requirements.txt
    ├── README.md
    └── .gitignore

## Prerequisites

- Python 3.12 (recommended)
- Git
- Ollama
- A suitable code editor

## Initial Setup

Clone the repository:

    git clone https://github.com/feyzagoksin/SENG481-Local-AI-Chatbot.git

Navigate to the project directory:

    cd SENG481-Local-AI-Chatbot

Install Ollama from:

https://ollama.com/download

Download the AI models:

    ollama pull qwen2.5:1.5b
    ollama pull qwen2.5:3b
    ollama pull qwen3:4b

Verify the installed models:

    ollama list

## Collaboration Rules

- The main branch contains the stable project version.
- Each team member works on a separate branch.
- Changes should be reviewed through pull requests.
- Local model files and databases must not be committed.
- Each member should document and test their contribution.

## Documentation

- [Frontend Guidelines](frontend/README.md)
- [API Specification](docs/API.md)
- [Team Task Distribution](docs/TASKS.md)
- [Module Interfaces](docs/INTERFACES.md)


## Project Status

Under Development

## Course Information

- University: Ankara Bilim University
- Course: SENG 481 - Introduction to Generative AI
- Semester: Fall 2026
- Submission Deadline: December 18, 2026

## Team Roles and Responsibilities

| Member | Role | Branch |
|---|---|---|
| feyza nur gökşin | LLM Integration | feature/llm |
| elif berra özdemir | Database and Conversation Management | feature/database |
| zeynep sare arslan | Backend API Development | feature/backend |
| sıla demirel | Frontend Development | feature/frontend |
| berra bayındır | Performance and Advanced Features | feature/extras |
| ceren torun | Testing and Model Evaluation | feature/testing |
| betül kılıç | Research and Documentation | docs/report |


The roles are ordered according to implementation
dependencies and integration priorities. Team members
can work in parallel.

Detailed responsibilities are available in
[Task Distribution](docs/TASKS.md).

## Shared Responsibilities

All team members are responsible for:

- Implementing their assigned tasks.
- Testing their own contributions.
- Documenting their implementation.
- Writing the relevant sections of the final report.
- Reviewing pull requests.
- Supporting system integration.
- Fixing issues related to their own modules.
- Participating in the presentation and live demo preparation.

Workload distribution may be adjusted collectively
depending on task complexity and project progress.
