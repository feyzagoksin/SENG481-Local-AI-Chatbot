import { API_BASE_URL } from './config.js';
export class ApiError extends Error {
  constructor(message, status = 0) { super(message); this.status = status; }
}
async function request(path, method = 'GET', body) {
  let response;
  try {
    response = await fetch(`${API_BASE_URL}/api${path}`, {
      method, ...(body === undefined ? {} : {headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})
    });
  } catch { throw new ApiError('Cannot reach the backend. Check that FastAPI is running.'); }
  if (!response.ok) {
    let detail = '';
    try { detail = (await response.json()).detail; } catch { /* Non-JSON response */ }
    const messages = {404: typeof detail === 'string' && /model/i.test(detail) ? 'The selected model is not available. Refresh the model list.' : 'Conversation not found. Refresh the conversation list.',409:'A response is already being generated. Wait, then try again.',422:'Invalid request. Check your message and model settings.',503:'Ollama is unavailable. Start Ollama and refresh the connection.',504:'The model timed out. Try a shorter prompt or a smaller model.',500:'The server could not complete the request.'};
    throw new ApiError(messages[response.status] || `Request failed (HTTP ${response.status}).`, response.status);
  }
  return response.json();
}
export const api = {
  health: () => request('/health'), models: () => request('/models'),
  list: () => request('/conversations'), create: title => request('/conversations','POST',{title}),
  detail: id => request(`/conversations/${encodeURIComponent(id)}`),
  remove: id => request(`/conversations/${encodeURIComponent(id)}`,'DELETE'),
  chat: data => request('/chat','POST',data)
};
