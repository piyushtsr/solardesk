import type { AgentMessage } from '../types'

export class AgentClient {
  private ws: WebSocket|null=null
  private url: string
  private onMessage: (m:AgentMessage)=>void
  constructor(url?: string, onMessage:(m:AgentMessage)=>void=()=>{}) {
    this.url=url || import.meta.env.VITE_AGENT_WS_URL || (location.protocol==='https:'?'wss':'ws')+'://'+location.host.replace(':5173',':8000')+'/api/agent/session'
    this.onMessage=onMessage
  }
  connect() { this.ws=new WebSocket(this.url); this.ws.onmessage=e=>{try{this.onMessage(JSON.parse(e.data))}catch{}}; this.ws.onclose=()=>this.onMessage({type:'connection',connected:false}); this.ws.onopen=()=>this.onMessage({type:'connection',connected:true}) }
  send(message:AgentMessage){if(this.ws?.readyState===WebSocket.OPEN)this.ws.send(JSON.stringify(message))}
  close(){if(this.ws){this.ws.onclose=null;this.ws.close()}this.ws=null}
}
