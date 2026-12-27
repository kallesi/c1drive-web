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
const previews=all('.shot,.obdScreen img,.packageImage img,dialog img')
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
    if(updates.size)previews.filter(img=>img.hasAttribute("src")).forEach(img=>present(img,img.dataset.local||img.getAttribute('src')))
  }catch{ /* Local previews remain available offline. */ }
}
previews.forEach(img=>img.addEventListener('error',()=>{
  if(img.dataset.local && img.getAttribute('src')!==img.dataset.local)img.src=img.dataset.local
}))
refreshMedia()
const factory=$('.factory')
function compare(stock){
  factory.hidden=!stock
  document.querySelector(".lighting").hidden=stock
  $('.display .shot').hidden=stock
  $('.quick').hidden=stock
  $('.stockNote').hidden=!stock
  choose('.compare button',stock?$('#stock'):$('#custom'))
}
$('#stock').onclick=()=>compare(true)
$('#custom').onclick=()=>compare(false)
const heroDrive=$('#heroDrive')
heroDrive.onclick=()=>$('.animation[data-file="drive"]').click()
all('[data-scene]').forEach(button=>button.onclick=()=>$('.tab[data-file="'+button.dataset.scene+'"]').click())
function show(){
  compare(false)
  const tab=$('.tab[aria-pressed=true]')
  const paint=$('.paint[aria-pressed=true]')
  const layout=tab.dataset.file
  choose('[data-scene]',$('[data-scene="'+layout+'"]'))
  $('.hero').classList.toggle('night',layout==='native-home')
  $('.stage').style.setProperty('--finish',paint.style.getPropertyValue('--swatch'))
  const animated=tab.classList.contains('animation')
  const driving=layout==='drive'
  heroDrive.setAttribute('aria-pressed',driving)
  heroDrive.querySelector('span').textContent=driving?heroDrive.dataset.stop:heroDrive.dataset.start
  heroDrive.setAttribute('aria-label',heroDrive.querySelector('span').textContent)
  $('.hero').style.setProperty('--finish',paint.style.getPropertyValue('--swatch'))
  all('.animation').forEach(button=>{
    button.setAttribute('aria-label',button===tab?button.dataset.stop:button.lastChild.textContent.trim())
  })
  let file=layout
  if(paint!==$('.paint')){
    file=(layout==='wide'?'':layout==='light'?'light-':'dark-')+paint.dataset.file
  }
  $('#current').textContent=paint.title
  choose('.swatch',all('.swatch').find(s=>s.dataset.file===paint.dataset.file))
  all('.shot').forEach(img=>{
    present(img,previewURL(file,animated))
    img.alt='C1Drive · '+tab.textContent+' · '+$('#current').textContent
  })
}
all('.paint').forEach(p=>p.onclick=()=>{
  choose('.paint',p)
  if(!['light','wide','native-home'].includes($('.tab[aria-pressed=true]').dataset.file)) choose('.tab',$('.tab[data-file=light]'))
  show()
})
all('.tab').forEach(t=>t.onclick=()=>{
  const stop=t.classList.contains('animation') && t.getAttribute('aria-pressed')==='true'
  const selection=stop?$('.tab[data-file=light]'):t
  choose('.tab',selection)
  if(!['light','native-home','wide'].includes(selection.dataset.file)) choose('.paint',$('.paint'))
  show()
})
const modal=$('dialog')
const viewer=$('dialog img')
const caption=$('#viewerCaption')
const descriptions=JSON.parse(caption.dataset.captions)
let slides=[],position=0,swipeDirection=-1
function slide(step){
  position=(position+step+slides.length)%slides.length
  const {name,url,description}=slides[position]
  caption.textContent=description||''
  caption.hidden=!description
  present(viewer,url)
  viewer.alt=name
  $('.viewerHead strong').textContent=name
  all('.ticks i').forEach((tick,i)=>tick.classList.toggle('active',i===position))
}
function expandPreview(source){
  // The gallery is independent so exploring never changes the dealer's configuration.
  const dashboard=source.matches('.shot')
  swipeDirection=dashboard?1:-1
  const controls=dashboard?all('.tab'):source.closest('.obdScreen')?all('.obdTabs button'):[]
  const paint=$('.paint[aria-pressed=true]')
  slides=controls.map((button,index)=>{
    const file=button.dataset.screen||button.dataset.file
    const painted=dashboard && ['light','native-home','wide'].includes(file)
    const name=button.textContent.trim()+(painted?' · '+paint.title:'')
    const asset=painted && paint!==$('.paint')?
      ({light:'light-','native-home':'dark-',wide:''}[file]+paint.dataset.file):file
    return {name,description:dashboard?descriptions[index]:button.dataset.help,url:previewURL(asset,button.classList.contains('animation'))}
  })
  if(source===factory){
    const custom=$('.monitor .shot')
    slides=[{name:factory.alt,url:factory.getAttribute('src')},{name:custom.alt,url:custom.dataset.local||custom.getAttribute('src')}]
  }
  position=Math.max(0,controls.findIndex(el=>el.getAttribute('aria-pressed')==='true'))
  if(!slides.length)slides=[{name:source.alt,url:source.dataset.local||source.getAttribute('src')}]
  $('.viewerNav').hidden=slides.length<2
  $('.ticks').replaceChildren(...slides.map(()=>document.createElement('i')))
  slide(0)
  modal.showModal()
}
$('#prev').onclick=()=>slide(-1)
$('#next').onclick=()=>slide(1)
const dismiss=$('#dismiss')
dismiss.onclick=()=>modal.close()
// Some touch browsers suppress the click immediately after a horizontal swipe.
dismiss.addEventListener('touchend',event=>{
  if(event.touches.length || event.changedTouches.length!==1)return
  const {clientX,clientY}=event.changedTouches[0]
  if(document.elementFromPoint(clientX,clientY)!==dismiss)return
  event.preventDefault()
  modal.close()
},{passive:false})
modal.onkeydown=e=>{
  if(slides.length>1 && ['ArrowLeft','ArrowRight'].includes(e.key)){
    e.preventDefault()
    slide(e.key==='ArrowRight'?1:-1)
  }
}
let origin
viewer.onpointerdown=e=>{
  if(!e.isPrimary){origin=null;return}
  origin=[e.clientX,e.clientY]
  viewer.setPointerCapture(e.pointerId)
}
viewer.onpointercancel=()=>origin=null
viewer.onpointerup=e=>{
  if(!origin || slides.length<2)return
  const dx=e.clientX-origin[0],dy=e.clientY-origin[1]
  origin=null
  if(Math.abs(dx)>Math.max(36,Math.abs(dy)*1.5))slide(Math.sign(dx)*swipeDirection)
}
all('.display,#enlargeCabin').forEach(b=>b.onclick=()=>expandPreview(factory.hidden?$('.monitor img'):factory))
all('.monitor,.zoom').forEach(b=>b.onclick=()=>expandPreview($('.monitor img')))
all('.obdScreen,.obdZoom').forEach(b=>b.onclick=()=>expandPreview($('.obdScreen img')))
all('.obdTabs button').forEach(b=>b.onclick=()=>{
  choose('.obdTabs button',b)
  const screen=$('.obdScreen img')
  present(screen,previewURL(b.dataset.screen))
  screen.alt=b.textContent
  $('.obdHelp').textContent=b.dataset.help
})
modal.onclick=e=>{ if(e.target===modal) modal.close() }
const form=$('form')
$('.bundleLink').onclick=()=>{ $('#website').checked=true }
function enquiryBody(){
  const fields=all('form label').filter(label=>!label.querySelector('input[type=checkbox]:not(:checked)')).map(label=>[label.firstChild.textContent,label.querySelector('input,textarea,select').value.trim()])
    .filter(([,v])=>v)
  const summary=$('.quoteSummary')
  if(!summary.hidden)fields.push([summary.dataset.selection,summary.textContent])
  return fields.map(([k,v])=>k+' — '+v).join('\r\n')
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

const numbers=all('.inputs input[type=number]')
const extras=all('.extras input')
const perCar=new Intl.NumberFormat({en:'en-IE',fi:'fi-FI',nl:'nl-NL'}[document.documentElement.lang],{
  style:'currency',currency:'EUR',minimumFractionDigits:2
})
const currency=new Intl.NumberFormat({en:'en-IE',fi:'fi-FI',nl:'nl-NL'}[document.documentElement.lang],{
  style:'currency',currency:'EUR',maximumFractionDigits:0
})
const scenarios=all('[data-uplift]')
scenarios.forEach(button=>button.onclick=()=>{
  numbers[1].value=button.dataset.uplift
  calculate()
})
function calculate(){
  scenarios.forEach(button=>button.setAttribute('aria-pressed',numbers[1].value===button.dataset.uplift))
  const valid=numbers.every(el=>el.validity.valid)
  const [cars,price,radio,fitting]=numbers.map(el=>el.valueAsNumber)
  const software=quote(cars,selectedIndex(extras)).total
  const cost=cars*(radio+fitting)+software
  const contribution=cars*price-cost
  const euros=n=>valid?currency.format(n):'—'
  $('output').textContent=euros(contribution)
  $('.each strong').textContent=valid?perCar.format(contribution/cars):'—'
  $('#licenceCost').textContent=euros(software)
  $('#breakEven').textContent=valid?perCar.format(Math.ceil(cost*100/cars)/100):'—'
  $('.summary').classList.toggle('loss',valid && contribution<0)
  const values=[cars*price,cost]
  const scale=Math.max(...values,1)
  all('.bars .track div').forEach((bar,i)=>{
    bar.style.width=valid?(100*values[i]/scale)+'%':'0%'
    all('.bars b')[i].textContent=euros(values[i])
  })
}
numbers.forEach(input=>input.oninput=calculate)
extras.forEach(box=>box.onchange=calculate)
$('#checkOrder').onclick=e=>{
  const invalid=numbers.find(n=>!n.validity.valid)
  if(invalid){ e.preventDefault(); invalid.reportValidity(); return }
  selectOrder(planChoices[selectedIndex(extras)],numbers[0].valueAsNumber)
}
$('#reset').onclick=()=>{
  extras.forEach(box=>box.checked=false)
  numbers.forEach(n=>n.value=n.defaultValue)
  calculate()
}
// The same price rules drive the selector, calculator and commercial enquiry.
const planChoices=[3,4,5,7]
const files=['basic','car','manual','both']
const toggles=all('.feature input')
const carCount=form.elements.cars
const service=form.elements.service
const packagePreview=$('.packageImage img')
const [modelFee,diagnosticFee]=toggles.map(toggle=>Number(toggle.value))
const includedFees=[0,modelFee,diagnosticFee,modelFee+diagnosticFee]
const selectedIndex=boxes=>Number(boxes[0].checked)+2*Number(boxes[1].checked)
function quote(cars,index){
  const base=Math.floor(cars/5)*80+(cars%5)*19
  return {base,total:base+cars*includedFees[index],saving:cars*19-base}
}
const unitLabel=$('#unitPrice')
const formattedUnit=(sum,cars)=>perCar.format(sum/cars)+' '+unitLabel.dataset.unit
function updateEnquiry(){
  const index=planChoices.indexOf(service.selectedIndex)
  const summary=$('.quoteSummary')
  summary.hidden=index<0 || !carCount.validity.valid
  summary.textContent=''
  if(summary.hidden)return
  const cars=carCount.valueAsNumber
  const {total}=quote(cars,index)
  summary.textContent=summary.dataset.label+' · '+currency.format(total)+' · '+formattedUnit(total,cars)
}
function selectOrder(option,cars){
  service.selectedIndex=option
  if(cars)carCount.value=cars
  updateEnquiry()
}
carCount.oninput=service.onchange=updateEnquiry
all('[data-option]').forEach(link=>link.onclick=()=>selectOrder(Number(link.dataset.option),link.dataset.count))
$('.tools .small').onclick=()=>selectOrder(0,1)
$('.packageImage').onclick=()=>expandPreview(packagePreview)
const stockCar=$('#stockCar')
const enquiryCar=form.elements.field1
stockCar.oninput=()=>enquiryCar.value=stockCar.value
enquiryCar.oninput=()=>stockCar.value=enquiryCar.value
let batch=1
function configure(){
  const index=selectedIndex(toggles)
  const {base,total,saving}=quote(batch,index)
  const name=service.options[planChoices[index]].textContent
  $('#baseFee').textContent=currency.format(base)
  $('#packageName').textContent=name
  $('#packagePrice').textContent=currency.format(total)
  unitLabel.textContent=formattedUnit(total,batch)+(saving?' · '+unitLabel.dataset.saving:'')
  toggles.forEach(box=>box.closest('label').querySelector('strong').textContent='+'+currency.format(batch*Number(box.value)))
  present(packagePreview,previewURL('package-'+files[index]))
  packagePreview.alt=name
  all('[data-tip]').forEach((tip,i)=>tip.hidden=i!==index)
  $('#artwork').hidden=!toggles[0].checked
  selectOrder(planChoices[index],batch)
  numbers[0].value=batch
  extras.forEach((box,i)=>box.checked=toggles[i].checked)
  calculate()
}
all('.batch button').forEach(button=>button.onclick=()=>{
  choose('.batch button',button)
  batch=Number(button.dataset.cars)
  configure()
})
toggles.forEach(box=>box.onchange=configure)
$('#requestPackage').onclick=()=>selectOrder(planChoices[selectedIndex(toggles)],batch)
$('.estimate').onclick=configure
configure()

all('[data-variant]').forEach(link=>link.onclick=()=>{
  toggles[0].checked=link.dataset.variant==='1'
  toggles[1].checked=false
  configure()
})
