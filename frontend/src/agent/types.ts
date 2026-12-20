export type AgentAction = 'click'|'type'|'clear'|'select'|'check'|'uncheck'|'scroll'|'focus'|'key'|'navigate'|'wait'|'highlight'|'complete'|'ask'|'confirm'|'fail'
export interface ActionDecision { action: AgentAction; target_id?: string|null; value?: string|null; description?: string; requires_confirmation?: boolean }
export interface ObservationElement { id:string; tag:string; role?:string|null; name:string; text:string; value?:string|null; rect:{x:number;y:number;width:number;height:number}; disabled:boolean; hidden:boolean; options:string[] }
export interface Observation { route:string; title:string; page_text:string; viewport:{width:number;height:number}; elements:ObservationElement[]; validation_errors:string[]; loading:boolean }
export type AgentMessage = {type:string;[key:string]:any}
