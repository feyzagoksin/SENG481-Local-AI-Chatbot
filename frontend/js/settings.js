import { STORAGE_KEY, DEFAULT_MODEL, THINKING_MODEL } from './config.js';
import { $, toast } from './utils.js';
const defaults = {model:DEFAULT_MODEL,temperature:0.7,max_tokens:512,think:false,theme:'dark'};
let saved = {};
try { saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || '{}') || {}; } catch { /* use defaults */ }
export const preferences = {...defaults,...saved};
if (!Number.isFinite(preferences.temperature)||preferences.temperature<0||preferences.temperature>2) preferences.temperature=.7;
if (!Number.isInteger(preferences.max_tokens)||preferences.max_tokens<1||preferences.max_tokens>32768) preferences.max_tokens=512;
preferences.think = preferences.think===true;
preferences.theme = preferences.theme==='light'?'light':'dark';
export function persist() { try {localStorage.setItem(STORAGE_KEY,JSON.stringify(preferences));} catch { /* usable without persistence */ } }
export function syncThinking() {
  const allowed = preferences.model===THINKING_MODEL;
  $('think').disabled=!allowed; if(!allowed) {preferences.think=false;$('think').checked=false;}
  $('thinking-hint').textContent=allowed?'The model may reason before producing its final response.':'Available only for Qwen 3 4B.';
}
function applyTheme(){document.documentElement.dataset.theme=preferences.theme;$('theme-toggle').textContent=preferences.theme==='dark'?'☀  Light theme':'☾  Dark theme';}
export function initSettings(){
  applyTheme(); $('theme-toggle').onclick=()=>{preferences.theme=preferences.theme==='dark'?'light':'dark';applyTheme();persist();};
  $('settings-open').onclick=()=>{ $('temperature').value=preferences.temperature;$('temperature-value').textContent=preferences.temperature;$('max-tokens').value=preferences.max_tokens;$('think').checked=preferences.think;syncThinking();$('settings-dialog').showModal();};
  $('settings-close').onclick=()=>$('settings-dialog').close();
  $('temperature').oninput=()=>$('temperature-value').textContent=$('temperature').value;
  $('settings-save').onclick=()=>{if(!$('max-tokens').reportValidity() || !$('max-tokens').value){toast('Enter a valid token limit.');return;}preferences.temperature=Number($('temperature').value);preferences.max_tokens=Number($('max-tokens').value);preferences.think=!$('think').disabled&&$('think').checked;persist();$('settings-dialog').close();toast('Preferences saved');};
}
