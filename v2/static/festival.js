const strip = document.querySelector('[data-start]')
const digits = strip.querySelectorAll('[data-time]')
const pad = n => String(n).padStart(2,'0')
function tick() {
  const mins = Math.max(0, Math.ceil((Date.parse(strip.dataset.start)-Date.now())/60000))
  const parts = [Math.floor(mins/1440), Math.floor(mins/60)%24, mins%60]
  digits.forEach((digit,i) => digit.textContent = pad(parts[i]))
}
tick()
setInterval(tick, 10000)

const tabs = document.querySelectorAll('[data-stage]')
const stages = ['dunas','oasis']
tabs.forEach((tab,i) => tab.addEventListener('click', () => {
  tabs.forEach((button,j) => {
    document.getElementById(stages[j]).hidden = i !== j
    button.setAttribute('aria-pressed', String(i === j))
    button.classList.toggle('btn-primary', i === j)
    button.classList.toggle('btn-neutral', i !== j)
  })
  document.querySelector('#buy').href = '/ingressos?palco='+stages[i]
  document.querySelector('#map-link').href = '/mapa?palco='+stages[i]
  document.querySelector('#stage-actions').classList.toggle('md:justify-start',i===0)
}))
const slides = document.querySelectorAll('[data-slide]')
let index = 0
document.querySelectorAll('[data-step]').forEach(button => button.addEventListener('click', () => {
  index = (index + Number(button.dataset.step) + slides.length) % slides.length
  slides.forEach((slide,i) => slide.hidden = i !== index)
  document.querySelector('#slide-index').textContent = pad(index+1)+' / '+pad(slides.length)
}))

document.querySelectorAll("header details a").forEach(link => {
  link.addEventListener("click", () => link.closest("details").removeAttribute("open"))
})
