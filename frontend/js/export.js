// Conversation export controls (TXT / JSON download).
// The file content is built by the backend (utils/export.py) and downloaded here.
import { API_BASE_URL } from './config.js';
import { $, toast } from './utils.js';

let targetId = null;
let downloading = false;

function refresh(disabled) {
  for (const id of ['export-txt', 'export-json']) {
    const button = $(id);
    if (button) button.disabled = disabled;
  }
}

// Called by app.js whenever the UI state changes.
export function syncExport(conversationId, busy, messageCount) {
  targetId = conversationId;
  refresh(busy || downloading || conversationId === null || !messageCount);
}

async function download(format) {
  if (targetId === null || downloading) return;
  const id = targetId;
  downloading = true;
  refresh(true);
  try {
    let response;
    try {
      response = await fetch(`${API_BASE_URL}/api/conversations/${encodeURIComponent(id)}/export?format=${format}`);
    } catch {
      toast('Cannot reach the backend. Check that FastAPI is running.');
      return;
    }
    if (!response.ok) {
      toast(response.status === 404 ? 'Conversation not found. Refresh the conversation list.' : `Export failed (HTTP ${response.status}).`);
      return;
    }
    const url = URL.createObjectURL(await response.blob());
    const link = document.createElement('a');
    link.href = url;
    link.download = `conversation-${id}.${format}`;
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    toast(`Exported as ${format.toUpperCase()}`);
  } finally {
    downloading = false;
    refresh(targetId === null);
  }
}

export function initExport() {
  const txt = $('export-txt');
  const json = $('export-json');
  if (txt) txt.onclick = () => download('txt');
  if (json) json.onclick = () => download('json');
  refresh(true);
}