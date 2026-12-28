from pathlib import Path
import re

root = Path('app/src/main/assets')
index = root / 'index.html'
s = index.read_text(encoding='utf-8')

# Remove the redundant settings gear from the subpage header; keep the back arrow.
s, n = re.subn(r'<button class="iconbtn page-settings"[^>]*>.*?</button>', '', s, count=1, flags=re.S)
if n != 1:
    raise SystemExit(f'Expected one duplicate subpage settings gear, found {n}')

# Use a round, even cog at the far edge of the home header.
gear = '''<svg viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="24" r="15.5"/><circle cx="24" cy="24" r="7.2"/><path d="M24 2.5v5.5M24 40v5.5M2.5 24H8M40 24h5.5M8.8 8.8l3.9 3.9M35.3 35.3l3.9 3.9M39.2 8.8l-3.9 3.9M12.7 35.3l-3.9 3.9"/></svg>'''
pattern = r'(<button class="iconbtn home-settings"[^>]*>).*?(</button>)'
s, n = re.subn(pattern, lambda m: m.group(1) + gear + m.group(2), s, count=1, flags=re.S)
if n != 1:
    raise SystemExit(f'Expected one home settings button, found {n}')
s = s.replace('.top .home-settings svg{width:31px;height:31px;fill:none;stroke:var(--green);stroke-width:2.8;stroke-linecap:round;stroke-linejoin:round}', '.top .home-settings svg{width:34px;height:34px;fill:none;stroke:var(--green);stroke-width:2.8;stroke-linecap:round;stroke-linejoin:round}')
s = s.replace('.top .home-settings{width:42px;height:42px;padding:5px;display:grid;place-items:center}', '.top .home-settings{position:absolute;right:0;left:auto;width:42px;height:42px;padding:5px;display:grid;place-items:center}')

# Keep a real navigation stack so every back action returns one screen.
needle = "let currentPage='home';"
if needle not in s:
    raise SystemExit('currentPage declaration not found')
s = s.replace(needle, "let currentPage='home';let pageHistory=[];let suppressPageHistory=false;", 1)
needle = 'function openPage(id){'
if needle not in s:
    raise SystemExit('openPage function not found')
s = s.replace(needle, "function openPage(id){if(!suppressPageHistory&&id!==currentPage)pageHistory.push(currentPage);window.currentPage=id;", 1)
pattern = r'function goBack\(\)\{.*?\}\nfunction goHome\(\)\{'
replacement = "function goBack(){if(pageHistory.length){const target=pageHistory.pop();if(target==='home'){goHome();return;}suppressPageHistory=true;try{openPage(target)}finally{suppressPageHistory=false;}return;}goHome()}\nfunction goHome(){pageHistory=[];window.currentPage='home';"
s, n = re.subn(pattern, replacement, s, count=1, flags=re.S)
if n != 1:
    raise SystemExit('Could not safely replace goBack/goHome navigation block')
index.write_text(s, encoding='utf-8')

# Keep the admin overlay synchronized and prevent it from adding a false history step.
admin = root / 'admin.js'
a = admin.read_text(encoding='utf-8')
old = "window.openPage=id=>{if(id==='adminLock'){show(id,lock());return}if(id==='admin'){show(id,list());return}if(id==='adminEdit'){show(id,unlocked?editor():lock());return}oldOpen(id)};"
new = "window.openPage=id=>{if(id==='adminLock'){show(id,lock());return}if(id==='admin'){show(id,list());return}if(id==='adminEdit'){show(id,unlocked?editor():lock());return}oldOpen(id);window.currentPage=id};"
if old not in a:
    raise SystemExit('Admin openPage wrapper not found')
a = a.replace(old, new, 1)
old = "window.admClose=()=>{unlocked=false;window.openPage('settings')};"
new = "window.admClose=()=>{unlocked=false;suppressPageHistory=true;try{window.openPage('settings')}finally{suppressPageHistory=false}};"
if old not in a:
    raise SystemExit('Admin close handler not found')
a = a.replace(old, new, 1)
old = "window.goBack=()=>{if(window.currentPage==='adminEdit'){show('admin',list());return}if(['admin','adminLock'].includes(window.currentPage)){unlocked=false;window.openPage('settings');return}oldBack()};"
new = "window.goBack=()=>{if(window.currentPage==='adminEdit'){show('admin',list());return}if(['admin','adminLock'].includes(window.currentPage)){unlocked=false;suppressPageHistory=true;try{oldOpen('settings')}finally{suppressPageHistory=false}return}oldBack()};"
if old not in a:
    raise SystemExit('Admin back handler not found')
a = a.replace(old, new, 1)
admin.write_text(a, encoding='utf-8')
print('Removed duplicate gear, regularized home gear, and repaired page-by-page back navigation.')
