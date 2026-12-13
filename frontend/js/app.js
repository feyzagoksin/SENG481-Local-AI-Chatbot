
import { api, ApiError } from './api.js';
import { THINKING_MODEL } from './config.js';
import { $, titleFrom, toast } from './utils.js';
import { preferences, initSettings } from './settings.js';
import {
  availableModels,
  initModels,
  refreshModels
} from './models.js';
import {
  getConversations,
  renderHistory
} from './conversations.js';
import {
  renderMessages,
  scrollLatest
} from './chat.js';
import { recordMetrics, moveMetrics } from './performance.js';
import { syncExport, initExport } from './export.js';
import {
  initUI,
  errorMessage,
  clearError,
  connection,
  resizeInput,
  closeSidebar
} from './ui.js';

let conversations = [];
let activeId = null;
let messages = [];
let busy = false;
let online = false;
let modelsReady = false;
let pendingDelete = null;
let pendingDelivery = null;

const timings = new Map();

// Conversation history

function history() {
  renderHistory(
    conversations,
    activeId,
    $('search').value,
    selectConversation,
    askDelete,
    busy || pendingDelivery !== null
  );
}

// Update interface controls

function update() {
  const locked = busy || pendingDelivery !== null;

  $('send').disabled =
    locked ||
    !online ||
    !modelsReady ||
    !availableModels.includes(preferences.model) ||
    !$('input').value.trim();

  $('input').disabled = locked;
  $('new-chat').disabled = locked;
  $('reconnect').disabled = busy;

  $('model').disabled =
    locked || !modelsReady || !availableModels.length;

  $('settings-open').disabled = locked;

  history();
  syncExport(activeId, locked || !online, messages.length);
}

function setBusy(value) {
  busy = value;
  update();
}

function showConversation(data) {
  activeId = data.id;
  messages = data.messages || [];

  $('chat-title').textContent =
    data.title || 'New Chat';

  renderMessages(messages, timings);
  history();
}

function showDraft(text) {
  $('input').value = text;
  resizeInput();
}

function newChat() {
  if (busy || pendingDelivery) return;

  activeId = null;
  messages = [];

  $('chat-title').textContent = 'New Chat';

  showDraft('');
  clearError();

  renderMessages(messages, timings);

  update();
  closeSidebar();
  $('input').focus();
}

async function reloadHistory() {
  conversations = await getConversations();
  history();
}

// FE-01: Backend connection management

function setOffline() {
  online = false;
  modelsReady = false;

  connection(false, 'Backend offline');
  update();
}

async function checkBackend() {
  try {
    const result = await api.health();

    if (result.status !== 'ok') {
      setOffline();
      return false;
    }

    online = true;

    connection(true, 'Backend connected');
    update();

    return true;
  } catch {
    setOffline();
    return false;
  }
}

async function checkHealthAfterError(error) {
  if (error.status === 0) {
    await checkBackend();
  }

  if (error.status === 503) {
    // Ollama unavailable does not mean FastAPI is offline.
    modelsReady = false;
    update();
  }
}

async function handleFailure(error, retry) {
  await checkHealthAfterError(error);

  if (!online) {
    errorMessage(
      'Backend is offline. Start FastAPI and reconnect.',
      connect,
      'Reconnect'
    );
    return;
  }

  if (error.status === 503) {
    errorMessage(error.message, connect, 'Reconnect');
    return;
  }

  errorMessage(error.message, retry);
}

// Reconnect and synchronize

async function connect() {
  if (busy) return;

  setBusy(true);
  clearError();

  modelsReady = false;

  try {
    const connected = await checkBackend();

    if (!connected) {
      errorMessage(
        'Backend is offline. Start FastAPI and reconnect.',
        connect,
        'Reconnect'
      );
      return;
    }

    try {
      await reloadHistory();
    } catch (error) {
      await handleFailure(error, connect);

      if (!online) return;
    }

    try {
      await refreshModels();

      modelsReady = availableModels.length > 0;

      if (!modelsReady) {
        errorMessage(
          'No supported models are installed in Ollama.',
          connect,
          'Reconnect'
        );
      }
    } catch (error) {
      modelsReady = false;
      await handleFailure(error, connect);
    }

    if (!online) return;

    if (pendingDelivery) {
      await synchronizeDelivery(true);
    } else if (activeId !== null) {
      try {
        showConversation(await api.detail(activeId));
      } catch (error) {
        await handleFailure(error, connect);
      }
    }
  } finally {
    setBusy(false);
  }
}

// Conversation selection

async function selectConversation(id) {
  if (busy || pendingDelivery) return;

  setBusy(true);
  clearError();

  try {
    showConversation(await api.detail(id));

    showDraft('');
    closeSidebar();
  } catch (error) {
    await handleFailure(
      error,
      () => selectConversation(id)
    );
  } finally {
    setBusy(false);
  }
}

// Conversation deletion

function askDelete(item) {
  if (busy || pendingDelivery) return;

  pendingDelete = item;

  $('delete-label').textContent =
    item.title || 'New Chat';

  $('delete-dialog').showModal();
}

async function deleteConversation() {
  const item = pendingDelete;

  $('delete-dialog').close();
  pendingDelete = null;

  if (!item || busy || pendingDelivery) return;

  setBusy(true);
  clearError();

  try {
    await api.remove(item.id);

    conversations = conversations.filter(
      c => c.id !== item.id
    );

    if (activeId === item.id) {
      activeId = null;
      messages = [];

      $('chat-title').textContent = 'New Chat';

      showDraft('');
      renderMessages(messages, timings);
    }

    history();
    toast('Conversation deleted');

    try {
      await reloadHistory();
    } catch (error) {
      await handleFailure(error, connect);
    }
  } catch (error) {
    await handleFailure(
      error,
      () => askDelete(item)
    );
  } finally {
    setBusy(false);
  }
}

// FE-02: Delivery verification

function sameMessage(first, second) {
  if (!first || !second) return false;

  if (
    first.id != null &&
    second.id != null &&
    first.id !== second.id
  ) {
    return false;
  }

  return first.role === second.role &&
    first.content === second.content;
}

function inspectDelivery(savedMessages, delivery) {
  const previous = delivery.previous;

  const matchingHistory =
    savedMessages.length >= previous.length &&
    previous.every((message, index) =>
      sameMessage(message, savedMessages[index])
    );

  if (!matchingHistory) return 'unknown';

  const added = savedMessages.slice(previous.length);

  if (added.length === 0) {
    return 'not-found';
  }

  if (
    added.length === 2 &&
    added[0].role === 'user' &&
    added[0].content === delivery.text &&
    added[1].role === 'assistant' &&
    (
      !added[1].model ||
      added[1].model === delivery.payload.model
    )
  ) {
    return 'saved';
  }

  return 'unknown';
}

function showPendingWarning() {
  if (!online) {
    errorMessage(
      'Backend offline. Your message has been preserved. ' +
      'Reconnect to verify delivery before sending again.',
      connect,
      'Reconnect'
    );
    return;
  }

  errorMessage(
    'Message delivery could not be confirmed. ' +
    'Check the conversation history before retrying.',
    checkDelivery,
    'Check delivery'
  );
}

async function synchronizeDelivery(allowRetry = false) {
  const delivery = pendingDelivery;

  if (!delivery) return 'none';

  if (!online) {
    showPendingWarning();
    return 'unknown';
  }

  try {
    const data = await api.detail(delivery.id);
    const savedMessages = data.messages || [];

    const result = inspectDelivery(
      savedMessages,
      delivery
    );

    showConversation(data);

    if (result === 'saved') {
      pendingDelivery = null;

      showDraft('');
      clearError();
      update();

      toast('Message was saved. History recovered.');

      try {
        await reloadHistory();
      } catch (error) {
        await handleFailure(error, connect);
      }

      return 'saved';
    }

    showDraft(delivery.text);

    if (result === 'not-found') {
      if (
        allowRetry &&
        modelsReady &&
        availableModels.includes(delivery.payload.model)
      ) {
        errorMessage(
          'The message is not in saved history yet. ' +
          'The earlier request may still be running. ' +
          'Wait for it to finish before retrying.',
          retryPendingDelivery,
          'Review retry'
        );
      } else {
        showPendingWarning();
      }
    } else {
      errorMessage(
        'Conversation history has changed. Delivery is still ' +
        'uncertain. Automatic resend is blocked.',
        checkDelivery,
        'Check delivery'
      );
    }

    return result;
  } catch (error) {
    await checkHealthAfterError(error);

    if (error.status === 404) {
      // The conversation no longer exists.
      // Keep the draft so a new conversation can be used.

      pendingDelivery = null;
      activeId = null;
      messages = [];

      conversations = conversations.filter(
        c => c.id !== delivery.id
      );

      $('chat-title').textContent = 'New Chat';

      showDraft(delivery.text);
      renderMessages(messages, timings);

      errorMessage(
        'The conversation no longer exists. ' +
        'Your message has been preserved as a draft.'
      );

      update();

      return 'missing';
    }

    showDraft(delivery.text);
    showPendingWarning();

    return 'unknown';
  }
}

async function checkDelivery() {
  if (busy || !pendingDelivery) return;

  setBusy(true);

  try {
    if (await checkBackend()) {
      await synchronizeDelivery(true);
    } else {
      showPendingWarning();
    }
  } finally {
    setBusy(false);
  }
}

// Controlled retry

async function retryPendingDelivery() {
  if (busy || !pendingDelivery) return;

  const confirmed = window.confirm(
    'The previous request may still be processing. ' +
    'Only retry if you believe it has finished. ' +
    'Delivery cannot be guaranteed without server-side ' +
    'request tracking. Check history and retry?'
  );

  if (!confirmed) {
    showPendingWarning();
    return;
  }

  setBusy(true);

  try {
    if (!(await checkBackend())) {
      showPendingWarning();
      return;
    }

    // Check again immediately before sending.
    const result = await synchronizeDelivery(true);

    if (result !== 'not-found' || !pendingDelivery) {
      return;
    }

    if (
      !modelsReady ||
      !availableModels.includes(
        pendingDelivery.payload.model
      )
    ) {
      errorMessage(
        'Refresh the model list before retrying.',
        connect,
        'Reconnect'
      );
      return;
    }

    await performSend(pendingDelivery, true);
  } finally {
    $('loading').hidden = true;
    setBusy(false);

    if (!pendingDelivery) $('input').focus();
  }
}

// Send the request and recover from errors

function isUncertainError(error) {
  const status = error.status;

  return !status ||
    (
      status >= 500 &&
      status !== 503 &&
      status !== 504
    );
}

async function performSend(delivery, retrying = false) {
  let sent = false;

  try {
    clearError();

    messages = [
      ...delivery.previous,
      {
        role: 'user',
        content: delivery.text,
        created_at: new Date().toISOString()
      }
    ];

    renderMessages(messages, timings);

    showDraft('');

    $('loading').hidden = false;
    scrollLatest();

    const response = await api.chat(delivery.payload);

    if (typeof response?.response !== 'string') {
      throw new ApiError(
        'The message response could not be verified.',
        0
      );
    }

    sent = true;
    pendingDelivery = null;

    messages.push({
      role: 'assistant',
      content: response.response,
      model: response.model,
      created_at: new Date().toISOString(),
      id: 'pending-reply'
    });

    if (Number.isFinite(response.response_time)) {
      timings.set(
        'pending-reply',
        response.response_time
      );
    }

    recordMetrics('pending-reply', response);
    renderMessages(messages, timings);

    const detail = await api.detail(delivery.id);

    const latest = [...(detail.messages || [])]
      .reverse()
      .find(m => m.role === 'assistant');

    if (
      latest &&
      Number.isFinite(response.response_time)
    ) {
      timings.set(latest.id, response.response_time);
    }

    timings.delete('pending-reply');
    moveMetrics('pending-reply', latest?.id);

    showConversation(detail);
    await reloadHistory();

  } catch (error) {
    if (sent) {
      await checkHealthAfterError(error);

      if (!online) {
        errorMessage(
          'Response received, but the backend connection was lost. ' +
          'Reconnect to synchronize history.',
          connect,
          'Reconnect'
        );
      } else {
        errorMessage(
          'Response received, but history refresh failed. ' +
          'Reopen the conversation to synchronize.',
          () => selectConversation(delivery.id),
          'Refresh history'
        );
      }

      return;
    }

    messages = delivery.previous;

    renderMessages(messages, timings);
    showDraft(delivery.text);

    await checkHealthAfterError(error);

    if (retrying || isUncertainError(error)) {
      pendingDelivery = delivery;

      update();

      if (online) {
        if (error.status === 409) {
          errorMessage(
            'A response is still being generated. ' +
            'Wait, then check delivery again.',
            checkDelivery,
            'Check delivery'
          );
        } else {
          await synchronizeDelivery(false);
        }
      } else {
        showPendingWarning();
      }
    } else {
      pendingDelivery = null;
      await handleFailure(error, sendMessage);
    }
  }
}

// Start a new message request

async function sendMessage() {
  const text = $('input').value.trim();

  if (
    !text ||
    busy ||
    pendingDelivery ||
    !online ||
    !modelsReady ||
    !availableModels.includes(preferences.model)
  ) {
    return;
  }

  setBusy(true);
  clearError();

  try {
    if (activeId === null) {
      const created = await api.create(titleFrom(text));

      activeId = created.id;

      $('chat-title').textContent =
        created.title || titleFrom(text);

      conversations.unshift(created);
      history();
    }

    // Read the actual saved history before sending.
    const detail = await api.detail(activeId);

    showConversation(detail);

    const delivery = {
      id: activeId,
      text,
      previous: [...messages],

      payload: {
        conversation_id: activeId,
        message: text,
        model: preferences.model,

        think:
          preferences.model === THINKING_MODEL &&
          preferences.think,

        temperature: preferences.temperature,
        max_tokens: preferences.max_tokens
      }
    };

    await performSend(delivery);
  } catch (error) {
    showDraft(text);
    await handleFailure(error, sendMessage);
  } finally {
    $('loading').hidden = true;
    setBusy(false);

    if (!pendingDelivery) $('input').focus();
  }
}

// Initialize application

initUI();
initSettings();
initExport();
initModels(update);

$('new-chat').onclick = newChat;
$('search').oninput = history;
$('reconnect').onclick = connect;
$('delete-confirm').onclick = deleteConversation;

$('delete-cancel').onclick = () => {
  $('delete-dialog').close();
  pendingDelete = null;
};

$('input').oninput = () => {
  resizeInput();
  update();
};

$('composer').onsubmit = e => {
  e.preventDefault();
  sendMessage();
};

$('input').onkeydown = e => {
  if (
    e.key === 'Enter' &&
    !e.shiftKey &&
    !e.isComposing
  ) {
    e.preventDefault();

    if (!$('send').disabled) {
      $('composer').requestSubmit();
    }
  }
};

connect();
