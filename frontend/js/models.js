import { api } from './api.js';
import { DEFAULT_MODEL } from './config.js';
import { preferences, persist, syncThinking } from './settings.js';
import { $, el } from './utils.js';
export let availableModels = [];
export function initModels(onChange){$('model').onchange=()=>{preferences.model=$('model').value;syncThinking();persist();onChange();};}
export async function refreshModels(){
  const select=$('model');
  try { const data=await api.models();availableModels=Array.isArray(data.models)?data.models:[]; }
  catch(error){availableModels=[];render();throw error;}
  render();
  function render(){
    select.replaceChildren();
    if(!availableModels.length){select.append(el('option','', 'No models available'));select.disabled=true;return;}
    if(!availableModels.includes(preferences.model)) preferences.model=availableModels.includes(DEFAULT_MODEL)?DEFAULT_MODEL:availableModels[0];
    for(const model of availableModels){const option=el('option','',model);option.value=model;select.append(option);}
    select.value=preferences.model;select.disabled=false;syncThinking();persist();
  }
}
