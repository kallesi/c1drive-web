const $ = s => document.querySelector(s)
const all = s => Array.from(document.querySelectorAll(s))
const menu = $('#menu')
function toggle(open) {
  $('#nav').classList.toggle('open',open)
  menu.setAttribute('aria-expanded',open)
}
menu.onclick = () => toggle(menu.getAttribute('aria-expanded') !== 'true')
document.addEventListener('click', e => {
  if (!menu.contains(e.target)) toggle(false)
  if (!$('#lang').contains(e.target)) $('#lang').open = false
})
document.addEventListener('keydown', e => {
  if(e.key==='Escape'){ toggle(false); $('#lang').open=false }
})
all('#lang a').forEach(link => link.onclick = () => {
  link.hash = location.hash
})
function choose(group, selected){
  all(group).forEach(button => button.setAttribute('aria-pressed',button===selected))
}
const previewURL=(file,animated=false)=>
  'assets/'+file+(animated?'.gif':'.webp')+'?v='+document.documentElement.dataset.release
// Draw the bundled preview immediately. Only replace it after the newer
// GitHub image decodes, and only if the visitor still has this view open.
const snapshot=JSON.parse($('#media').textContent)
const repository='https://raw.githubusercontent.com/kallesi/c1drive/'
const previews=all('.shot,.obdScreen img')
const updates=new Map()
function present(img,local){
  img.dataset.local=local
  img.src=local
  const next=updates.get(local.split('?')[0].split('/').pop())
  if(!next)return
  const probe=new Image()
  probe.src=next
  probe.decode().then(()=>{
    if(img.dataset.local===local)img.src=next
  }).catch(()=>{})
}
async function refreshMedia(){
  try{
    const response=await fetch(repository+'demo-media/demo.json',{cache:'no-cache',credentials:'omit',referrerPolicy:'no-referrer'})
    if(!response.ok)return
    const {revision,files}=await response.json()
    if(!/^[a-f0-9]{40}$/.test(revision)||!files)return
    for(const [local,[file,hash]] of Object.entries(snapshot)){
      if(/^[a-f0-9]{64}$/.test(files[file]) && files[file]!==hash)
        updates.set(local,repository+revision+'/docs/screenshots/'+file)
    }
    if(updates.size)previews.forEach(img=>present(img,img.dataset.local||img.getAttribute('src')))
  }catch{ /* Local previews remain available offline. */ }
}
previews.forEach(img=>img.addEventListener('error',()=>{
  if(img.dataset.local && img.getAttribute('src')!==img.dataset.local)img.src=img.dataset.local
}))
refreshMedia()
function show(){
  const tab=$('.tab[aria-pressed=true]')
  const paint=$('.paint[aria-pressed=true]')
  const layout=tab.dataset.file
  $('.stage').style.setProperty('--finish',paint.style.getPropertyValue('--swatch'))
  const animated=tab.classList.contains('animation')
  all('.animation').forEach(button=>{
    button.querySelector('span').textContent=button===tab?'■':'▶︎'
    button.setAttribute('aria-label',button===tab?button.dataset.stop:button.lastChild.textContent.trim())
  })
  let file=layout
  if(paint!==$('.paint')){
    file=layout==='wide'?paint.dataset.file:'dark-'+paint.dataset.file
  }
  $('#current').textContent=paint.title
  choose('.swatch',all('.swatch').find(s=>s.dataset.file===paint.dataset.file))
  all('.shot').forEach(img=>{
    present(img,previewURL(file,animated))
    img.alt='Citroën C1 · '+tab.textContent+' · '+$('#current').textContent
  })
}
all('.paint').forEach(p=>p.onclick=()=>{
  choose('.paint',p)
  if(!$('.tab[data-file=wide][aria-pressed=true]')) choose('.tab',$('.tab[data-file=native-home]'))
  show()
})
all('.tab').forEach(t=>t.onclick=()=>{
  const stop=t.classList.contains('animation') && t.getAttribute('aria-pressed')==='true'
  const selection=stop?$('.tab[data-file='+(t.dataset.file==='drive'?'native-home':'light')+']'):t
  choose('.tab',selection)
  if(!['native-home','wide'].includes(selection.dataset.file)) choose('.paint',$('.paint'))
  show()
})
const modal=$('dialog')
function expandPreview(source){
  const img=modal.querySelector('img')
  present(img,source.dataset.local||source.getAttribute('src'))
  img.alt=source.alt
  modal.showModal()
}
all('.display,.monitor,.zoom').forEach(b=>b.onclick=()=>expandPreview($('.monitor img')))
all('.obdScreen,.obdZoom').forEach(b=>b.onclick=()=>expandPreview($('.obdScreen img')))
all('.obdTabs button').forEach(b=>b.onclick=()=>{
  choose('.obdTabs button',b)
  const screen=$('.obdScreen img')
  present(screen,previewURL(b.dataset.screen))
  screen.alt=b.textContent
  $('.obdHelp').textContent=b.dataset.help
})
modal.onclick=e=>{ if(e.target===modal || e.target.closest('button')) modal.close() }
const form=$('form')
$('.bundleLink').onclick=()=>{ $('#website').checked=true }
function enquiryBody(){
  return all('form label').filter(label=>!label.querySelector('input[type=checkbox]:not(:checked)')).map(label=>[label.firstChild.textContent,label.querySelector('input,textarea,select').value.trim()])
    .filter(([,v])=>v).map(([k,v])=>k+' — '+v).join('\r\n')
}
form.onsubmit=e=>{
  e.preventDefault()
  const body=enquiryBody()
  location.href=$('#mail').href+'?subject='+encodeURIComponent(form.dataset.subject)+'&body='+encodeURIComponent(body)
}
$('#copy').onclick=async function(){
  try{
    await navigator.clipboard.writeText($('#mail').textContent)
    const icon=this.innerHTML
    this.disabled=true
    this.textContent=this.dataset.done
    setTimeout(()=>{this.innerHTML=icon;this.disabled=false},2000)
  }catch{
    const r=document.createRange()
    r.selectNodeContents($('#mail'))
    getSelection().removeAllRanges()
    getSelection().addRange(r)
  }
}

all('.swatch').forEach((el,i)=>el.onclick=()=>all('.paint')[i].click())
all('.offer').forEach(link=>link.onclick=()=>{
  form.elements.service.selectedIndex=Number(link.dataset.option)
})

const numbers=all('.inputs input')
const currency=new Intl.NumberFormat({en:'en-IE',fi:'fi-FI',nl:'nl-NL'}[document.documentElement.lang],{
  style:'currency',currency:'EUR',maximumFractionDigits:0
})
function calculate(){
  const valid=numbers.every(el=>el.validity.valid)
  const [cars,price,cost]=numbers.map(el=>el.valueAsNumber)
  const delta=price-cost
  const euros=n=>valid?currency.format(n):'—'
  $('output').textContent=euros(cars*delta)
  $('.each strong').textContent=euros(delta)
  $('.summary').classList.toggle('loss',valid && delta<0 && cars>0)
  const values=[cars*price,cars*cost]
  const scale=Math.max(...values,1)
  all('.bars .track div').forEach((bar,i)=>{
    bar.style.width=valid?(100*values[i]/scale)+'%':'0%'
    all('.bars b')[i].textContent=euros(values[i])
  })
}
numbers.forEach(input=>input.oninput=calculate)
$('#reset').onclick=()=>{
  numbers.forEach(n=>n.value=n.defaultValue)
  calculate()
}
calculate()
