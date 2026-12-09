# Frontend Development

## Overview

This directory contains the user interface of the
Local AI Chatbot application.

## Technology Selection

The frontend developer is free to choose a suitable
frontend technology, such as:

- React
- Vue.js
- HTML, CSS and JavaScript
- Other compatible frontend technologies

## Responsibilities

- Design the chat interface.
- Display user and assistant messages.
- Provide model selection.
- Display conversation history.
- Allow users to create and delete conversations.
- Handle loading states and error messages.
- Communicate with the backend API.

## Backend Communication

The frontend will communicate with the backend through
HTTP requests and JSON responses.

Proposed backend URL:

    http://localhost:8000

The API specification is documented in:

    docs/API.md

The frontend should not directly manage Ollama
or access the SQLite database.

## Development Rules

- Keep frontend source code inside this directory.
- Document frontend dependencies.
- Provide installation and execution instructions.
- Do not commit node_modules or generated build files.
- Follow the agreed API specification.

