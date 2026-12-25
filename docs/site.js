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
function show(){
  const tab=$('.tab[aria-pressed=true]')
  const paint=$('.paint[aria-pressed=true]')
  const wide=tab.dataset.file==='wide'
  const file=wide?paint.dataset.file:tab.dataset.file
  $('#current').textContent=wide?paint.title:$('.paint').title
  all('.paint').forEach(p=>p.classList.toggle('inactive',!wide))
  all('.shot').forEach(img=>{
    img.src='assets/'+file+'.webp'
    img.alt='Citroën C1 · '+tab.textContent+' · '+$('#current').textContent
  })
}
all('.paint').forEach(p=>p.onclick=()=>{
  choose('.paint',p)
  choose('.tab',$('.tab'))
  show()
})
all('.tab').forEach(t=>t.onclick=()=>{
  choose('.tab',t)
  if(t.dataset.file!=='wide') choose('.paint',$('.paint'))
  show()
})
const modal=$('dialog')
all('.display,.monitor,.zoom').forEach(b=>b.onclick=()=>modal.showModal())
modal.onclick=e=>{ if(e.target===modal || e.target.closest('button')) modal.close() }
const form=$('form')
form.onsubmit=e=>{
  e.preventDefault()
  const body=all('form label').map(label=>[label.textContent,label.querySelector('input,textarea').value.trim()])
    .filter(([,v])=>v).map(([k,v])=>k+' — '+v).join('\r\n')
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
