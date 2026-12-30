from pathlib import Path
p=Path('app/src/main/assets/index.html')
s=p.read_text(encoding='utf-8')
def rep(a,b,label):
 global s
 if a not in s: raise SystemExit('Missing '+label)
 s=s.replace(a,b,1)
# Header: keep existing approved SVG, place app name right and real settings cog left.
rep('.top .brand{position:absolute!important;left:0!important;right:auto!important;top:50%!important;transform:translateY(-50%)!important;margin:0!important;text-align:left!important;direction:rtl!important}',
    '.top .brand{position:absolute!important;right:0!important;left:auto!important;top:50%!important;transform:translateY(-50%)!important;margin:0!important;text-align:right!important;direction:rtl!important}','brand')
rep('.top .home-settings{position:absolute!important;right:0!important;left:auto!important;top:50%!important;transform:translateY(-50%)!important;margin:0!important;width:42px!important;height:42px!important;display:grid!important;place-items:center!important}',
    '.top .home-settings{position:absolute!important;left:0!important;right:auto!important;top:50%!important;transform:translateY(-50%)!important;margin:0!important;width:42px!important;height:42px!important;display:grid!important;place-items:center!important}','gear')
# Swap destinations while preserving the tiles and their original artwork.
a='<button class="tile" onclick="openPage(\'tasbih\')"><span class="ico"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5"'
if a not in s: raise SystemExit('Main tasbih tile missing')
i=s.index(a); j=s.index('</button>',i)+9
s=s[:i]+s[i:j].replace("openPage('tasbih')","openPage('dailyWird')",1)+s[j:]
a='<button class="tile bottom-tile" onclick="openPage(\'dailyWird\')">'
if a not in s: raise SystemExit('Bottom wird tile missing')
i=s.index(a); j=s.index('</button>',i)+9
s=s[:i]+s[i:j].replace("openPage('dailyWird')","openPage('tasbih')",1)+s[j:]
# Swap the complete tile contents as well as their destinations, so each label/icon matches its new position.
main_icon='<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="2"/><path d="M12 3.5v2m8.5 6.5h-2"/>'
wird_icon='<rect x="5" y="3" width="14" height="18" rx="2"/><path d="m8 9 1.5 1.5L12 8m1 2h3m-8 5 1.5 1.5L12 13m1 2h3"/>'
if main_icon not in s or wird_icon not in s: raise SystemExit('Tasbih/wird tile artwork not found')
s=s.replace(main_icon,'__TILE_ICON_SWAP__',1).replace(wird_icon,main_icon,1).replace('__TILE_ICON_SWAP__',wird_icon,1)
s=s.replace('>السبحة الإلكترونية</button>','>وِرد تسبيحك اليومي</button>',1)
s=s.replace('<span>وِرد تسبيحك اليومي</span></button></div><button class="share"', '<span>السبحة الإلكترونية</span></button></div><button class="share"',1)
# Notice link and full separate notice page.
rep('</style>','.dw-notice-link{display:flex;align-items:center;justify-content:center;gap:8px;width:100%;padding:8px 12px;margin:0 0 10px;background:#3D694F;color:#F4D99A;border:1px solid #D8C39B;border-radius:11px;font-weight:800;font-size:14px}.dw-notice-link svg{width:17px;height:17px;stroke:currentColor;fill:none;stroke-width:2}.section-view-settings{background:#FFFEFA;border:1px solid #D8C39B;border-radius:13px;padding:10px 12px;margin:0 0 12px;color:#315B45}.section-view-settings summary{font-weight:800;cursor:pointer}.section-view-controls{padding-top:10px}.section-view-controls label{display:block;font-size:12px;font-weight:700;margin:9px 0 5px}.section-view-controls .goal{font-size:12px;padding:7px 4px;min-height:34px}.daily-wird-wrap:has(.daily-header){background:var(--section-bg,#FFFEFA);border-radius:16px;padding:8px}.daily-wird-wrap .daily-card{background:var(--section-bg,#FFFEFA)}.daily-wird-wrap .daily-card .dhikr{font-family:var(--section-font,Tahoma),serif;font-size:var(--section-size,19px);font-weight:var(--section-weight,700)}.dw-notice-link{font-size:17px!important;font-weight:800!important;padding:10px 14px!important}.dw-notice-link span{font-size:16px!important;font-weight:800!important}.dw-head-sub{font-size:16px!important;font-weight:800!important}.dw-stat span{font-size:13px!important;font-weight:800!important;line-height:1.6!important}.dw-achievement-card strong{font-size:19px!important;font-weight:800!important}.dw-current[style*=\"text-align:right\"]{font-size:16px!important;line-height:2.1!important}.dw-current[style*=\"text-align:right\"] p{font-size:16px!important;line-height:2.1!important}.dw-item-text{font-size:15px!important}.dw-complete-card h3{font-size:23px!important}.dw-complete-card p{font-size:16px!important;line-height:2.05!important}</style>','notice and section readability css')
notice="""function dailyWirdNoticeHTML(){return '<div class="daily-wird-wrap"><div class="dw-head"><div class="dw-head-title">تنويه هام</div></div><div class="dw-current" style="text-align:right;line-height:2;font-size:14px"><p>هذا الورد اليومي وُضع للتشجيع على ذكر الله، والمداومة عليه، وتنظيم الأذكار خلال اليوم.</p><p>الأعداد المحددة لكل ذكر هي أعداد اختيرت للتنظيم والتشجيع فقط، وليست أعدادًا ثابتة أو واردة عن النبي ﷺ، ولا ننسب إليها فضلًا مخصوصًا.</p><p>وإذا كنت لا ترغب في الالتزام بعدد معين، فيمكنك الانتقال إلى قسم السبحة الإلكترونية واختيار وضع «مفتوح»، لتسبّح بالعدد الذي تريده دون التقيد بعدد محدد.</p><p>فالمقصود هو الإكثار من ذكر الله، ودوام الصلة به، وابتغاء مرضاته، وليس مجرد إتمام الأعداد.</p><p>تقبّل الله ذكرك، وجعل لسانك عامرًا بذكره.</p></div></div>'}"""
rep('function dailyWirdAchievementsHTML(){',notice+'\nfunction dailyWirdAchievementsHTML(){','notice renderer')
rep('return \'<div class="daily-wird-wrap"><div class="dw-head"><div class="dw-head-sub">عشرة أذكار • مائة مرة لكل ذكر</div>',
    'return \'<div class="daily-wird-wrap"><button class="dw-notice-link" onclick="openPage(\\\'dailyWirdNotice\\\')"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 11v5m0-8h.01"/></svg><span>تنويه هام</span><span>‹</span></button><div class="dw-head"><div class="dw-head-sub">عشرة أذكار • مائة مرة لكل ذكر</div>','notice placement')
rep("dailyAchievements:'إنجازاتك مع الذكر'","dailyAchievements:'إنجازاتك مع الذكر',dailyWirdNotice:'تنويه هام'","notice title")
rep("if(id==='dailyAchievements'){title.textContent='إنجازاتك مع الذكر';content.innerHTML=dailyWirdAchievementsHTML();return;}",
    "if(id==='dailyAchievements'){title.textContent='إنجازاتك مع الذكر';content.innerHTML=dailyWirdAchievementsHTML();return;}if(id==='dailyWirdNotice'){title.textContent='تنويه هام';content.innerHTML=dailyWirdNoticeHTML();return;}","notice route")
# Reset real scroll containers on entry, rather than merely animating the page.
rep("if(id==='dailyWird'){title.textContent='وِرد تسبيحك اليومي';content.innerHTML=dailyWirdRender();return;}",
    "if(id==='dailyWird'){title.textContent='وِرد تسبيحك اليومي';content.innerHTML=dailyWirdRender();requestAnimationFrame(()=>{window.scrollTo(0,0);const sub=document.getElementById('subpage'),pc=document.getElementById('pageContent');if(sub)sub.scrollTop=0;if(pc)pc.scrollTop=0;});return;}","scroll top")
# Short-circuit inner electronic tasbih navigation; second back exits to home.
rep('function goBack(){',"function goBack(){if(['choose','addDhikr'].includes(currentPage)){suppressPageHistory=true;try{openPage('tasbih')}finally{suppressPageHistory=false;}pageHistory=pageHistory.filter(x=>!['tasbih','choose','addDhikr'].includes(x));return;}if(currentPage==='dailyWirdNotice'){suppressPageHistory=true;try{openPage('dailyWird')}finally{suppressPageHistory=false;}if(pageHistory.length)pageHistory.pop();return;}",'back routing')
# General settings should contain no font/color customization.
rep("function settingsHTML(){return `<div class=\"setting\" onclick=\"openPage('colors')\">ضبط الأذكار والألوان <span>›</span></div><div class=\"setting\" onclick=\"openPage('alarms')\">",
    "function settingsHTML(){return `<div class=\"setting\" onclick=\"openPage('alarms')\">",'global colors setting')
# Independent local presentation controls for the four adhkar sections.
prefs="""var adhkarViewPrefs={};try{adhkarViewPrefs=JSON.parse(localStorage.getItem('adhkarViewPrefs')||'{}')||{}}catch(e){}function saveAdhkarViewPrefs(){localStorage.setItem('adhkarViewPrefs',JSON.stringify(adhkarViewPrefs))}function sectionViewHTML(id){var p=adhkarViewPrefs[id]||{bg:'#FFFEFA',font:'Tahoma',size:19,contrast:false};return '<details class="section-view-settings"><summary>تخصيص عرض الأذكار</summary><div class="section-view-controls"><label>لون الخلفية</label><div class="goals"><button class="goal" onclick="setSectionView(\\''+id+'\\',\\'bg\\',\\'#FFFEFA\\')">عاجي</button><button class="goal" onclick="setSectionView(\\''+id+'\\',\\'bg\\',\\'#F3EBDD\\')">بيج</button><button class="goal" onclick="setSectionView(\\''+id+'\\',\\'bg\\',\\'#EEF1E9\\')">أخضر فاتح</button></div><label>نوع الخط</label><div class="goals"><button class="goal" onclick="setSectionView(\\''+id+'\\',\\'font\\',\\'Tahoma\\')">واضح</button><button class="goal" onclick="setSectionView(\\''+id+'\\',\\'font\\',\\'Arial\\')">بسيط</button><button class="goal" onclick="setSectionView(\\''+id+'\\',\\'font\\',\\'serif\\')">نسخي</button></div><label>حجم الخط</label><div class="goals"><button class="goal" onclick="setSectionView(\\''+id+'\\',\\'size\\',-1)">−</button><button class="goal" disabled>'+p.size+'px</button><button class="goal" onclick="setSectionView(\\''+id+'\\',\\'size\\',1)">＋</button></div><button class="goal" style="width:100%;margin-top:8px" onclick="setSectionView(\\''+id+'\\',\\'contrast\\',!'+!!p.contrast+')">'+(p.contrast?'إلغاء وضوح النص':'زيادة وضوح النص')+'</button></div></details>'}function setSectionView(id,key,value){var p=adhkarViewPrefs[id]||{bg:'#FFFEFA',font:'Tahoma',size:19,contrast:false};if(key==='size')p.size=Math.max(16,Math.min(28,(Number(p.size)||19)+value));else p[key]=value;adhkarViewPrefs[id]=p;saveAdhkarViewPrefs();var el=document.getElementById('pageContent');if(el)el.innerHTML=dailyDhikrHTML(id)}"""
rep('function dailyDhikrHTML(id){',prefs+'\nfunction dailyDhikrHTML(id){','section settings code')
rep("return '<div class=\"daily-header\">'+icons[id]+'<div class=\"daily-title\">'+p[0]+'</div><div class=\"daily-subtitle\">'+subtitles[id]+'</div></div>'+cards+",
    "var vp=adhkarViewPrefs[id]||{bg:'#FFFEFA',font:'Tahoma',size:19,contrast:false};return '<div class=\"daily-wird-wrap\" style=\"--section-bg:'+vp.bg+';--section-font:'+vp.font+';--section-size:'+vp.size+'px;--section-weight:'+(vp.contrast?'800':'700')+'\"><div class=\"daily-header\">'+icons[id]+'<div class=\"daily-title\">'+p[0]+'</div><div class=\"daily-subtitle\">'+subtitles[id]+'</div></div>'+sectionViewHTML(id)+cards+",'section controls placement')
# Midnight reset based on device-local date, including while the page remains open.
midnight="function checkDailyWirdDay(){var today=dailyWirdToday();if(dailyWirdState.day!==today){dailyWirdState.day=today;dailyWirdState.counts=Array(10).fill(0);dailyWirdSave();if(window.currentPage==='dailyWird'){var c=document.getElementById('pageContent');if(c)c.innerHTML=dailyWirdRender()}}}setInterval(checkDailyWirdDay,15000);document.addEventListener('visibilitychange',function(){if(!document.hidden)checkDailyWirdDay()});"
rep('function dailyWirdCurrent(){',midnight+'\nfunction dailyWirdCurrent(){','midnight reset')
s=s.replace('الإصدار 1.4.5','الإصدار 1.4.7').replace('الإصدار 1.4.6','الإصدار 1.4.7')
for x in ['تنويه هام','function dailyWirdNoticeHTML()','function checkDailyWirdDay()','function sectionViewHTML(id)']:
 if x not in s: raise SystemExit('Validation missing '+x)
p.write_text(s,encoding='utf-8')
print('Approved follow-up patches applied')
