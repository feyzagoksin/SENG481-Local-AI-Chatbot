import { api } from './api.js';
import { $, el, dateGroup, dateValue } from './utils.js';
export async function getConversations(){const result=await api.list();return result.conversations || [];}
export function renderHistory(items,activeId,search,onSelect,onDelete,busy){
  const list=$('history');list.replaceChildren();
  const sorted=[...items].filter(c=>String(c.title||'New Chat').toLowerCase().includes(search.toLowerCase())).sort((a,b)=>(dateValue(b.updated_at||b.created_at)?.getTime()||0)-(dateValue(a.updated_at||a.created_at)?.getTime()||0)||Number(b.id)-Number(a.id));
  if(!sorted.length){list.append(el('p','empty-history',search?'No matching conversations.':'No conversations yet.'));return;}
  let lastGroup;
  for(const item of sorted){const group=dateGroup(item.updated_at||item.created_at);if(group!==lastGroup){list.append(el('div','group',group));lastGroup=group;}
    const row=el('div',`history-row${item.id===activeId?' active':''}`);
    const open=el('button','history-title',item.title||'New Chat');open.title=item.title||'New Chat';open.disabled=busy;open.onclick=()=>onSelect(item.id);if(item.id===activeId)open.setAttribute('aria-current','true');
    const del=el('button','history-delete','×');del.setAttribute('aria-label',`Delete ${item.title||'conversation'}`);del.disabled=busy;del.onclick=()=>onDelete(item);row.append(open,del);list.append(row);
  }
}
