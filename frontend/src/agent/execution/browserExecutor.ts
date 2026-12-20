import type { ActionDecision } from '../types'
import { resolveElement } from './elementResolver'

const nativeInputValueSetter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value')?.set
const nativeTextAreaSetter = Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype,'value')?.set

function setReactValue(el: HTMLInputElement|HTMLTextAreaElement|HTMLSelectElement, value:string) {
  el.focus()
  if (el instanceof HTMLSelectElement) {
    el.value = value
    el.dispatchEvent(new Event('change',{bubbles:true}))
    return
  }
  const setter = el instanceof HTMLTextAreaElement ? nativeTextAreaSetter : nativeInputValueSetter
  setter?.call(el,value)
  el.dispatchEvent(new Event('input',{bubbles:true}))
  el.dispatchEvent(new Event('change',{bubbles:true}))
}

export async function executeAction(decision: ActionDecision): Promise<{ok:boolean;error?:string}> {
  if (decision.action === 'navigate') {
    const route = decision.value
    if (!route || (!route.startsWith('/') && route !== '/')) return {ok:false,error:'Only internal navigation is allowed'}
    history.pushState({},'',route); window.dispatchEvent(new PopStateEvent('popstate'))
    await new Promise(r=>setTimeout(r,250)); return {ok:true}
  }
  if (decision.action === 'wait') { await new Promise(r=>setTimeout(r,Math.min(Number(decision.value)||700,3000))); return {ok:true} }
  if (decision.action === 'scroll') { window.scrollBy({top:decision.value==='up'?-500:500,behavior:'smooth'}); await new Promise(r=>setTimeout(r,300)); return {ok:true} }
  if (!decision.target_id) return decision.action==='highlight' ? {ok:true} : {ok:false,error:'No target_id supplied'}
  const el = resolveElement(decision.target_id)
  if (!el) return {ok:false,error:'Stale or missing target'}
  if ((el as HTMLButtonElement).disabled) return {ok:false,error:'Target is disabled'}
  el.scrollIntoView({behavior:'smooth',block:'center',inline:'center'})
  await new Promise(r=>setTimeout(r,180))
  el.classList.add('agent-element-highlight')
  await new Promise(r=>setTimeout(r,180))
  try {
    switch(decision.action) {
      case 'click': (el as HTMLElement).click(); break
      case 'type': if (el instanceof HTMLInputElement || el instanceof HTMLTextAreaElement) setReactValue(el,decision.value||''); break
      case 'clear': if (el instanceof HTMLInputElement || el instanceof HTMLTextAreaElement) setReactValue(el,''); break
      case 'select': if (el instanceof HTMLSelectElement) setReactValue(el,decision.value||''); else return {ok:false,error:'Target is not a dropdown'}; break
      case 'check': if (el instanceof HTMLInputElement) { el.checked=true; el.dispatchEvent(new Event('change',{bubbles:true})) }; break
      case 'uncheck': if (el instanceof HTMLInputElement) { el.checked=false; el.dispatchEvent(new Event('change',{bubbles:true})) }; break
      case 'focus': (el as HTMLElement).focus(); break
      case 'key': el.dispatchEvent(new KeyboardEvent('keydown',{key:decision.value||'Enter',bubbles:true})); el.dispatchEvent(new KeyboardEvent('keyup',{key:decision.value||'Enter',bubbles:true})); break
      case 'highlight': break
      default: return {ok:false,error:'Unsupported action'}
    }
  } finally { setTimeout(()=>el.classList.remove('agent-element-highlight'),900) }
  await new Promise(r=>setTimeout(r,120)); return {ok:true}
}
