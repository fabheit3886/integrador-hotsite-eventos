const areas = document.querySelectorAll('[data-area]')
function destacar(codigo) {
  for (const area of areas) {
    area.classList.toggle('destacado', area.dataset.area === codigo)
  }
}
for (const area of areas) {
  for (const event of ['focus','pointerenter']) {
    area.addEventListener(event, () => destacar(area.dataset.area))
  }
  for (const event of ['blur','pointerleave']) {
    area.addEventListener(event, () => destacar(document.activeElement?.dataset.area))
  }
}
document.querySelector('#planta').addEventListener('click', () => {
  document.querySelector('#referencia').showModal()
})
