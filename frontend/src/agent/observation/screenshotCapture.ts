export function captureViewportDescriptor() {
  return {
    width: window.innerWidth,
    height: window.innerHeight,
    route: window.location.pathname,
    capturedAt: new Date().toISOString()
  }
}
