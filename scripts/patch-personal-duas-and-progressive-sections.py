from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

# Add progressive hiding to evening, sleep, and wake-up pages while preserving the
# already-tested morning implementation.
article_old = """return '<article class="daily-card'+(id==='morning'&&done&&!morningProgressiveShowCompleted?' morning-progressive-hidden':'')+'" data-morning-done="'+(id==='morning'&&done?'1':'0')+'"><div class="dhikr">'"""
article_new = """return '<article class="daily-card'+(id==='morning'&&done&&!morningProgressiveShowCompleted?' morning-progressive-hidden':(['evening','sleep','wake'].includes(id)&&done&&!sectionProgressiveShowCompleted[id]?' section-progressive-hidden':''))+'" data-morning-done="'+(id==='morning'&&done?'1':'0')+'" data-section-progressive-done="'+(['evening','sleep','wake'].includes(id)&&done?'1':'0')+'"><div class="dhikr">'"""
if s.count(article_old) != 1:
    raise SystemExit("Daily card template marker missing or ambiguous; no changes applied")
s = s.replace(article_old, article_new, 1)

toggle_old = """+(id==='morning'?morningProgressiveToggleHTML():'')+cards+"""
toggle_new = """+(id==='morning'?morningProgressiveToggleHTML():(['evening','sleep','wake'].includes(id)?sectionProgressiveToggleHTML(id):''))+cards+"""
if s.count(toggle_old) != 1:
    raise SystemExit("Daily toggle insertion marker missing or ambiguous; no changes applied")
s = s.replace(toggle_old, toggle_new, 1)

helpers = r"""
/* Reversible progressive reading for evening, sleep, and wake-up only. */
let sectionProgressiveShowCompleted={evening:false,sleep:false,wake:false};
function sectionProgressiveTarget(item){
  const n=item[2];
  return n==='ثلاث مرات'?3:n==='سبع مرات'?7:n==='مائة مرة'?100:n==='عشر مرات'?10:n==='ثلاث وثلاثون مرة'?33:n==='أربع وثلاثون مرة'?34:1;
}
function sectionProgressiveCompletedCount(id){
  return (pages[id] ? pages[id][1] : []).filter((item,i)=>
    (((sectionCounts[id]||{})[i]||0)>=sectionProgressiveTarget(item))
  ).length;
}
function sectionProgressiveToggleHTML(id){
  const count=sectionProgressiveCompletedCount(id);
  if(!count)return '';
  return '<button type="button" id="sectionProgressiveToggle-'+id+'" class="section-progressive-toggle" onclick="toggleSectionCompleted(\''+id+'\')">'+(sectionProgressiveShowCompleted[id]?'إخفاء الأذكار المكتملة':'إظهار الأذكار المكتملة ('+count+')')+'</button>';
}
function updateSectionProgressiveToggle(id){
  const count=sectionProgressiveCompletedCount(id);
  let toggle=document.getElementById('sectionProgressiveToggle-'+id);
  if(!count){if(toggle)toggle.remove();return;}
  if(!toggle){
    const first=document.querySelector('.daily-card');
    if(!first)return;
    toggle=document.createElement('button');
    toggle.type='button';
    toggle.id='sectionProgressiveToggle-'+id;
    toggle.className='section-progressive-toggle';
    toggle.onclick=()=>toggleSectionCompleted(id);
    first.parentNode.insertBefore(toggle,first);
  }
  toggle.textContent=sectionProgressiveShowCompleted[id]?'إخفاء الأذكار المكتملة':'إظهار الأذكار المكتملة ('+count+')';
}
function toggleSectionCompleted(id){
  if(!['evening','sleep','wake'].includes(id))return;
  sectionProgressiveShowCompleted[id]=!sectionProgressiveShowCompleted[id];
  document.querySelectorAll('.daily-card[data-section-progressive-done="1"]').forEach(card=>{
    card.classList.toggle('section-progressive-hidden',!sectionProgressiveShowCompleted[id]);
  });
  updateSectionProgressiveToggle(id);
}
"""
inc = "function incrementDhikr(id,i,target){"
if s.count(inc) != 1:
    raise SystemExit("incrementDhikr function marker missing or ambiguous")
s = s.replace(inc, helpers + "\n" + inc, 1)
hook_old = """updateMorningProgressiveToggle();}}"""
hook_new = """updateMorningProgressiveToggle();}if(['evening','sleep','wake'].includes(id)){const card=document.getElementById('counter-'+id+'-'+i)?.closest('.daily-card');if(card&&n>=target){card.dataset.sectionProgressiveDone='1';if(!sectionProgressiveShowCompleted[id])card.classList.add('section-progressive-hidden');}updateSectionProgressiveToggle(id);}}"""
if s.count(hook_old) != 1:
    raise SystemExit("Morning increment hook marker missing or ambiguous")
s = s.replace(hook_old, hook_new, 1)
s = s.replace("</style>", ".section-progressive-hidden{display:none!important}.section-progressive-toggle{display:block;width:100%;margin:4px 0 12px;padding:10px 14px;border:1px solid #D8C39B;border-radius:12px;background:#F3EBDD;color:#315B45;font-weight:700;font-size:14px}</style>", 1)

# Personal dua list: private to this device, editable, deletable, and offline.
personal = r"""
function escapePersonalDua(value){
  return String(value).replace(/[&<>"']/g,ch=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
}
function loadPersonalDuas(){
  try{const v=JSON.parse(localStorage.getItem('dhikrPersonalDuas')||'[]');return Array.isArray(v)?v.filter(x=>typeof x==='string'):[];}catch(e){return [];}
}
let personalDuas=loadPersonalDuas();
function savePersonalDuas(){localStorage.setItem('dhikrPersonalDuas',JSON.stringify(personalDuas));}
function personalDuasHTML(){
  const cards=personalDuas.map((dua,i)=>{
    const safe=escapePersonalDua(dua);
    const js=JSON.stringify(dua).replace(/</g,'\\u003c');
    const active=favorites.includes(dua);
    return '<article class="daily-card personal-dua-card"><div class="dhikr">'+safe+'</div><div class="daily-card-actions"><span></span><button class="daily-heart '+(active?'is-favorite':'')+'" aria-label="'+(active?'إزالة من المفضلة':'إضافة للمفضلة')+'" aria-pressed="'+(active?'true':'false')+'" onclick="toggleFavorite('+escapePersonalDua(js)+',this)">'+favoriteHeartMarkup()+'</button></div><div class="personal-dua-actions"><button class="action" onclick="editPersonalDua('+i+')">تعديل</button><button class="action" onclick="deletePersonalDua('+i+')">حذف</button></div></article>';
  }).join('');
  return '<div class="daily-header"><div class="daily-title">أدعيتي الخاصة</div><div class="daily-subtitle">اكتب واحفظ أدعيتك في هذا الجهاز</div></div><div class="card personal-dua-form"><label for="personalDuaInput">اكتب الدعاء</label><textarea id="personalDuaInput" rows="4" placeholder="اكتب دعاءك هنا"></textarea><button class="daily-complete" onclick="addPersonalDua()">حفظ الدعاء</button></div>'+(cards||'<div class="muted personal-dua-empty">لم تضف أدعية بعد</div>');
}
function addPersonalDua(){
  const input=document.getElementById('personalDuaInput');
  const value=input?input.value.trim():'';
  if(!value){showFavoriteMessage('اكتب الدعاء أولًا');return;}
  personalDuas.push(value);savePersonalDuas();openPage('personalDuas');
}
function editPersonalDua(index){
  if(index<0||index>=personalDuas.length)return;
  const value=prompt('تعديل الدعاء',personalDuas[index]);
  if(value===null)return;
  if(!value.trim()){showFavoriteMessage('لا يمكن حفظ دعاء فارغ');return;}
  const old=personalDuas[index];personalDuas[index]=value.trim();
  if(old!==value.trim()){const at=favorites.indexOf(old);if(at>=0)favorites[at]=value.trim();}
  savePersonalDuas();persist();openPage('personalDuas');
}
function deletePersonalDua(index){
  if(index<0||index>=personalDuas.length)return;
  if(!confirm('هل تريد حذف هذا الدعاء؟'))return;
  const old=personalDuas[index];personalDuas.splice(index,1);
  const at=favorites.indexOf(old);if(at>=0)favorites.splice(at,1);
  savePersonalDuas();persist();openPage('personalDuas');
}
function installPersonalDuasTile(){
  const tiles=document.querySelector('.tiles');
  if(!tiles||tiles.querySelector('[data-personal-duas-tile]'))return;
  const tile=document.createElement('button');
  tile.type='button';tile.className='tile';tile.dataset.personalDuasTile='1';
  tile.innerHTML='<span class="ico"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 3.5h10l4 4V21H5z"/><path d="M15 3.5V8h4M8 12h8M8 16h5M16.5 14.5l3 3"/></svg></span><span>أدعيتي الخاصة</span>';
  tile.onclick=()=>openPage('personalDuas');
  const sunnah=[...tiles.querySelectorAll('.tile')].find(el=>(el.textContent||'').includes('أدعية من السنة'));
  if(sunnah)sunnah.insertAdjacentElement('afterend',tile);else tiles.appendChild(tile);
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',installPersonalDuasTile);else installPersonalDuasTile();
"""
open_marker = "function openPage(id){"
title_marker = "const title=document.getElementById('pageTitle'),content=document.getElementById('pageContent');"
if s.count(open_marker) != 1 or s.count(title_marker) != 1:
    raise SystemExit("openPage or title/content insertion marker missing or ambiguous")
s = s.replace(open_marker, personal + "\n" + open_marker, 1)
s = s.replace(title_marker, title_marker + "if(id==='personalDuas'){title.textContent='';content.innerHTML=personalDuasHTML();return;}", 1)
s = s.replace("</style>", ".personal-dua-form{padding:16px}.personal-dua-form label{display:block;color:#315B45;font-weight:700;margin-bottom:8px}.personal-dua-form textarea{display:block;width:100%;box-sizing:border-box;min-height:105px;padding:12px;border:1px solid #D8C39B;border-radius:12px;background:#FFFEFA;color:#244832;font:inherit;line-height:1.8;resize:vertical}.personal-dua-actions{display:flex;gap:10px;margin-top:10px}.personal-dua-actions .action{flex:1}.personal-dua-empty{text-align:center;padding:24px 10px}</style>", 1)

required = [
    "function personalDuasHTML()",
    "function addPersonalDua()",
    "function editPersonalDua(index)",
    "function deletePersonalDua(index)",
    "function sectionProgressiveToggleHTML(id)",
    "function toggleSectionCompleted(id)",
    "section-progressive-hidden{display:none!important}",
]
missing = [item for item in required if item not in s]
if missing:
    raise SystemExit("Post-patch validation failed: " + ", ".join(missing))
if "id==='quran'" not in s or "id==='sunnah'" not in s:
    raise SystemExit("Quran/Sunnah routing unexpectedly changed")
p.write_text(s, encoding="utf-8")
print("Added private personal duas and reversible progressive hiding for evening, sleep, and wake-up; post-patch checks passed.")
