import type { Observation, ObservationElement } from '../types'

export function accessibleName(el: HTMLElement): string {
  const aria = el.getAttribute('aria-label') || el.getAttribute('title')
  if (aria) return aria
  if (el instanceof HTMLInputElement || el instanceof HTMLTextAreaElement || el instanceof HTMLSelectElement) {
    const label = el.labels?.[0]?.textContent?.trim()
    if (label) return label
  }
  const text = (el.textContent || '').replace(/\s+/g,' ').trim()
  return text.slice(0,160)
}

export function observeDom(): Observation {
  const overlay = document.querySelector('[data-agent-overlay]')
  const elements: ObservationElement[] = []
  const selector = 'button,a,input,textarea,select,[role="button"],[role="checkbox"],[tabindex]:not([tabindex="-1"]),table,[role="dialog"]'
  document.querySelectorAll<HTMLElement>(selector).forEach((el, index) => {
    if (overlay?.contains(el)) return
    if (el instanceof HTMLInputElement && ['password','hidden'].includes(el.type)) return
    const style = getComputedStyle(el)
    const rect = el.getBoundingClientRect()
    const hidden = style.display === 'none' || style.visibility === 'hidden' || el.hasAttribute('hidden') || rect.width === 0 || rect.height === 0
    if (hidden) return
    const id = `element_${index}`
    el.dataset.agentObservationId = id
    let role = el.getAttribute('role') || undefined
    if (!role) {
      if (el instanceof HTMLButtonElement) role='button'
      else if (el instanceof HTMLAnchorElement) role='link'
      else if (el instanceof HTMLInputElement) role=el.type === 'checkbox' ? 'checkbox' : 'textbox'
      else if (el instanceof HTMLSelectElement) role='combobox'
    }
    const options = el instanceof HTMLSelectElement ? Array.from(el.options).map(o => o.text) : []
    let value: string|null = null
    if (el instanceof HTMLInputElement || el instanceof HTMLTextAreaElement || el instanceof HTMLSelectElement) value = el.value
    elements.push({id,tag:el.tagName.toLowerCase(),role,name:accessibleName(el),text:(el.textContent||'').replace(/\s+/g,' ').trim().slice(0,200),value,rect:{x:rect.x,y:rect.y,width:rect.width,height:rect.height},disabled:(el as HTMLButtonElement).disabled===true,hidden:false,options})
  })
  const validationErrors = Array.from(document.querySelectorAll('[aria-invalid="true"], .error')).map(el => (el.textContent||'').trim()).filter(Boolean)
  const loading = !!document.querySelector('[aria-busy="true"], [role="progressbar"], .loading')
  return {route:location.pathname,title:document.title||document.querySelector('h1')?.textContent?.trim()||'SolarDesk',page_text:(document.body.innerText||'').replace(/\s+/g,' ').trim().slice(0,12000),viewport:{width:innerWidth,height:innerHeight},elements,validation_errors:validationErrors,loading}
}
