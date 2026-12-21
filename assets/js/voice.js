const out=document.getElementById('out'),alt=document.getElementById('alt');let timer=null;
function say(t){out.textContent=t;try{speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(t);u.lang='en-IN';speechSynthesis.speak(u)}catch(e){}}
function go(url,label){if(document.getElementById('dry').checked){say('Dry run: would open '+label);return}
 say('Opening '+label);setTimeout(()=>location.href=url,600)}
function run(raw){const c=KiranVoice.parse(raw);alt.textContent='Heard: '+raw+' · intent: '+c.intent;
 switch(c.intent){
  case 'open_site':go(c.url,c.site);break;
  case 'search':go(c.url,'search for '+c.query);break;
  case 'time':say('Time is '+new Date().toLocaleTimeString('en-IN'));break;
  case 'date':say('Today is '+new Date().toLocaleDateString('en-IN',{weekday:'long',day:'numeric',month:'long',year:'numeric'}));break;
  case 'timer':case 'reminder':clearTimeout(timer);
    say((c.intent==='reminder'?'Reminder set: '+c.text:'Timer set')+' for '+c.seconds+' seconds. Keep this page open.');
    timer=setTimeout(()=>say(c.intent==='reminder'?'Reminder: '+c.text:'Timer done'),c.seconds*1000);break;
  case 'note':{const li=document.createElement('li');li.textContent=c.text;
    document.getElementById('notes').appendChild(li);say('Note saved on this page: '+c.text);break;}
  case 'calculate':say(c.expression+' = '+c.result);break;
  case 'cancelled':say('Okay, cancelled. Nothing opened.');break;
  case 'stop':speechSynthesis.cancel();out.textContent='Stopped';break;
  case 'help':say('Say open GitHub, search jobs in Hyderabad, timer 5 minutes, or calculate 12 times 8.');break;
  default:say('Not understood: '+raw+'. Try open GitHub or search jobs in Hyderabad.');}}
document.getElementById('runBtn').onclick=()=>run(document.getElementById('text').value);
document.getElementById('text').onkeydown=e=>{if(e.key==='Enter')run(e.target.value)};
document.getElementById('stop').onclick=()=>{speechSynthesis.cancel();clearTimeout(timer);out.textContent='Stopped'};
document.getElementById('mic').onclick=()=>{const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
 if(!SR){say('Voice not supported here. Use Chrome, or type below.');return}
 const r=new SR();r.lang='en-IN';r.interimResults=true;r.maxAlternatives=3;
 r.onstart=()=>out.textContent='Listening… speak now';
 r.onerror=e=>say(e.error==='not-allowed'?'Microphone blocked. Allow Microphone for this site in Chrome, then try again.':'Voice error: '+e.error);
 r.onresult=e=>{const t=e.results[e.results.length-1];
   out.textContent=(t.isFinal?'You said: ':'Listening: ')+t[0].transcript;
   if(t.isFinal){if(t.length>1)alt.textContent='Also heard: '+[...t].slice(1).map(a=>a.transcript).join(' / ');
     run(t[0].transcript)}};
 try{r.start()}catch(e){say('Tap again and speak.')}};
