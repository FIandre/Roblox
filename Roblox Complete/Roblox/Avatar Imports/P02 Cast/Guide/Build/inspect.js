(() => {
  const select = s => document.querySelector(s)
  const dlg = select('#viewer')
  const item = select('#item')
  const entries = Array.from(document.querySelectorAll('main article'))
  const printButton = select('#print')
  printButton.hidden = false
  printButton.addEventListener('click', () => window.print())
  if (!dlg.showModal) return
  let index = 0
  function inspect(n) {
    index = (n + entries.length) % entries.length
    const card = entries[index].cloneNode(true)
    card.removeAttribute('id')
    const photo = card.querySelector('.photo')
    const img = photo.querySelector('img')
    const primary = img.getAttribute('src')
    const title = img.alt.split(' — ')[0]
    photo.removeAttribute('href')
    photo.removeAttribute('aria-label')
    if (card.dataset.shots) {
      const strip = document.createElement('div')
      strip.className = 'strip'
      strip.setAttribute('role', 'group')
      strip.setAttribute('aria-label', 'Preview angle')
      const labels = ['Source', 'Studio', 'Rear', 'Side']
      const pictures = [primary, ...card.dataset.shots.split(' ').map(s => 'Previews/' + s + '.jpg')]
      pictures.forEach((src, pos) => {
        const tab = document.createElement('button')
        tab.type = 'button'
        tab.textContent = labels[pos]
        tab.setAttribute('aria-pressed', String(pos === 0))
        tab.addEventListener('click', () => {
          for (const b of strip.children) b.setAttribute('aria-pressed', String(b === tab))
          photo.classList.toggle('studio', pos !== 0)
          img.src = src
          img.alt = title + ' — ' + labels[pos]
        })
        strip.append(tab)
      })
      card.querySelector('.copy').prepend(strip)
    }
    if (card.classList.contains('part')) card.querySelector('h3').textContent = title
    item.replaceChildren(card)
    select('#counter').textContent = (index + 1) + ' / ' + entries.length
    dlg.setAttribute('aria-label', title)
    if (!dlg.open) dlg.showModal()
    dlg.scrollTop = 0
  }
  entries.forEach((card, n) => card.querySelector('.photo').addEventListener('click', event => {
    if (event.metaKey || event.shiftKey || event.ctrlKey || event.altKey) return
    event.preventDefault()
    inspect(n)
  }))
  select('#close').addEventListener('click', () => dlg.close())
  select('#prev').addEventListener('click', () => inspect(index - 1))
  select('#next').addEventListener('click', () => inspect(index + 1))
  dlg.addEventListener('keydown', event => {
    if (event.altKey || event.metaKey || event.ctrlKey) return
    if (event.key === 'ArrowRight') inspect(index + 1)
    if (event.key === 'ArrowLeft') inspect(index - 1)
  })
  dlg.addEventListener('click', event => {
    if (event.target !== dlg) return
    const box = dlg.getBoundingClientRect()
    if (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom) dlg.close()
  })
})()
