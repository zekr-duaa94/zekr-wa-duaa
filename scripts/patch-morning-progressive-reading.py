from pathlib import Path
import re

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

# Fail closed if the expected approved morning-page implementation is not present.
article_marker = """return '<article class="daily-card"><div class="dhikr">'"""
toggle_marker = """'+cards+'<div id="dailyDoneModal" """
if s.count(article_marker) != 1:
    raise SystemExit("Expected exactly one daily adhkar card template; refusing to change unrelated UI")
if s.count(toggle_marker) != 1:
    raise SystemExit("Expected exactly one daily adhkar card-list insertion point; refusing unsafe patch")
lines = s.splitlines()
increment_indexes = [i for i, line in enumerate(lines) if line.startswith("function incrementDhikr(id,i,target){")]
if len(increment_indexes) != 1:
    raise SystemExit(f"Expected exactly one original incrementDhikr function, found {len(increment_indexes)}")
if "morningProgressiveExperiment" in s or "morningProgressiveShowCompleted" in s:
    raise SystemExit("Progressive-reading patch already present; refusing duplicate installation")

css = """
.morning-progressive-hidden{display:none!important}
.morning-progressive-toggle{display:block;width:100%;margin:4px 0 12px;padding:10px 14px;border:1px solid #D8C39B;border-radius:12px;background:#F3EBDD;color:#315B45;font-weight:700;font-size:14px}
"""
if "</style>" not in s:
    raise SystemExit("Stylesheet closing tag not found")
s = s.replace("</style>", css + "</style>", 1)

# Persist the completed state already held by sectionCounts when the morning page is rendered.
s = s.replace(
    article_marker,
    """return '<article class="daily-card'+(id==='morning'&&done&&!morningProgressiveShowCompleted?' morning-progressive-hidden':'')+'" data-morning-done="'+(id==='morning'&&done?'1':'0')+'"><div class="dhikr">'""",
    1
)
s = s.replace(
    toggle_marker,
    """'+(id==='morning'?morningProgressiveToggleHTML():'')+cards+'<div id="dailyDoneModal" """,
    1
)

helpers = r"""
// Progressive hiding is deliberately limited to the morning adhkar page.
let morningProgressiveShowCompleted = false;
function morningProgressiveCompletedCount(){
  return (pages.morning ? pages.morning[1] : []).filter((item,i)=>{
    const target=item[2]==='ثلاث مرات'?3:item[2]==='سبع مرات'?7:item[2]==='مائة مرة'?100:item[2]==='ثلاث وثلاثون مرة'?33:item[2]==='أربع وثلاثون مرة'?34:1;
    return (((sectionCounts.morning||{})[i]||0)>=target);
  }).length;
}
function morningProgressiveToggleHTML(){
  const completed=morningProgressiveCompletedCount();
  if(!completed)return '';
  return '<button type="button" id="morningProgressiveToggle" class="morning-progressive-toggle" onclick="toggleMorningCompleted()">'+(morningProgressiveShowCompleted?'إخفاء الأذكار المكتملة':'إظهار الأذكار المكتملة ('+completed+')')+'</button>';
}
function updateMorningProgressiveToggle(){
  const toggle=document.getElementById('morningProgressiveToggle');
  const completed=morningProgressiveCompletedCount();
  if(!completed){if(toggle)toggle.remove();return;}
  if(toggle)toggle.textContent=morningProgressiveShowCompleted?'إخفاء الأذكار المكتملة':'إظهار الأذكار المكتملة ('+completed+')';
}
function toggleMorningCompleted(){
  morningProgressiveShowCompleted=!morningProgressiveShowCompleted;
  document.querySelectorAll('.daily-card[data-morning-done="1"]').forEach(card=>{
    card.classList.toggle('morning-progressive-hidden',!morningProgressiveShowCompleted);
  });
  updateMorningProgressiveToggle();
}
"""
idx=increment_indexes[0]
# Insert helpers immediately before the existing function, without wrapping or replacing its logic.
lines.insert(idx, helpers)
idx += 1
line=lines[idx]
if not line.endswith("}"):
    raise SystemExit("Original incrementDhikr function is not a single complete line")
hook = r"""if(id==='morning'){const card=document.getElementById('counter-morning-'+i)?.closest('.daily-card');if(card&&n>=target){card.dataset.morningDone='1';if(!morningProgressiveShowCompleted)card.classList.add('morning-progressive-hidden');}updateMorningProgressiveToggle();}"""
lines[idx] = line[:-1] + hook + "}"
s = "\n".join(lines) + "\n"
p.write_text(s, encoding="utf-8")
print("Installed direct, reversible morning-only completed-card hiding; original counter logic is preserved.")
