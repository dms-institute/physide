for (const viewer of document.querySelectorAll('.viewer')) {
  const model = viewer.querySelector('model-viewer')
  const button = viewer.querySelector('button')
  const label = button.querySelector('span')
  model.addEventListener('error', () => {
    button.disabled = false
    label.textContent = '3D unavailable. Retry'
  })
  button.addEventListener('click', async () => {
    label.textContent = 'Loading 3D model…'
    await customElements.whenDefined('model-viewer')
    const reveal = () => {
      model.inert = false
      if (button === document.activeElement) model.focus({ preventScroll: true })
      button.hidden = true
    }
    if (model.loaded) reveal()
    else model.addEventListener('load', reveal, { once: true })
    button.disabled = true
    model.dismissPoster()
  })
}
