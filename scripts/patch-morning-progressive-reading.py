from pathlib import Path

p = Path("app/src/main/assets/index.html")
s = p.read_text(encoding="utf-8")

if "function incrementDhikr(id,i,target){" not in s:
    raise SystemExit("Morning counter function not found")
if "morningProgressiveExperiment" in s:
    raise SystemExit("Progressive experiment already installed")

css = r"""
.morning-progressive-hidden{max-height:0!important;opacity:0!important;overflow:hidden!important;padding-top:0!important;padding-bottom:0!important;margin-top:0!important;margin-bottom:0!important;border-width:0!important;pointer-events:none!important;transition:max-height .35s ease,opacity .35s ease,padding .35s ease,margin .35s ease}
.morning-progressive-toggle{display:block;width:100%;margin:4px 0 12px;padding:10px 14px;border:1px solid #D8C39B;border-radius:12px;background:#F3EBDD;color:#315B45;font-weight:700;font-size:14px}
"""
if "</style>" not in s:
    raise SystemExit("Stylesheet closing tag not found")
s = s.replace("</style>", css + "</style>", 1)

js = r"""
// Reversible progressive-reading experiment, restricted to morning adhkar.
let morningProgressiveShowCompleted = false;
const morningProgressiveOriginalIncrement = incrementDhikr;
function morningProgressiveUpdateToggle(){
  const cards = Array.from(document.querySelectorAll('.daily-card'));
  if (!cards.length) return;
  const completed = cards.filter(card => card.dataset.morningDone === '1').length;
  let toggle = document.getElementById('morningProgressiveToggle');
  if (!completed) { if (toggle) toggle.remove(); return; }
  if (!toggle) {
    toggle = document.createElement('button');
    toggle.type = 'button';
    toggle.id = 'morningProgressiveToggle';
    toggle.className = 'morning-progressive-toggle';
    toggle.onclick = function(){
      morningProgressiveShowCompleted = !morningProgressiveShowCompleted;
      document.querySelectorAll('.daily-card[data-morning-done="1"]').forEach(card => {
        card.classList.toggle('morning-progressive-hidden', !morningProgressiveShowCompleted);
      });
      morningProgressiveUpdateToggle();
    };
    cards[0].parentNode.insertBefore(toggle, cards[0]);
  }
  toggle.textContent = morningProgressiveShowCompleted
    ? 'إخفاء الأذكار المكتملة'
    : 'إظهار الأذكار المكتملة (' + completed + ')';
}
function incrementDhikr(id,i,target){
  morningProgressiveOriginalIncrement(id,i,target);
  if (id !== 'morning') return;
  const counter = document.getElementById('counter-morning-' + i);
  if (!counter || !String(counter.textContent).includes('مكتمل')) return;
  const card = counter.closest('.daily-card');
  if (!card || card.dataset.morningDone === '1') return;
  card.dataset.morningDone = '1';
  setTimeout(function(){
    if (!morningProgressiveShowCompleted) card.classList.add('morning-progressive-hidden');
    morningProgressiveUpdateToggle();
  }, 900);
}
"""
# Place after the app's existing script, immediately before its closing tag.
pos = s.rfind("</script>")
if pos < 0:
    raise SystemExit("Main script closing tag not found")
s = s[:pos] + js + "\n" + s[pos:]
p.write_text(s, encoding="utf-8")
print("Installed reversible progressive reading for morning adhkar only.")
