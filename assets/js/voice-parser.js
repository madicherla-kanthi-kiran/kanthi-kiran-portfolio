// Kiran voice command parser v2 — same rules as jarvis_multimodal.py. No wake word, no phone control.
(function(root){
const SITES={youtube:"https://www.youtube.com",whatsapp:"https://wa.me/",gmail:"https://mail.google.com",
maps:"https://maps.google.com",portfolio:"https://kanthi-kiran.vercel.app",
github:"https://github.com/madicherla-kanthi-kiran",linkedin:"https://www.linkedin.com/in/kanthi-kiran-04a02b25a",
demo:"https://kanthi-kiran.vercel.app/demo.html",projects:"https://kanthi-kiran.vercel.app/projects.html",
resume:"https://kanthi-kiran.vercel.app/resume.pdf"};
const ALIASES={mail:"gmail",map:"maps",project:"projects",cv:"resume"};

// Safe arithmetic evaluator (no eval/Function): + - * / % parentheses, unary minus.
function evaluate(expr){let i=0;const s=expr.replace(/\s+/g,"");
 function peek(){return s[i]} function eat(c){if(s[i]===c){i++;return true}return false}
 function num(){const m=/^(\d+(\.\d+)?|\.\d+)/.exec(s.slice(i));if(!m)throw 0;i+=m[0].length;return parseFloat(m[0])}
 function factor(){if(eat("-"))return -factor();if(eat("+"))return factor();
   if(eat("(")){const v=expr_();if(!eat(")"))throw 0;return v}return num()}
 function term(){let v=factor();while(peek()==="*"||peek()==="/"||peek()==="%"){const op=s[i++];const r=factor();
   v=op==="*"?v*r:op==="/"?v/r:v%r}return v}
 function expr_(){let v=term();while(peek()==="+"||peek()==="-"){const op=s[i++];const r=term();
   v=op==="+"?v+r:v-r}return v}
 const v=expr_();if(i!==s.length)throw 0;return v}
function norm(s){s=(s||"").toLowerCase().trim().replace(/[.?!]+$/,"")
 .replace(/^(hey|hi|hello)\s+(kiran|jarvis)[,\s]*/,"").replace(/\s+/g," ");
 for(const a in ALIASES)s=s.replace(new RegExp("\\b"+a+"\\b","g"),ALIASES[a]);return s;}
function parse(raw){const cmd=norm(raw);
 if(!cmd)return{intent:"empty",confidence:0};
 if(/\b(don't|do not|never|cancel)\b/.test(cmd))return{intent:"cancelled",confidence:.95,text:cmd};
 if(["stop","quiet"].includes(cmd))return{intent:"stop",confidence:.99};
 if(["help","what can you do","commands"].includes(cmd))return{intent:"help",confidence:.99};
 let m=cmd.match(/^(?:search|find|look up)(?: for)? (.+?)(?: on (youtube|google|github|linkedin))?$/);
 if(m){const base={youtube:"https://www.youtube.com/results?search_query=",github:"https://github.com/search?q=",
   linkedin:"https://www.linkedin.com/search/results/all/?keywords="}[m[2]]||"https://www.google.com/search?q=";
   return{intent:"search",query:m[1],site:m[2]||"google",url:base+encodeURIComponent(m[1]),confidence:.96};}
 m=cmd.match(/^(?:open|go to|launch|show)(?: my| the)? ([a-z ]+)$/);
 if(m&&SITES[m[1].trim()])return{intent:"open_site",site:m[1].trim(),url:SITES[m[1].trim()],confidence:.98};
 if(/\bwhat(?:'s| is)?(?: the)? time\b/.test(cmd))return{intent:"time",confidence:.97};
 if(/\bwhat(?:'s| is)?(?: the)? date\b/.test(cmd))return{intent:"date",confidence:.97};
 m=cmd.match(/^(?:set )?(?:a )?timer (?:for )?(\d+(?:\.\d+)?)\s*(seconds?|minutes?|hours?)$/);
 if(m)return{intent:"timer",seconds:parseFloat(m[1])*({second:1,minute:60,hour:3600}[m[2].replace(/s$/,"")]),confidence:.97};
 m=cmd.match(/^remind me to (.+?) in (\d+(?:\.\d+)?)\s*(minutes?|hours?)$/);
 if(m)return{intent:"reminder",text:m[1],seconds:parseFloat(m[2])*(m[3].startsWith("minute")?60:3600),confidence:.94};
 m=cmd.match(/^(?:note|remember)(?: that)? (.+)$/);
 if(m)return{intent:"note",text:m[1],confidence:.93};
 m=cmd.match(/^(?:calculate|what is|compute) ([0-9+\-*/(). %]+)$/);
 if(m){try{const v=evaluate(m[1]);
   if(typeof v!=="number"||!isFinite(v))throw 0;
   return{intent:"calculate",expression:m[1],result:v,confidence:.95};}catch(e){return{intent:"calculate_error",confidence:.5};}}
 if(SITES[cmd])return{intent:"open_site",site:cmd,url:SITES[cmd],confidence:.9};
 return{intent:"unknown",text:cmd,confidence:.25};}
root.KiranVoice={parse,SITES};
if(typeof module!=="undefined")module.exports={parse,SITES};
})(typeof window!=="undefined"?window:globalThis);
