from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

# Keep this experiment isolated to the morning adhkar page.
anchor = "function dailyDhikrHTML(id){"
if s.count(anchor) != 1:
    raise SystemExit("Could not safely locate the daily adhkar renderer")
s = s.replace(anchor, "let morningShowCompleted = false;\nfunction morningCompletedToggleHTML(p){const completed=p[1].filter((x,i)=>{const n=x[2],target=n==='ثلاث مرات'?3:n==='سبع مرات'?7:n==='مائة مرة'?100:n==='عشر مرات'?10:n==='ثلاث وثلاثون مرة'?33:n==='أربع وثلاثون مرة'?34:1;return ((sectionCounts.morning||{})[i]||0)>=target}).length;return completed?'<button type=\"button\" id=\"morningCompletedToggle\" class=\"morning-completed-toggle\" onclick=\"toggleMorningCompleted()\">'+(morningShowCompleted?'إخفاء الأذكار المكتملة':'إظهار الأذكار المكتملة ('+completed+')')+'</button>':'';}\nfunction toggleMorningCompleted(){morningShowCompleted=!morningShowCompleted;const content=document.getElementById('pageContent');if(content){content.innerHTML=dailyDhikrHTML('morning');applySectionPreview('morning',sectionViewCurrent('morning'));}}\nfunction refreshMorningCompletedToggle(){const p=pages.morning;if(!p)return;const old=document.getElementById('morningCompletedToggle');const wrap=document.createElement('div');wrap.innerHTML=morningCompletedToggleHTML(p);const next=wrap.firstElementChild;if(old&&next)old.replaceWith(next);else if(!old&&next){const cards=document.querySelector('#pageContent .daily-card');if(cards)cards.parentNode.insertBefore(next,cards);}else if(old&&!next)old.remove();}\n"+anchor);

const oldCard = "return '<article class=\"daily-card\"><div class=\"dhikr\">'+x[0]";
const newCard = "return '<article class=\"daily-card'+(id==='morning'&&done&&!morningShowCompleted?' morning-card-hidden':'')+'\"><div class=\"dhikr\">'+x[0]";
if (!s.includes(oldCard)) throw new SystemExit("Could not safely locate daily adhkar card markup")
s = s.replace(oldCard, newCard, 1);

const oldReturn = "'+sectionViewHTML(id)+cards+'<div id=\"dailyDoneModal\"";
const newReturn = "'+sectionViewHTML(id)+(id==='morning'?morningCompletedToggleHTML(p):'')+cards+'<div id=\"dailyDoneModal\"";
if (!s.includes(oldReturn)) throw new SystemExit("Could not safely locate daily adhkar list insertion point")
s = s.replace(oldReturn, newReturn, 1);

const oldComplete = "complete.classList.toggle('is-complete',n>=target);}";
const newComplete = "complete.classList.toggle('is-complete',n>=target);if(id==='morning'&&n>=target){setTimeout(()=>{if(!morningShowCompleted){const card=complete.closest('.daily-card');if(card)card.classList.add('morning-card-hidden');refreshMorningCompletedToggle();}},900);}}";
if (!s.includes(oldComplete)) throw SystemExit("Could not safely locate adhkar completion handler")
s = s.replace(oldComplete, newComplete, 1);

const css = ".morning-completed-toggle{display:block;width:100%;margin:4px 0 12px;padding:10px 14px;border:1px solid #D8C39B;border-radius:12px;background:#F3EBDD;color:#315B45;font-weight:700;font-size:14px}.morning-card-hidden{max-height:0!important;opacity:0!important;overflow:hidden!important;padding-top:0!important;padding-bottom:0!important;margin-top:0!important;margin-bottom:0!important;border-width:0!important;pointer-events:none!important;transition:max-height .35s ease,opacity .35s ease,padding .35s ease,margin .35s ease}";
if (!s.includes(".morning-completed-toggle{")) {
    if (!s.includes("</style>")) throw new SystemExit("Could not locate stylesheet end")
    s = s.replace("</style>", css + "</style>", 1)
}

p.write_text(s, encoding="utf-8")
print("Enabled the reversible completed-card hiding experiment on morning adhkar only.")
