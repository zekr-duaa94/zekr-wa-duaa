from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

# Replace the earlier, faulty section settings implementation as one guarded block.
start = s.find("function sectionViewHTML(id){")
end = s.find("function dailyDhikrHTML(id){", start)
if start < 0 or end < 0 or end <= start:
    raise SystemExit("Could not find the adhkar display-settings block; refusing to patch")

helpers = r"""var adhkarViewDraft=null;
var adhkarViewColors={
 green:{bg:'#F3EBDD',card:'#FFFEFA',border:'#D8C39B',text:'#315B45',accent:'#315B45'},
 purple:{bg:'#F2EDF7',card:'#FBF9FD',border:'#C9B8D9',text:'#59466F',accent:'#57406F'},
 pink:{bg:'#F8EEF0',card:'#FFFAFB',border:'#DABCC5',text:'#754B5A',accent:'#7B4657'},
 blue:{bg:'#EDF3F8',card:'#FAFCFE',border:'#B7C9D8',text:'#36566F',accent:'#35536F'},
 gold:{bg:'#F5F0E3',card:'#FFFCF5',border:'#D8C39B',text:'#75613A',accent:'#765B2F'},
 olive:{bg:'#F0F1E6',card:'#FBFCF5',border:'#C3C6A4',text:'#59603D',accent:'#59612F'}
};
function sectionViewHTML(id){return ''}
function sectionViewCurrent(id){return Object.assign({color:'green',size:19,weight:'normal'},adhkarViewPrefs[id]||{})}
function applySectionPreview(id,pref){
 var root=document.querySelector('.daily-wird-wrap');
 if(!root)return;
 var t=adhkarViewColors[pref.color||'green']||adhkarViewColors.green;
 root.style.setProperty('--section-page-bg',t.bg);
 root.style.setProperty('--section-card-bg',t.card);
 root.style.setProperty('--section-border',t.border);
 root.style.setProperty('--section-text',t.text);
 root.style.setProperty('--section-accent',t.accent);
 root.style.setProperty('--section-size',(pref.size||19)+'px');
 root.style.setProperty('--section-weight',pref.weight==='bold'?'900':'600');
  root.style.setProperty('--section-stroke',pref.weight==='bold'?'0.45px':'0px');
 document.body.style.backgroundColor=t.bg;
 var sub=document.getElementById('subpage');
 if(sub)sub.style.backgroundColor=t.bg;
}
function renderSectionViewPanel(id){
 var p=adhkarViewDraft||sectionViewCurrent(id);
 var names={green:'اللون الافتراضي',purple:'موف',pink:'بمبي',blue:'أزرق',gold:'ذهبي',olive:'زيتوني'};
 var swatches=Object.keys(adhkarViewColors).map(function(k){
  return '<button class="section-color-choice '+(p.color===k?'selected':'')+'" style="background:'+adhkarViewColors[k].bg+';border-color:'+adhkarViewColors[k].border+'" onclick="setSectionDraft(\''+id+'\',\'color\',\''+k+'\')" aria-label="'+names[k]+'"><span style="background:'+adhkarViewColors[k].accent+'"></span>'+(k==='green'?'<small>اللون الافتراضي</small>':'<small>'+names[k]+'</small>')+'</button>'
 }).join('');
 return '<div class="section-settings-backdrop" onclick="closeSectionViewSettings(false)"></div><div class="section-settings-panel" role="dialog" aria-label="ضبط عرض الأذكار"><div class="section-settings-heading"><b>ضبط عرض الأذكار</b><button onclick="closeSectionViewSettings(false)" aria-label="إغلاق">×</button></div><div class="section-setting-line"><b>حجم الخط</b><div class="section-size-controls"><button onclick="changeSectionFontSize(\''+id+'\',-1)">−</button><strong style="font-size:'+p.size+'px;font-weight:'+(p.weight==='bold'?'800':'600')+'">سُبْحَانَ اللَّهِ</strong><button onclick="changeSectionFontSize(\''+id+'\',1)">＋</button><button class="section-default" onclick="setSectionDraft(\''+id+'\',\'size\',19)">افتراضي</button></div></div><div class="section-setting-line"><b>سُمك الخط</b><div class="section-weight-controls"><button class="'+(p.weight==='normal'?'selected':'')+'" onclick="setSectionDraft(\''+id+'\',\'weight\',\'normal\')">عادي</button><button class="'+(p.weight==='bold'?'selected':'')+'" onclick="setSectionDraft(\''+id+'\',\'weight\',\'bold\')">سميك</button><button class="section-default" onclick="setSectionDraft(\''+id+'\',\'weight\',\'normal\')">افتراضي</button></div></div><div class="section-setting-line"><b>لون الصفحة</b><div class="section-colors-grid">'+swatches+'</div></div><button class="section-apply" onclick="closeSectionViewSettings(true)">تطبيق</button></div>'
}
function openSectionViewSettings(id){
 adhkarViewDraft=sectionViewCurrent(id);
 var old=document.getElementById('sectionViewSettingsRoot');
 if(old)old.remove();
 var host=document.createElement('div');
 host.id='sectionViewSettingsRoot';
 host.innerHTML=renderSectionViewPanel(id);
 document.body.appendChild(host);
}
function setSectionDraft(id,key,value){
 if(!adhkarViewDraft)adhkarViewDraft=sectionViewCurrent(id);
 adhkarViewDraft[key]=value;
 applySectionPreview(id,adhkarViewDraft);
 var host=document.getElementById('sectionViewSettingsRoot');
 if(host)host.innerHTML=renderSectionViewPanel(id);
}
function changeSectionFontSize(id,delta){
 var p=adhkarViewDraft||sectionViewCurrent(id);
 setSectionDraft(id,'size',Math.max(16,Math.min(28,(Number(p.size)||19)+delta)));
}
function closeSectionViewSettings(save){
 var host=document.getElementById('sectionViewSettingsRoot');
 var id=window.currentPage;
 if(!['morning','evening','sleep','wake'].includes(id))id='morning';
 if(save&&adhkarViewDraft){
  adhkarViewPrefs[id]=adhkarViewDraft;
  saveAdhkarViewPrefs();
  applySectionPreview(id,adhkarViewDraft);
 }else{
  applySectionPreview(id,sectionViewCurrent(id));
 }
 adhkarViewDraft=null;
 if(host)host.remove();
}
"""
s = s[:start] + helpers + s[end:]

# The slider control belongs in the page's top bar, not among the adhkar cards.
old_head = '<div class="pagehead"><button class="back" onclick="goBack()" aria-label="رجوع">‹</button><h2 id="pageTitle"></h2></div>'
new_head = '<div class="pagehead"><button class="back" onclick="goBack()" aria-label="رجوع">‹</button><h2 id="pageTitle"></h2><button id="adhkarSettingsButton" class="adhkar-settings-button" onclick="openSectionViewSettings(window.currentPage)" aria-label="ضبط عرض الأذكار" style="display:none"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6h18M3 12h18M3 18h18"/><circle cx="8" cy="6" r="2"/><circle cx="16" cy="12" r="2"/><circle cx="10" cy="18" r="2"/></svg></button></div>'
if old_head not in s:
    raise SystemExit("Could not find the page header; refusing to add a second settings control")
s = s.replace(old_head, new_head, 1)

# Hide the global page title and show exactly one slider control only in the four adhkar sections.
old_init = "const title=document.getElementById('pageTitle'),content=document.getElementById('pageContent');"
new_init = "const title=document.getElementById('pageTitle'),content=document.getElementById('pageContent');const sectionSettingsButton=document.getElementById('adhkarSettingsButton');if(sectionSettingsButton)sectionSettingsButton.style.display='none';const pageHead=document.querySelector('#subpage .pagehead');if(pageHead)pageHead.classList.remove('adhkar-pagehead');if(!['morning','evening','sleep','wake'].includes(id))document.body.style.backgroundColor='';"
if old_init not in s:
    raise SystemExit("Could not find openPage header initialization")
s = s.replace(old_init, new_init, 1)
old_branch = "if(['morning','evening','sleep','wake'].includes(id)){title.textContent=pageTitles[id]||(pages[id]&&pages[id][0])||'';content.innerHTML=dailyDhikrHTML(id);return;}"
new_branch = "if(['morning','evening','sleep','wake'].includes(id)){title.textContent='';if(sectionSettingsButton)sectionSettingsButton.style.display='grid';if(pageHead)pageHead.classList.add('adhkar-pagehead');content.innerHTML=dailyDhikrHTML(id);applySectionPreview(id,sectionViewCurrent(id));return;}"
if old_branch not in s:
    raise SystemExit("Could not find the adhkar page route")
s = s.replace(old_branch, new_branch, 1)

# The home-only general settings gear must not remain visible above the adhkar page.
old_top_rule = ".top{position:relative!important;display:block!important;min-height:46px!important}"
if old_top_rule not in s:
    raise SystemExit("Could not find the forced top-header visibility rule")
s = s.replace(old_top_rule, ".top{position:relative!important;min-height:46px!important}", 1)

# Ensure leaving an adhkar page also clears its temporary page tint.
s = s.replace("function goHome(){document.querySelector('.top').style.display='';", "function goHome(){document.body.style.backgroundColor='';document.querySelector('.top').style.display='';", 1)

# Correct completion state classes, so the beige button becomes pale green only when completed.
s = s.replace("'<button class=\"daily-complete\" id=\"complete-'+id+'-'+i+'\" onclick=", "'<button class=\"daily-complete '+(done?'is-complete':'')+'\" id=\"complete-'+id+'-'+i+'\" onclick=", 1)
s = s.replace("complete.style.background=n>=target?'#EEF1E9':'#F3EBDD';", "complete.classList.toggle('is-complete',n>=target);", 1)

css = r"""
.pagehead.adhkar-pagehead{direction:rtl;justify-content:space-between;margin:0 0 8px;min-height:40px}
.pagehead.adhkar-pagehead h2{display:none}
.adhkar-settings-button{width:38px;height:38px;display:grid;place-items:center;border-radius:11px;background:#FFFEFA;border:1px solid #D8C39B;color:#315B45;padding:6px}
.adhkar-settings-button svg{width:25px;height:25px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.daily-wird-wrap{direction:rtl;background:var(--section-page-bg,#F3EBDD)!important;color:var(--section-text,#315B45)!important;padding:0 8px 16px!important;border-radius:15px}
.daily-header{background:var(--section-accent,#315B45)!important;color:#FFFEFA!important;margin:0 0 13px!important;border:1px solid var(--section-border,#D8C39B)!important}
.daily-header .daily-title{color:#FFFEFA!important;font-size:25px!important;font-weight:900!important;line-height:1.55!important}
.daily-header .daily-subtitle{color:#F4D99A!important;font-size:18px!important;font-weight:800!important;line-height:1.6!important}
.daily-wird-wrap .daily-card{background:var(--section-card-bg,#FFFEFA)!important;border:2px solid var(--section-border,#D8C39B)!important}
.daily-wird-wrap .daily-card .dhikr{color:var(--section-text,#315B45)!important;font-size:var(--section-size,19px)!important;font-weight:var(--section-weight,600)!important;-webkit-text-stroke:var(--section-stroke,0px);line-height:2}
.daily-wird-wrap .daily-card .source{color:var(--section-text,#315B45)!important}
.daily-wird-wrap .daily-counter{background:var(--section-accent,#315B45)!important;color:#FFFEFA!important;font-weight:800!important;letter-spacing:.4px;word-spacing:2px}
.daily-wird-wrap .daily-heart{color:var(--section-text,#315B45)!important;font-size:27px!important}
.daily-wird-wrap .daily-complete{background:#E9DFC9!important;color:var(--section-text,#315B45)!important;border:1px solid var(--section-border,#D8C39B)!important;border-radius:12px}
.daily-wird-wrap .daily-complete.is-complete{background:#DCEBDD!important;border-color:#B8D0BA!important}
.section-settings-backdrop{position:fixed;inset:0;background:rgba(30,38,31,.12);z-index:10000}
.section-settings-panel{position:fixed;left:10px;right:10px;bottom:10px;z-index:10001;max-height:48vh;overflow-y:auto;background:#FFFEFA;color:#315B45;border:1px solid #D8C39B;border-radius:18px;padding:12px;box-shadow:0 8px 30px rgba(35,45,35,.2)}
.section-settings-heading{display:flex;align-items:center;justify-content:space-between;margin-bottom:8px;font-size:16px}
.section-settings-heading button{border:0;background:#F3EBDD;color:#315B45;border-radius:50%;width:28px;height:28px;font-size:21px}
.section-setting-line{padding:6px 0;border-top:1px solid #E9DFC9}
.section-setting-line>b{display:block;font-size:13px;margin-bottom:6px}
.section-size-controls,.section-weight-controls{display:flex;align-items:center;justify-content:center;gap:7px}
.section-size-controls button,.section-weight-controls button{background:#F3EBDD;color:#315B45;border:1px solid #D8C39B;border-radius:8px;min-width:34px;padding:6px 9px;font-weight:800}
.section-size-controls strong{min-width:108px;text-align:center;line-height:1.5}
.section-size-controls .section-default,.section-weight-controls .section-default{font-size:11px;min-width:48px;padding:6px}
.section-weight-controls button.selected{background:#315B45;color:#FFFEFA}
.section-colors-grid{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:5px}
.section-color-choice{border:2px solid #D8C39B;border-radius:9px;min-width:0;padding:5px 2px;background:#F3EBDD;display:flex;flex-direction:column;align-items:center;gap:4px}
.section-color-choice.selected{outline:2px solid #315B45;outline-offset:1px}
.section-color-choice span{width:18px;height:18px;border-radius:50%;border:1px solid #fff}
.section-color-choice small{font-size:9px;line-height:1.2;color:#315B45;white-space:nowrap}
.section-apply{width:100%;margin-top:9px;background:#315B45;color:#F3EBDD;border:0;border-radius:10px;padding:10px;font-weight:800}
@media(max-width:390px){.section-settings-panel{max-height:52vh;padding:10px}.section-size-controls{gap:4px}.section-size-controls strong{min-width:94px;font-size:14px}.section-colors-grid{gap:3px}.section-color-choice small{font-size:8px}}
"""
css = css.replace("@media(max-width:390px)", ".daily-card-actions{direction:rtl!important}.daily-wird-wrap .daily-heart{width:38px!important;height:38px!important;display:grid!important;place-items:center!important;padding:4px!important;border:0!important;background:transparent!important;color:#315B45!important}.daily-wird-wrap .daily-heart svg{display:block!important;width:27px!important;height:27px!important;fill:none!important;stroke:currentColor!important;stroke-width:1.8!important;stroke-linejoin:round!important}.daily-wird-wrap .daily-heart.is-favorite{color:#B58A32!important}.daily-wird-wrap .daily-heart.is-favorite svg{fill:currentColor!important;stroke:currentColor!important}.daily-wird-wrap .daily-card .dhikr{-webkit-text-stroke:var(--section-stroke,0px)}.daily-modal{position:fixed;inset:0;background:transparent!important;z-index:10000;display:flex;align-items:flex-end;justify-content:center;padding:16px;pointer-events:none}.daily-modal.hidden{display:none}.daily-modal-card{pointer-events:auto;width:min(100%,320px);padding:14px 16px;margin:0 0 12px;background:#FFFEFA;color:#315B45;border:1.5px solid #D8C39B;border-radius:16px;box-shadow:0 5px 22px rgba(49,91,69,.16);line-height:1.8}.daily-modal-title{font-size:19px;font-weight:800;margin-bottom:3px}.daily-modal-card p{font-size:14px;line-height:1.8;margin:5px 0 10px}.daily-modal-card button{background:#315B45;color:#FFFEFA;border:0;border-radius:9px;padding:7px 22px;font-weight:700}@media(max-width:390px)", 1)
if "</style>" not in s:
    raise SystemExit("Missing style close tag")
s = s.replace("</style>", css + "\n</style>", 1)

# Validate the new slider control and the live-preview bindings before the APK build continues.
for required in [
    'id="adhkarSettingsButton"',
    'function applySectionPreview(id,pref)',
    'font-size:\'+p.size+\'px',
    'var(--section-accent',
    "complete.classList.toggle('is-complete',n>=target)"
]:
    if required not in s:
        raise SystemExit("Validation failed: " + required)

p.write_text(s, encoding="utf-8")
print("Applied corrected single slider settings control, live font/weight preview, and coordinated full-page palettes.")
