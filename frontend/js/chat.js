import { $, el, timeLabel, copy } from './utils.js';
import { metricsText } from './performance.js';
// A safe subset of Markdown: only DOM nodes and text are created; raw HTML is never parsed.
function inline(parent,text){
  const parts=text.split(/(`[^`\n]+`|\*\*[^*\n]+\*\*|\*[^*\n]+\*)/g);
  for(const part of parts){if(part.startsWith('`')&&part.endsWith('`')&&part.length>1)parent.append(el('code','inline-code',part.slice(1,-1)));else if(part.startsWith('**')&&part.endsWith('**')&&part.length>3)parent.append(el('strong','',part.slice(2,-2)));else if(part.startsWith('*')&&part.endsWith('*')&&part.length>1)parent.append(el('em','',part.slice(1,-1)));else parent.append(document.createTextNode(part));}
}
function codeBlock(code,language){const box=el('div','code-wrap'),head=el('div','code-head'),button=el('button','copy','Copy code');button.onclick=()=>copy(code);head.append(el('span','',language||'code'),button);const pre=el('pre'),content=el('code');
  // Small lexical highlighter, not a language parser.
  const pattern=/("[^"\n]*"|'[^'\n]*'|\b(?:def|class|return|if|else|elif|for|while|in|import|from|print|const|let|function|async|await|new|true|false|True|False|None|null|try|except|raise|export)\b)/g;
  for(const part of code.split(pattern)){if(!part)continue;if(/^['"]/.test(part))content.append(el('span','token-string',part));else if(/^(def|class|return|if|else|elif|for|while|in|import|from|print|const|let|function|async|await|new|true|false|True|False|None|null|try|except|raise|export)$/.test(part))content.append(el('span','token-keyword',part));else content.append(document.createTextNode(part));}
  pre.append(content);box.append(head,pre);return box;
}
export function markdown(text){const root=el('div','message-body');const lines=String(text).replace(/\r\n/g,'\n').split('\n');let i=0;
  while(i<lines.length){let line=lines[i++];if(!line.trim())continue;
    if(/^\s*```/.test(line)){const lang=line.trim().slice(3).trim();const code=[];while(i<lines.length&&!/^\s*```\s*$/.test(lines[i]))code.push(lines[i++]);if(i<lines.length)i++;root.append(codeBlock(code.join('\n'),lang));continue;}
    const heading=line.match(/^(#{1,6})\s+(.+)/);if(heading){const node=el('h'+Math.min(4,heading[1].length+1));inline(node,heading[2]);root.append(node);continue;}
    const bullet=/^\s*[-*+]\s+/,number=/^\s*\d+\.\s+/;const regex=bullet.test(line)?bullet:number.test(line)?number:null;
    if(regex){const list=el(regex===bullet?'ul':'ol');do{const item=el('li');inline(item,line.replace(regex,''));list.append(item);if(i>=lines.length||!regex.test(lines[i]))break;line=lines[i++];}while(true);root.append(list);continue;}
    const p=el('p');inline(p,line);while(i<lines.length&&lines[i].trim()&&!/^\s*```|^#{1,6}\s|^\s*[-*+]\s|^\s*\d+\.\s/.test(lines[i])){p.append(el('br'));inline(p,lines[i++]);}root.append(p);
  }return root;
}
export function renderMessages(messages, timings){const list=$('message-list');list.replaceChildren();const visible=messages.filter(m=>m.role==='user'||m.role==='assistant');$('welcome').hidden=visible.length>0;list.hidden=!visible.length;
  for(const m of visible){const row=el('article',`message ${m.role}`),meta=el('div','message-meta');meta.append(el('strong','',m.role==='user'?'You':'Local AI'));
    if(m.model&&m.role==='assistant')meta.append(el('span','',m.model));const time=timeLabel(m.created_at);if(time)meta.append(el('span','',time));if(m.id!=null&&timings.has(m.id))meta.append(el('span','',`${timings.get(m.id).toFixed(2)} s`));const stats=m.id!=null?metricsText(m.id):'';if(stats)meta.append(el('span','',stats));
    if(m.role==='assistant'){const b=el('button','copy','Copy response');b.onclick=()=>copy(m.content);meta.append(b);}row.append(meta,m.role==='assistant'?markdown(m.content):el('div','message-body',m.content));list.append(row);
  }scrollLatest();}
export function scrollLatest(){const area=$('messages');area.scrollTop=area.scrollHeight;}
