import { api } from './api.js';
import { THINKING_MODEL } from './config.js';
import { $, titleFrom, toast } from './utils.js';
import { preferences, initSettings } from './settings.js';
import { availableModels, initModels, refreshModels } from './models.js';
import { getConversations, renderHistory } from './conversations.js';
import { renderMessages, scrollLatest } from './chat.js';
import { recordMetrics, moveMetrics } from './performance.js';
import { syncExport, initExport } from './export.js';
import { initUI, errorMessage, clearError, connection, resizeInput, closeSidebar } from './ui.js';
let conversations=[],activeId=null,messages=[],busy=false,online=false;
const timings=new Map();let pendingDelete=null;
function history(){renderHistory(conversations,activeId,$('search').value,selectConversation,askDelete,busy);}
function update(){
  $('send').disabled=busy||!online||!availableModels.includes(preferences.model)||!$('input').value.trim();
  $('input').disabled=busy;$('new-chat').disabled=busy;$('reconnect').disabled=busy;$('model').disabled=busy||!availableModels.length;$('settings-open').disabled=busy;history();syncExport(activeId,busy,messages.length);
}
function setBusy(value){busy=value;update();}
function showConversation(data){activeId=data.id;messages=data.messages||[];$('chat-title').textContent=data.title||'New Chat';renderMessages(messages,timings);history();}
function newChat(){if(busy)return;activeId=null;messages=[];$('chat-title').textContent='New Chat';$('input').value='';clearError();renderMessages(messages,timings);resizeInput();update();closeSidebar();$('input').focus();}
async function reloadHistory(){conversations=await getConversations();history();}
async function connect(){if(busy)return;setBusy(true);clearError();try{const result=await api.health();online=result.status==='ok';connection(online,online?'Backend connected':'Backend unavailable');if(!online)throw Error('Backend health check failed.');}catch(error){online=false;connection(false,'Backend offline');errorMessage(error.message,connect);setBusy(false);return;}
  try{await reloadHistory();}catch(error){errorMessage(error.message,connect);}
  try{await refreshModels();if(!availableModels.length)errorMessage('No supported models are installed in Ollama.',connect);}catch(error){errorMessage(error.message,connect);}finally{setBusy(false);}}
async function selectConversation(id){if(busy)return;setBusy(true);clearError();try{showConversation(await api.detail(id));$('input').value='';resizeInput();closeSidebar();}catch(error){errorMessage(error.message,()=>selectConversation(id));}finally{setBusy(false);}}
function askDelete(item){if(busy)return;pendingDelete=item;$('delete-label').textContent=item.title||'New Chat';$('delete-dialog').showModal();}
async function deleteConversation(){const item=pendingDelete;$('delete-dialog').close();pendingDelete=null;if(!item||busy)return;setBusy(true);clearError();try{await api.remove(item.id);conversations=conversations.filter(c=>c.id!==item.id);if(activeId===item.id){activeId=null;messages=[];$('chat-title').textContent='New Chat';$('input').value='';resizeInput();renderMessages(messages,timings);}history();toast('Conversation deleted');try{await reloadHistory();}catch(error){errorMessage(error.message,connect);}}catch(error){errorMessage(error.message,()=>askDelete(item));}finally{setBusy(false);}}
async function sendMessage(){const text=$('input').value.trim();if(!text||busy||!online||!availableModels.includes(preferences.model))return;
  setBusy(true);clearError();let sent=false,attempted=false;const previous=[...messages];
  try{
    if(activeId===null){const created=await api.create(titleFrom(text));activeId=created.id;$('chat-title').textContent=created.title||titleFrom(text);conversations.unshift(created);history();}
    messages=[...previous,{role:'user',content:text,created_at:new Date().toISOString()}];renderMessages(messages,timings);$('input').value='';resizeInput();$('loading').hidden=false;scrollLatest();
    attempted=true;const response=await api.chat({conversation_id:activeId,message:text,model:preferences.model,think:preferences.model===THINKING_MODEL&&preferences.think,temperature:preferences.temperature,max_tokens:preferences.max_tokens});sent=true;
    messages.push({role:'assistant',content:response.response,model:response.model,created_at:new Date().toISOString(),id:'pending-reply'});if(Number.isFinite(response.response_time))timings.set('pending-reply',response.response_time);recordMetrics('pending-reply',response);renderMessages(messages,timings);
    const detail=await api.detail(activeId);const latest=[...(detail.messages||[])].reverse().find(m=>m.role==='assistant');if(latest&&Number.isFinite(response.response_time))timings.set(latest.id,response.response_time);timings.delete('pending-reply');moveMetrics('pending-reply',latest?.id);showConversation(detail);await reloadHistory();
  }catch(error){
    if(sent){errorMessage('Response received, but history refresh failed. Reopen the conversation to synchronize.',()=>selectConversation(activeId));}
    else {messages=previous;let uncertain=attempted&&(!error.status||error.status===500);if(uncertain&&activeId!==null){try{const data=await api.detail(activeId);messages=data.messages||[];const last=messages.at(-2);if(last?.role==='user'&&last.content===text&&messages.at(-1)?.role==='assistant'&&messages.length>previous.length){sent=true;uncertain=false;}}catch{/* delivery uncertain */}}
      renderMessages(messages,timings);if(!sent)$('input').value=text;resizeInput();
      if(sent)errorMessage('The response was saved. History has been recovered.');else if(uncertain)errorMessage('Delivery could not be confirmed. Reopen the conversation before sending again to avoid duplicate messages.');else errorMessage(error.message,()=>sendMessage());
    }
  }finally{$('loading').hidden=true;setBusy(false);$('input').focus();}
}
initUI();initSettings();initExport();initModels(update);$('new-chat').onclick=newChat;$('search').oninput=history;$('reconnect').onclick=connect;$('delete-confirm').onclick=deleteConversation;$('delete-cancel').onclick=()=>{$('delete-dialog').close();pendingDelete=null;};$('input').oninput=()=>{resizeInput();update();};$('composer').onsubmit=e=>{e.preventDefault();sendMessage();};$('input').onkeydown=e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.isComposing){e.preventDefault();if(!$('send').disabled)$('composer').requestSubmit();}};connect();