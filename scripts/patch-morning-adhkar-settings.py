from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

start = s.find("function sectionViewHTML(id){")
end = s.find("function dailyDhikrHTML(id){", start)
if start < 0 or end < 0 or end <= start:
    raise SystemExit("Could not find the existing adhkar display-settings block; refusing to patch")

helpers = r"""var adhkarViewDraft=null;
var adhkarViewColors={
 green:{bg:'#F3EBDD',card:'#FFFEFA',border:'#D8C39B',text:'#315B45'},
 purple:{bg:'#F2EDF7',card:'#FFFEFA',border:'#C9B8D9',text:'#59466F'},
 pink:{bg:'#F8EEF0',card:'#FFFEFA',border:'#DABCC5',text:'#754B5A'},
 blue:{bg:'#EDF3F8',card:'#FFFEFA',border:'#B7C9D8',text:'#36566F'},
 gold:{bg:'#F5F0E3',card:'#FFFEFA',border:'#D8C39B',text:'#75613A'},
 olive:{bg:'#F0F1E6',card:'#FFFEFA',border:'#C3C6A4',text:'#59603D'}
};
function sectionViewHTML(id){return '<div class="section-settings-row"><button class="section-settings-trigger" onclick="openSectionViewSettings(\''+id+'\')" aria-label="ضبط عرض الأذكار"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 8.25a3.75 3.75 0 1 0 0 7.5 3.75 3.75 0 0 0 0-7.5Z"/><path d="M19.4 15l.05.04a1.8 1.8 0 0 1-2.55 2.55l-.04-.05a1.8 1.8 0 0 0-3.06 1.27v.14a1.8 1.8 0 0 1-3.6 0v-.07a1.8 1.8 0 0 0-3.06-1.27l-.05.05a1.8 1.8 0 1 1-2.55-2.55l.05-.04a1.8 1.8 0 0 0-1.27-3.06H3.2a1.8 1.8 0 0 1 0-3.6h.07a1.8 1.8 0 0 0 1.27-3.06l-.05-.05a1.8 1.8 0 1 1 2.55-2.55l.04.05a1.8 1.8 0 0 0 3.06-1.27V1.3a1.8 1.8 0 0 1 3.6 0v.07a1.8 1.8 0 0 0 3.06 1.27l.05-.05a1.8 1.8 0 1 1 2.55 2.55l-.05.04a1.8 1.8 0 0 0 1.27 3.06h.14a1.8 1.8 0 0 1 0 3.6h-.07A1.8 1.8 0 0 0 19.4 15Z"/></svg></button></div>'}
function sectionViewCurrent(id){return Object.assign({color:'green',size:19,weight:'normal'},adhkarViewPrefs[id]||{})}
function applySectionPreview(id,pref){var root=document.querySelector('.daily-wird-wrap');if(!root)return;var t=adhkarViewColors[pref.color||'green']||adhkarViewColors.green;root.style.setProperty('--section-page-bg',t.bg);root.style.setProperty('--section-card-bg',t.card);root.style.setProperty('--section-border',t.border);root.style.setProperty('--section-text',t.text);root.style.setProperty('--section-size',(pref.size||19)+'px');root.style.setProperty('--section-weight',pref.weight==='bold'?'800':'700')}
function renderSectionViewPanel(id){var p=adhkarViewDraft||sectionViewCurrent(id);var names={green:'اللون الافتراضي',purple:'موف',pink:'بمبي',blue:'أزرق',gold:'ذهبي',olive:'زيتوني'};var swatches=Object.keys(adhkarViewColors).map(function(k){return '<button class="section-color-choice '+(p.color===k?'selected':'')+'" style="background:'+adhkarViewColors[k].bg+';border-color:'+adhkarViewColors[k].border+'" onclick="setSectionDraft(\''+id+'\',\'color\',\''+k+'\')" aria-label="'+names[k]+'"><span style="background:'+adhkarViewColors[k].text+'"></span>'+(k==='green'?'<small>اللون الافتراضي</small>':'<small>'+names[k]+'</small>')+'</button>'}).join('');return '<div class="section-settings-backdrop" onclick="closeSectionViewSettings(false)"></div><div class="section-settings-panel" role="dialog" aria-label="ضبط عرض الأذكار"><div class="section-settings-heading"><b>ضبط عرض الأذكار</b><button onclick="closeSectionViewSettings(false)" aria-label="إغلاق">×</button></div><div class="section-setting-line"><b>حجم الخط</b><div class="section-size-controls"><button onclick="changeSectionFontSize(\''+id+'\',-1)">−</button><strong>سُبْحَانَ اللَّهِ</strong><button onclick="changeSectionFontSize(\''+id+'\',1)">＋</button><button class="section-default" onclick="setSectionDraft(\''+id+'\',\'size\',19)">افتراضي</button></div></div><div class="section-setting-line"><b>سُمك الخط</b><div class="section-weight-controls"><button class="'+(p.weight==='normal'?'selected':'')+'" onclick="setSectionDraft(\''+id+'\',\'weight\',\'normal\')">عادي</button><button class="'+(p.weight==='bold'?'selected':'')+'" onclick="setSectionDraft(\''+id+'\',\'weight\',\'bold\')">سميك</button><button class="section-default" onclick="setSectionDraft(\''+id+'\',\'weight\',\'normal\')">افتراضي</button></div></div><div class="section-setting-line"><b>لون الصفحة</b><div class="section-colors-grid">'+swatches+'</div></div><button class="section-apply" onclick="closeSectionViewSettings(true)">تطبيق</button></div>'}
function openSectionViewSettings(id){adhkarViewDraft=sectionViewCurrent(id);var old=document.getElementById('sectionViewSettingsRoot');if(old)old.remove();var host=document.createElement('div');host.id='sectionViewSettingsRoot';host.innerHTML=renderSectionViewPanel(id);document.body.appendChild(host)}
function setSectionDraft(id,key,value){if(!adhkarViewDraft)adhkarViewDraft=sectionViewCurrent(id);adhkarViewDraft[key]=value;applySectionPreview(id,adhkarViewDraft);var host=document.getElementById('sectionViewSettingsRoot');if(host)host.innerHTML=renderSectionViewPanel(id)}
function changeSectionFontSize(id,delta){var p=adhkarViewDraft||sectionViewCurrent(id);setSectionDraft(id,'size',Math.max(16,Math.min(28,(Number(p.size)||19)+delta)))}
function closeSectionViewSettings(save){var host=document.getElementById('sectionViewSettingsRoot');if(save&&adhkarViewDraft){var id=window.currentPage;if(!['morning','evening','sleep','wake'].includes(id))id='morning';adhkarViewPrefs[id]=adhkarViewDraft;saveAdhkarViewPrefs();applySectionPreview(id,adhkarViewDraft)}else{var id=window.currentPage;if(!['morning','evening','sleep','wake'].includes(id))id='morning';applySectionPreview(id,sectionViewCurrent(id))}adhkarViewDraft=null;if(host)host.remove()}
"""
s = s[:start] + helpers + s[end:]

# The existing renderer keeps the same approved structure; apply the selected palette to the whole section and its cards.
s = s.replace("content.innerHTML=dailyDhikrHTML(id);return;", "content.innerHTML=dailyDhikrHTML(id);applySectionPreview(id,sectionViewCurrent(id));return;", 1)
# Apply the agreed beige idle button and light-green completed state.
s = s.replace("complete.style.background=n>=target?'#EEF1E9':'#F3EBDD';", "complete.style.background=n>=target?'#DCEBDD':'#E9DFC9';")
css = r"""
.section-settings-row{display:flex;justify-content:flex-end;margin:-5px 0 8px}
.section-settings-trigger{width:38px;height:38px;border-radius:11px;background:#FFFEFA;border:1px solid #D8C39B;color:#315B45;display:grid;place-items:center}
.section-settings-trigger svg{width:23px;height:23px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.daily-wird-wrap{background:var(--section-page-bg,#F3EBDD)!important;border-radius:16px;padding:8px}
.daily-wird-wrap .daily-card{background:var(--section-card-bg,#FFFEFA)!important;border-color:var(--section-border,#D8C39B)!important}
.daily-wird-wrap .daily-card .dhikr{color:var(--section-text,#315B45)!important;font-size:var(--section-size,19px)!important;font-weight:var(--section-weight,700)!important;line-height:2}
.daily-wird-wrap .daily-card .source{color:var(--section-text,#315B45)!important}
.daily-wird-wrap .daily-counter{font-weight:800;letter-spacing:.35px;word-spacing:2px}
.daily-wird-wrap .daily-heart{color:#315B45;font-size:27px;font-weight:700}
.daily-wird-wrap .daily-complete{background:#E9DFC9!important;color:#315B45!important;border:1px solid #D8C39B!important;border-radius:12px}
.daily-wird-wrap .daily-complete[style*="220, 235, 221"],.daily-wird-wrap .daily-complete[style*="#DCEBDD"]{background:#DCEBDD!important}
.section-settings-backdrop{position:fixed;inset:0;background:rgba(30,38,31,.16);z-index:10000}
.section-settings-panel{position:fixed;left:10px;right:10px;bottom:10px;z-index:10001;max-height:48vh;overflow-y:auto;background:#FFFEFA;color:#315B45;border:1px solid #D8C39B;border-radius:18px;padding:12px;box-shadow:0 8px 30px rgba(35,45,35,.2)}
.section-settings-heading{display:flex;align-items:center;justify-content:space-between;margin-bottom:8px;font-size:16px}
.section-settings-heading button{border:0;background:#F3EBDD;color:#315B45;border-radius:50%;width:28px;height:28px;font-size:21px}
.section-setting-line{padding:6px 0;border-top:1px solid #E9DFC9}
.section-setting-line>b{display:block;font-size:13px;margin-bottom:6px}
.section-size-controls,.section-weight-controls{display:flex;align-items:center;justify-content:center;gap:7px}
.section-size-controls button,.section-weight-controls button{background:#F3EBDD;color:#315B45;border:1px solid #D8C39B;border-radius:8px;min-width:34px;padding:6px 9px;font-weight:800}
.section-size-controls strong{font-size:16px;min-width:108px;text-align:center}
.section-size-controls .section-default,.section-weight-controls .section-default{font-size:11px;min-width:48px;padding:6px}
.section-weight-controls button.selected{background:#315B45;color:#FFFEFA}
.section-colors-grid{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:5px}
.section-color-choice{border:2px solid #D8C39B;border-radius:9px;min-width:0;padding:5px 2px;background:#F3EBDD;display:flex;flex-direction:column;align-items:center;gap:4px}
.section-color-choice.selected{outline:2px solid #315B45;outline-offset:1px}
.section-color-choice span{width:18px;height:18px;border-radius:50%;border:1px solid #ffffff}
.section-color-choice small{font-size:9px;line-height:1.2;color:#315B45;white-space:nowrap}
.section-apply{width:100%;margin-top:9px;background:#315B45;color:#F3EBDD;border:0;border-radius:10px;padding:10px;font-weight:800}
@media(max-width:390px){.section-settings-panel{max-height:52vh;padding:10px}.section-size-controls{gap:4px}.section-size-controls strong{min-width:94px;font-size:14px}.section-colors-grid{gap:3px}.section-color-choice small{font-size:8px}}
"""
if "</style>" not in s:
    raise SystemExit("Missing style close tag")
s = s.replace("</style>", css + "\n</style>", 1)

p.write_text(s, encoding="utf-8")
print("Applied morning/daily adhkar card palette, beige completion button, and compact live-preview settings panel.")
