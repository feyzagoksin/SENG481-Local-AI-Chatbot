# Local AI Chatbot — Frontend

SENG 481 · HTML5, CSS3 and Vanilla JavaScript (ES modules). No runtime Node.js, npm, build tools, CDN or frontend framework is required.

## Run locally

From the repository root, open Ollama and install a supported model if necessary:

```sh
ollama pull qwen2.5:3b
```

Terminal 1 (activate the existing Python environment, e.g. `conda activate localchat`):

```sh
python -m pip install -r requirements.txt
python -m uvicorn backend.main:app --reload
```

Terminal 2, also from the repository root:

```sh
python -m http.server 3000 --bind 127.0.0.1 --directory frontend
```

Open http://127.0.0.1:3000 in a browser. Do not open index.html through file://. The backend URL is set in `js/config.js`. The provided backend CORS configuration already includes localhost and 127.0.0.1 on port 3000. Refresh connection using the sidebar button after starting backend/Ollama or installing models.

## Structure and ownership

- `index.html`: accessible application layout, dialogs and controls.
- `css/style.css`, `responsive.css`, `themes.css`: layout, mobile behavior and design tokens.
- `js/config.js`, `api.js`: backend URL, centralized HTTP requests and error mapping.
- `js/app.js`: application state, event coordination, send/create/delete flows.
- `js/chat.js`: message rendering and safe subset of Markdown (headings, lists, emphasis, inline and fenced code). Raw HTML is displayed as text; simple keyword/string highlighting is not a complete language parser.
- `js/conversations.js`: conversation history, search and date grouping.
- `js/models.js`, `settings.js`: dynamic model selection, thinking restriction and local preferences. Coordinate these two modules with member 5 before committing or merging; model settings fall within their assigned scope.
- `js/ui.js`, `utils.js`: responsive navigation, errors, clipboard, dates and other shared helpers.

## API contract

| Method | Endpoint | Use |
| --- | --- | --- |
| GET | `/api/health` | Backend health |
| GET | `/api/models` | Installed supported models |
| GET | `/api/conversations` | Stored conversation list |
| POST | `/api/conversations` | Create on first send, with a title derived from the prompt |
| GET | `/api/conversations/{id}` | Restore stored messages |
| POST | `/api/chat` | Send message and model settings; receive completed response |
| DELETE | `/api/conversations/{id}` | Delete after confirmation |

Conversation history is loaded from the backend, not from localStorage. Only theme/model preferences are stored locally. Response time is shown for responses received in the current browser session, not persisted by the supplied history API. Generation disables navigation and duplicate sends within this tab. Explicit failures can be retried; for uncertain delivery, verify history before resending. There is no streaming simulation. Unsupported authentication, renaming, upload and voice controls are omitted. Export and token throughput are not implemented in this package (member 5's integration work).

## Verification status

Executed in the development environment: JavaScript syntax checks for all nine modules; HTML ID uniqueness and referenced-file checks; CSS brace balance; mock-fetch tests covering the seven API methods/paths, JSON request payload, status codes 404/409/422/500/503/504, network error and title/date helpers. These are development checks only, not actual Ollama or database integration tests. Browser automation was attempted, but local navigation was blocked by the execution environment; visual and browser-interaction verification remain pending. The private repository and full database source were not available; this implementation follows the backend code and integration contract shared in the conversation. No Python or database files are included or changed.

## Manual acceptance checklist (pending)

1. Start backend and Ollama; verify connection and dynamic model list.
2. Create a chat by sending a prompt. Verify genuine assistant response, loading state and response time.
3. Open another chat, return to the first, and refresh the page; verify saved history.
4. Delete a test conversation and verify it disappears after refresh.
5. Try blank input, Enter/Shift+Enter, Markdown/code display, and copy controls.
6. Check light/dark preferences after reload, search, collapsed sidebar and mobile width.
7. Check model settings, including thinking disabled for Qwen 2.5 and enabled for Qwen 3 if installed.
8. Stop Ollama, then test error and retry after restarting it. Stop backend and test reconnect.
9. Check browser console and network requests. Record real test results before claiming pass in the report.
