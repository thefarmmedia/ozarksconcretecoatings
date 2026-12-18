(() => {
  function node(tag, text, parent) {
    const el = document.createElement(tag)
    if (text) el.textContent = text
    parent.append(el)
    return el
  }
  for (const form of document.querySelectorAll('.occ-find')) {
    const rows = JSON.parse(form.querySelector('script').textContent)
    const cards = form.nextElementSibling
    const controls = node('div', '', form)
    controls.style.cssText = 'display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,175px),1fr));gap:10px;margin:18px 0'
    const search = node('input','',controls)
    search.placeholder = 'Search projects'
    search.type = 'search'
    search.setAttribute('aria-label',search.placeholder)
    const filters = ['Finish','City','State','Project type','Service','Category'].map((label,i)=>{
      const select = node('select','',controls)
      select.setAttribute('aria-label',label)
      select.add(new Option(label,''))
      for (const v of [...new Set(rows.map(r=>r[i+3]))].sort()) select.add(new Option(v,v))
      return select
    })
    for(const control of controls.children) control.style.cssText='width:100%;font:inherit;padding:11px;background:white;color:#191919;border:1px solid #888;border-radius:5px'
    const status = node('p','',form)
    status.setAttribute('aria-live','polite')
    const nav = node('div','',form.parentElement)
    let page=0
    function render(){
      const results = rows.filter(r=>filters.every((f,i)=>!f.value || r[3+i]===f.value) && r.join(' ').toLowerCase().includes(search.value.trim().toLowerCase()))
      status.textContent = results.length+(results.length===1?' project':' projects')+(results.length?' · Page '+(page+1)+' of '+Math.ceil(results.length/12):'')
      cards.replaceChildren()
      for(const [slug,title,[src,alt]] of results.slice(page*12,page*12+12)){
        const link=node('a','',cards)
        link.href='/project-'+slug+'.html'
        const img=node('img','',link)
        img.loading='lazy'
        img.alt=alt
        img.src='/'+src
        if(src.startsWith('project-images/occ-')) img.srcset='/'+src.replace('.webp','-small.webp')+' 560w, /'+src+' 1280w'
        img.sizes='(max-width:640px) 94vw, 400px'
        node('span',title+' →',link)
      }
      nav.replaceChildren()
      for(const [name,delta] of [['Previous',-1],['Next',1]]){
        if(page+delta<0 || (page+delta)*12>=results.length) continue
        const button=node('button',name,nav)
        button.className='btn btn-red'
        button.onclick=()=>{page+=delta;render();status.scrollIntoView()}
      }
    }
    controls.oninput=()=>{page=0;render()}
    render()
  }
  const photos=[...document.querySelectorAll('.occ-story .occ-feature img,.occ-story figure img')]
  if(!photos.length)return
  const dialog=node('dialog','',document.body)
  dialog.style.cssText='margin:auto;padding:10px;background:#121212;color:white;max-width:98vw;border:0;text-align:center'
  const full=node('img','',dialog)
  full.style.cssText='max-width:90vw;max-height:75vh;object-fit:contain;margin:auto;display:block'
  let index=0
  function show(i){
    index=(i+photos.length)%photos.length
    full.src=photos[index].src
    full.alt=photos[index].alt
    if(!dialog.open)dialog.showModal()
  }
  for(const [label,fn] of [['Previous',()=>show(index-1)],['Close',()=>dialog.close()],['Next',()=>show(index+1)]]){
    const btn=node('button',label,dialog)
    btn.style.cssText='padding:12px;background:white;color:black;margin:4px'
    btn.onclick=fn
  }
  dialog.onkeydown=e=>{if(e.key==='ArrowRight')show(index+1);if(e.key==='ArrowLeft')show(index-1)}
  photos.forEach((img,i)=>{
    img.tabIndex=0
    img.style.cursor='zoom-in'
    img.setAttribute('role','button')
    img.onclick=()=>show(i)
    img.onkeydown=e=>{if(['Enter',' '].includes(e.key)){e.preventDefault();show(i)}}
  })
})()
