import { useEffect, useRef, useState } from 'react'
import { Bot, Mic, Send, Square, Minus, X, Check, ChevronDown } from 'lucide-react'
import { useAgent } from '../hooks/useAgent'

export function AgentOverlay(){
 const agent=useAgent(); const [open,setOpen]=useState(false); const [text,setText]=useState(''); const [recording,setRecording]=useState(false); const recognitionRef=useRef<any>(null)
 useEffect(()=>{const C=(window as any).SpeechRecognition||(window as any).webkitSpeechRecognition;if(!C)return;const r=new C();r.continuous=false;r.interimResults=true;r.onresult=(e:any)=>{let s='';for(let i=e.resultIndex;i<e.results.length;i++)s+=e.results[i][0].transcript;setText(s)};r.onend=()=>setRecording(false);r.onerror=(e:any)=>agentSubmitError(e.error==='not-allowed'?'Microphone permission denied':'Voice recognition error');recognitionRef.current=r},[])
 const agentSubmitError=(message:string)=>{setText(text);console.warn(message)}
 const mic=()=>{if(!recognitionRef.current)return agentSubmitError('Speech recognition is unavailable in this browser');if(recording){recognitionRef.current.stop();setRecording(false)}else{try{recognitionRef.current.start();setRecording(true)}catch{agentSubmitError('Could not start microphone')}}}
 const submit=()=>{agent.submit(text);setText('')}
 if(!open)return <button data-agent-overlay className="agent-fab" aria-label="Open AI assistant" onClick={()=>setOpen(true)}><Bot/><span>AI</span></button>
 return <><div data-agent-overlay className={`agent-overlay ${agent.minimized?'agent-minimized':''}`}>
  <header><div className="agent-title"><span className="agent-icon"><Bot size={18}/></span><div><b>SolarDesk AI</b><small className={agent.connected?'online':'offline'}><i/> {agent.connected?'Connected':'Disconnected'}</small></div></div><div className="agent-controls"><button aria-label="Minimize" onClick={()=>agent.setMinimized(!agent.minimized)}>{agent.minimized?<ChevronDown size={17}/>:<Minus size={17}/>}</button><button aria-label="Close agent" onClick={()=>setOpen(false)}><X size={17}/></button></div></header>
  {!agent.minimized&&<><div className="agent-body"><div className="agent-status"><span>{agent.status.replace('_',' ')}</span><b>{agent.activities.length} activity</b></div>
   <div className="agent-activity" aria-live="polite">{agent.activities.length?agent.activities.slice(-8).map((x,i)=><div key={i}><span className="activity-dot"/> {x}</div>):<div className="agent-empty">Try: “Open the Customers page” or “Show pending installation jobs”.</div>}</div>
   {agent.error&&<div className="agent-error">{agent.error}</div>}
   {agent.confirmation&&<div className="agent-confirm"><b>Confirmation required</b><p>{agent.confirmation.message}</p><div><button onClick={()=>agent.approve(false)} className="secondary">Cancel</button><button onClick={()=>agent.approve(true)} className="primary"><Check size={15}/> Approve</button></div></div>}
  </div><div className="agent-input"><textarea aria-label="Agent instruction" value={text} onChange={e=>setText(e.target.value)} placeholder="Tell SolarDesk what to do..." onKeyDown={e=>{  if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();submit()}}}/><div><button className={`mic ${recording?'recording':''}`} aria-label="Use microphone" onClick={mic}><Mic size={16}/></button><button className="stop" aria-label="Stop agent" onClick={agent.stop}><Square size={14}/></button><button className="send" aria-label="Send instruction" onClick={submit}><Send size={16}/></button></div></div></>} </div></>
}
