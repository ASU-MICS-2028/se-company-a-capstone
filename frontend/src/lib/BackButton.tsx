import './nav.css'

/**
 * Back to the page before, inside the app. The iPhone and Android shells have no browser back button, so every page
 * but the start page carries this one. When the page was opened straight from a link (a text, a bookmark), there is
 * no page before it in the app, so it goes to `fallback` instead of leaving the app.
 */
export function BackButton({ fallback = '/', light = false }: { fallback?: string; light?: boolean }) {
  const goBack = () => {
    // BrowserRouter keeps its place in history.state.idx: 0 is the first page opened in this tab.
    const idx = (window.history.state as { idx?: number } | null)?.idx ?? 0
    if (idx > 0) window.history.back()
    else window.location.assign(fallback)
  }
  return (
    <button type="button" className={light ? 'back back--light' : 'back'} onClick={goBack}>
      <svg width="18" height="18" viewBox="0 0 18 18" fill="none" aria-hidden="true">
        <path d="M11.25 4.5 6.75 9l4.5 4.5" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
      Back
    </button>
  )
}
