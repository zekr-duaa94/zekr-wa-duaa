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
gear = '''<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 8.25a3.75 3.75 0 1 0 0 7.5 3.75 3.75 0 0 0 0-7.5Z"/><path d="m19.4 15 .05.04a1.8 1.8 0 0 1-2.55 2.55l-.04-.05a1.8 1.8 0 0 0-3.06 1.27v.14a1.8 1.8 0 0 1-3.6 0v-.07a1.8 1.8 0 0 0-3.06-1.27l-.05.05a1.8 1.8 0 1 1-2.55-2.55l.05-.04a1.8 1.8 0 0 0-1.27-3.06H3.2a1.8 1.8 0 0 1 0-3.6h.07a1.8 1.8 0 0 0 1.27-3.06l-.05-.05a1.8 1.8 0 1 1 2.55-2.55l.04.05a1.8 1.8 0 0 0 3.06-1.27V1.3a1.8 1.8 0 0 1 3.6 0v.07a1.8 1.8 0 0 0 3.06 1.27l.05-.05a1.8 1.8 0 1 1 2.55 2.55l-.05.04a1.8 1.8 0 0 0 1.27 3.06h.14a1.8 1.8 0 0 1 0 3.6h-.07A1.8 1.8 0 0 0 19.4 15Z"/></svg>'''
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
s = s.replace(needle, "function openPage(id){document.querySelector('.top').style.display='none';const subpage=document.getElementById('subpage');if(subpage){subpage.classList.remove('dw-page-enter');void subpage.offsetWidth;subpage.classList.add('dw-page-enter')}if(!suppressPageHistory&&id!==currentPage)pageHistory.push(currentPage);window.currentPage=id;", 1)
# Hide the app brand/header inside subpages and use the current section name as the page heading.
title_anchor = "const title=document.getElementById('pageTitle'),content=document.getElementById('pageContent');"
title_code = "const title=document.getElementById('pageTitle'),content=document.getElementById('pageContent');const pageTitles={tasbih:'السبحة الإلكترونية',settings:'الإعدادات',favorites:'المفضلة',choose:'اختيار من الأذكار',addDhikr:'إضافة ذكر',float:'التذكير العائم',colors:'ضبط الأذكار والألوان',alarms:'منبه الأذكار',sound:'الصوت والتنبيهات',data:'حفظ التقدم والبيانات',about:'عن التطبيق',ruqya:'الرقية الشرعية',dailyWird:'وِرد تسبيحك اليومي',dailyAchievements:'إنجازاتك مع الذكر'};title.textContent=pageTitles[id]||(pages[id]&&pages[id][0])||'';"
if title_anchor not in s:
    raise SystemExit('Page title anchor not found')
s = s.replace(title_anchor,title_code,1)
open_start=s.index('function openPage(id){')
open_end=s.index('\nfunction goBack()',open_start)
open_block=s[open_start:open_end]
open_block=open_block.replace("title.textContent='';","title.textContent=pageTitles[id]||(pages[id]&&pages[id][0])||'';")
s=s[:open_start]+open_block+s[open_end:]
s = s.replace("function goHome(){pageHistory=[];window.currentPage='home';", "function goHome(){document.querySelector('.top').style.display='';pageHistory=[];window.currentPage='home';",1)
s = s.replace('</style>', '@keyframes dwPageDrop{from{opacity:.75;transform:translateY(-22px)}to{opacity:1;transform:translateY(0)}}#subpage.dw-page-enter{animation:dwPageDrop .28s ease-out both}'+ '</style>');
pattern = r'function goBack\(\)\{.*?\}\nfunction goHome\(\)\{'
replacement = "function goBack(){if(pageHistory.length){const target=pageHistory.pop();if(target==='home'){goHome();return;}suppressPageHistory=true;try{openPage(target)}finally{suppressPageHistory=false;}return;}goHome()}\nfunction goHome(){document.querySelector('.top').style.display='';pageHistory=[];window.currentPage='home';"
s, n = re.subn(pattern, replacement, s, count=1, flags=re.S)
if n != 1:
    raise SystemExit('Could not safely replace goBack/goHome navigation block')

# Pin the two home-header controls to opposite edges so they can never sit beside each other.
s = s.replace('</style>', '.top{position:relative!important;display:block!important;min-height:46px!important}.top .brand{position:absolute!important;left:0!important;right:auto!important;top:50%!important;transform:translateY(-50%)!important;margin:0!important;text-align:left!important;direction:rtl!important}.top .home-settings{position:absolute!important;right:0!important;left:auto!important;top:50%!important;transform:translateY(-50%)!important;margin:0!important;width:42px!important;height:42px!important;display:grid!important;place-items:center!important}.top .home-settings svg{display:block!important;width:28px!important;height:28px!important;fill:none!important;stroke:var(--green)!important;stroke-width:1.9!important;stroke-linecap:round!important;stroke-linejoin:round!important}'+ '</style>');

# The shared brand title must be dark on the beige settings screen, while remaining ivory on home.
s = s.replace('</style>', 'body:has(#settings:not(.hidden)) .top .brand,.app:has(#settings:not(.hidden)) .top .brand{color:#315B45!important}'+ '</style>');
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
