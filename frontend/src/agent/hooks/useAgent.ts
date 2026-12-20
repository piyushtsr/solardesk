import { useEffect, useRef, useState } from 'react'
import { AgentClient } from '../transport/agentClient'
import { observeDom } from '../observation/domObserver'
import { executeAction } from '../execution/browserExecutor'
import type { ActionDecision, AgentMessage } from '../types'

export function useAgent(){
 const [connected,setConnected]=useState(false), [status,setStatus]=useState('idle'), [activities,setActivities]=useState<string[]>([])
 const [confirmation,setConfirmation]=useState<{id:string;message:string;decision:ActionDecision}|null>(null)
 const [error,setError]=useState(''), [minimized,setMinimized]=useState(false)
 const clientRef=useRef<AgentClient|null>(null); const running=useRef(false)
 const add=(m:string)=>setActivities(a=>[...a.slice(-49),m])
 useEffect(()=>{const c=new AgentClient('',m=>onMessage(m)); clientRef.current=c; c.connect(); return()=>c.close()},[])
 const onMessage=(m:AgentMessage)=>{if(m.type==='connection'){setConnected(!!m.connected);if(!m.connected)setError('Agent disconnected')}else if(m.type==='activity'){add(m.message)}else if(m.type==='error'){setError(m.message);add(m.message)}else if(m.type==='session'){setStatus(m.status)}else if(m.type==='confirmation'){setStatus('waiting_confirmation');setConfirmation({id:m.id,message:m.message,decision:m.decision});add(m.message)}else if(m.type==='action'){void runAction(m.decision)}else if(m.type==='status'){setStatus(m.status);add(m.message);if(['completed','failed','stopped','waiting_user'].includes(m.status))running.current=false}}
 const runAction=async(decision:ActionDecision)=>{if(!running.current)return;add(decision.description||`Perform ${decision.action}`);const result=await executeAction(decision);if(!result.ok){setError(result.error||'Action failed');return}add('Action executed; observing result');setTimeout(()=>clientRef.current?.send({type:'observation',observation:observeDom()}),350)}
 const submit=(instruction:string)=>{if(!connected){setError('Agent disconnected');return}if(!instruction.trim())return;setError('');setActivities([]);setStatus('running');running.current=true;clientRef.current?.send({type:'task',instruction,observation:observeDom()})}
 const stop=()=>{running.current=false;clientRef.current?.send({type:'cancel'});setStatus('stopped');setConfirmation(null);add('Execution stopped')}
 const approve=(approved:boolean)=>{
  if(!confirmation)return
  running.current=approved
  clientRef.current?.send({type:'confirm_reply',approved})
  setConfirmation(null)
  if(approved){
   setStatus('running'); add('Confirmed; continuing')
   setTimeout(()=>clientRef.current?.send({type:'observation',observation:observeDom()}),100)
  }else{
   setStatus('waiting_user'); add('Confirmation declined')
  }
 }
 return {connected,status,activities,error,confirmation,minimized,setMinimized,submit,stop,approve}
}
