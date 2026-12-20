export function resolveElement(id: string): HTMLElement|null {
  const el = Array.from(document.querySelectorAll<HTMLElement>('[data-agent-observation-id]')).find(x => x.dataset.agentObservationId === id)
  return el && !el.closest('[data-agent-overlay]') ? el : null
}
