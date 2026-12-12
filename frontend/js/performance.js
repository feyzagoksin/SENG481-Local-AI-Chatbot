// Performance metrics shown next to assistant messages.
// Values come from the /api/chat response (generated_tokens, tokens_per_second)
// and are kept for the current browser session only (the API does not store them).
const metrics = new Map();

function validNumber(value) { return typeof value === 'number' && Number.isFinite(value) && value >= 0; }

export function recordMetrics(id, response) {
  const tokens = validNumber(response?.generated_tokens) ? response.generated_tokens : null;
  const speed = validNumber(response?.tokens_per_second) ? response.tokens_per_second : null;
  if (tokens === null && speed === null) { metrics.delete(id); return; }
  metrics.set(id, { tokens, speed });
}

export function moveMetrics(from, to) {
  if (metrics.has(from) && to != null) metrics.set(to, metrics.get(from));
  metrics.delete(from);
}

export function metricsText(id) {
  const item = metrics.get(id);
  if (!item) return '';
  const parts = [];
  if (item.tokens !== null) parts.push(`${item.tokens} tokens`);
  if (item.speed !== null) parts.push(`${item.speed.toFixed(1)} tok/s`);
  return parts.join(' \u00b7 ');
}