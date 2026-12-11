export const $ = id => document.getElementById(id);
export function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}
export function dateValue(value) { if (!value) return null; const date = new Date(value); return Number.isNaN(date.getTime()) ? null : date; }
export function timeLabel(value) { return dateValue(value)?.toLocaleTimeString([], {hour:'2-digit',minute:'2-digit'}) || ''; }
export function dateGroup(value) {
  const d = dateValue(value); if (!d) return 'Earlier';
  const now = new Date(), yesterday = new Date(); yesterday.setDate(now.getDate()-1);
  if(d.toDateString()===now.toDateString()) return 'Today';
  if(d.toDateString()===yesterday.toDateString()) return 'Yesterday';
  return d.toLocaleDateString([], {month:'short',day:'numeric',year:'numeric'});
}
export function titleFrom(message) { const text = message.replace(/\s+/g,' ').trim(); return text.length>48 ? text.slice(0,47)+'…' : text || 'New Chat'; }
let toastTimer;
export function toast(text) { const t=$('toast'); t.textContent=text;t.hidden=false;clearTimeout(toastTimer);toastTimer=setTimeout(()=>t.hidden=true,2800); }
export async function copy(text) { try { await navigator.clipboard.writeText(text);toast('Copied to clipboard'); } catch { toast('Clipboard unavailable. Select the text to copy.'); } }
