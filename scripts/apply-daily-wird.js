const fs=require('fs');
const path='app/src/main/assets/index.html';
let s=fs.readFileSync(path,'utf8');
const adhkar=["سبحان الله","الحمد لله","لا إله إلا الله","الله أكبر","لا حول ولا قوة إلا بالله العلي العظيم","سبحان الله وبحمده سبحان الله العظيم","سبحان الله وبحمده عدد خلقه ورضا نفسه وزنة عرشه ومداد كلماته","أستغفر الله العظيم الذي لا إله إلا هو الحي القيوم وأتوب إليه","اللهم صل على سيدنا محمد وعلى آله وصحبه أجمعين","لا إله إلا الله وحده لا شريك له له الملك وله الحمد وهو على كل شيء قدير"];
const pageVars="const title=document.getElementById('pageTitle'),content=document.getElementById('pageContent');";
if(!s.includes("function openPage(id){")||!s.includes(pageVars))throw new Error('openPage hook not found');
if(!s.includes("وِرد تسبيحك اليومي"))throw new Error('Home daily-wird tile not found');
const css=`
.daily-wird-wrap{direction:rtl;color:#315B45;padding-bottom:18px}
.dw-head{background:#3D694F;color:#FFFEFA;border:1px solid #D8C39B;border-radius:18px;padding:15px 14px;text-align:center;margin:4px 0 13px}
.dw-head-title{font-size:21px;font-weight:800;color:#F4D99A}.dw-head-sub{font-size:13px;margin-top:5px;color:#FFFEFA}
.dw-progress{height:8px;border-radius:20px;background:#DCD4C6;overflow:hidden;margin:11px 0 5px}.dw-progress>span{display:block;height:100%;background:#D8B875;border-radius:20px}
.dw-progress-label{font-size:12px;color:#F4D99A}
.dw-current{background:#F3EBDD;border:1px solid #D8C39B;border-radius:19px;padding:17px 14px;text-align:center}
.dw-current-kicker{font-size:13px;color:#7E786C}.dw-current-text{font-size:23px;line-height:1.9;font-weight:800;color:#315B45;margin:9px 0}
.dw-number{font-size:35px;font-weight:800;color:#315B45;line-height:1.25}.dw-target{font-size:12px;color:#7E786C;margin-top:2px}
.dw-tap{display:flex;align-items:center;justify-content:center;flex-direction:column;width:130px;height:130px;border-radius:50%;border:3px solid #D8C39B;background:#315B45;color:#F4D99A;margin:14px auto 4px;font-weight:800;font-size:18px;transition:transform .09s ease}
.dw-tap:active{transform:scale(.985)}
.dw-item-text{font-size:14px!important}
@keyframes dwPageDrop{from{opacity:.75;transform:translateY(-22px)}to{opacity:1;transform:translateY(0)}}
#subpage.dw-page-enter{animation:dwPageDrop .28s ease-out both}
.dw-list{margin-top:15px;background:#FFFEFA;border:1px solid #D8C39B;border-radius:18px;padding:13px 11px}
.dw-list-title{font-size:16px;font-weight:800;color:#315B45;margin:0 2px 10px}
.dw-item{display:flex;align-items:center;gap:9px;padding:10px 8px;border-radius:12px;margin:5px 0;background:#F7F3EB;border:1px solid transparent}
.dw-item.active{background:#E9EFE7;border-color:#B9C9B7}.dw-item.done{background:#F1F2EC}
.dw-num{width:27px;height:27px;flex:none;border-radius:50%;display:grid;place-items:center;background:#E6D9C2;color:#315B45;font-size:12px;font-weight:800}
.dw-item.active .dw-num,.dw-item.done .dw-num{background:#315B45;color:#F4D99A}
.dw-item-text{flex:1;min-width:0;font-size:13px;line-height:1.7;color:#315B45;font-weight:650}.dw-item-count{white-space:nowrap;font-size:11px;color:#756F64;font-weight:700}
.dw-summary{display:grid;grid-template-columns:1fr 1fr;gap:9px;margin-top:13px}
.dw-stat{background:#3D694F;border:1px solid #D8C39B;border-radius:15px;padding:12px 8px;text-align:center;color:#FFFEFA}
.dw-stat strong{display:block;color:#F4D99A;font-size:22px}.dw-stat span{font-size:11px}
.dw-ach-link{display:block;width:100%;margin-top:11px;padding:12px;border-radius:13px;border:1px solid #D8C39B;background:#F3EBDD;color:#315B45;font-weight:800;font-size:14px}
.dw-journey{margin-top:12px;padding:14px 15px;background:#F3EBDD;border:1px solid #D8C39B;border-radius:16px;color:#315B45;text-align:right}.dw-journey-title{font-weight:800;font-size:15px;margin-bottom:5px}.dw-journey-total{font-size:24px;font-weight:900;color:#315B45}.dw-journey-note{font-size:11px;color:#756F64;margin-top:3px}
.dw-complete-overlay{position:fixed;inset:0;background:#173324b8;z-index:99999;display:flex;align-items:center;justify-content:center;padding:22px}
.dw-complete-card{width:100%;max-width:330px;background:#FFFEFA;border:2px solid #D8C39B;border-radius:21px;padding:23px 18px;text-align:center;color:#315B45;box-shadow:0 12px 40px #0003}
.dw-complete-card h3{color:#315B45;font-size:22px;margin:0 0 9px}.dw-complete-card p{line-height:1.9;font-size:14px}
.dw-complete-card button{background:#315B45;color:#FFFEFA;border-radius:12px;padding:11px 26px;font-weight:800;margin-top:7px}
.dw-achievements{direction:rtl}.dw-achievement-card{background:#F3EBDD;border:1px solid #D8C39B;border-radius:17px;padding:15px;margin:11px 0;color:#315B45}
.dw-achievement-card strong{display:block;font-size:18px;margin-bottom:6px}.dw-achievement-count{font-size:28px;font-weight:800;color:#315B45}
`;
if(!s.includes('.daily-wird-wrap'))s=s.replace('</style>',css+'</style>');
const js=`
var dailyWirdTexts=${JSON.stringify(adhkar)};
var dailyWirdStorageKey='zekr_daily_wird_v1';
function dailyWirdToday(){var d=new Date();return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')}
function dailyWirdLoad(){var st;try{st=JSON.parse(localStorage.getItem(dailyWirdStorageKey)||'null')}catch(e){st=null}if(!st||typeof st!=='object')st={day:dailyWirdToday(),counts:Array(10).fill(0),totalCount:0,completedWirds:0,lastCompletedDay:''};if(!Array.isArray(st.counts)||st.counts.length!==10)st.counts=Array(10).fill(0);st.counts=st.counts.map(n=>Math.max(0,Math.min(100,Number(n)||0)));st.totalCount=Math.max(0,Number(st.totalCount)||0);st.completedWirds=Math.max(0,Number(st.completedWirds)||0);if(st.day!==dailyWirdToday()){st.day=dailyWirdToday();st.counts=Array(10).fill(0)}return st}
var dailyWirdState=dailyWirdLoad();
function dailyWirdSave(){try{localStorage.setItem(dailyWirdStorageKey,JSON.stringify(dailyWirdState))}catch(e){}}
function dailyWirdCurrent(){return dailyWirdState.counts.findIndex(n=>n<100)}
function dailyWirdRender(){dailyWirdState=dailyWirdLoad();dailyWirdSave();var total=dailyWirdState.counts.reduce((a,b)=>a+b,0),idx=dailyWirdCurrent(),finished=idx<0,percent=Math.round(total/1000*100),current=finished?'أتممت وردك اليومي':dailyWirdTexts[idx],count=finished?100:dailyWirdState.counts[idx];var items=dailyWirdTexts.map((t,i)=>{var n=dailyWirdState.counts[i],done=n>=100,active=!finished&&i===idx;return '<div class="dw-item '+(active?'active ':'')+(done?'done':'')+'" id="dw-item-'+i+'"><span class="dw-num">'+(done?'✓':i+1)+'</span><span class="dw-item-text">'+t+'</span><span class="dw-item-count" id="dw-item-count-'+i+'">'+n+' / 100</span></div>'}).join('');return '<div class="daily-wird-wrap"><div class="dw-head"><div class="dw-head-sub">عشرة أذكار • مائة مرة لكل ذكر</div><div class="dw-progress"><span id="dw-progress-fill" style="width:'+percent+'%"></span></div><div class="dw-progress-label" id="dw-progress-label">'+total.toLocaleString('en-US')+' من 1,000 تسبيحة • '+percent+'%</div></div><section class="dw-current"><div class="dw-current-kicker" id="dw-current-kicker">'+(finished?'ما شاء الله، اكتمل ورد اليوم':'الذكر '+(idx+1)+' من 10')+'</div><div class="dw-current-text" id="dw-current-text">'+current+'</div><div class="dw-number" id="dw-number">'+count.toLocaleString('en-US')+'</div><div class="dw-target" id="dw-target">من 100 تسبيحة</div><button class="dw-tap" id="dw-tap" '+(finished?'disabled':'onclick="incrementDailyWird()"')+'>'+(finished?'مكتمل ✓':'سبّح الآن')+'</button></section><section class="dw-list"><div class="dw-list-title">أذكار الورد</div>'+items+'</section><div class="dw-summary"><div class="dw-stat"><strong id="dw-total-count">'+dailyWirdState.totalCount.toLocaleString('en-US')+'</strong><span>إجمالي تسبيحات الورد منذ البداية</span></div><div class="dw-stat"><strong>'+dailyWirdState.completedWirds.toLocaleString('en-US')+'</strong><span>الأوراد المكتملة</span></div></div><button class="dw-ach-link" onclick="openPage(\\'dailyAchievements\\')">عرض إنجازاتك ←</button></div>'}
function incrementDailyWird(){dailyWirdState=dailyWirdLoad();var idx=dailyWirdCurrent();if(idx<0){dailyWirdShowCompletion();return}dailyWirdState.counts[idx]=Math.min(100,dailyWirdState.counts[idx]+1);dailyWirdState.totalCount++;var complete=dailyWirdState.counts.every(n=>n>=100);if(complete&&dailyWirdState.lastCompletedDay!==dailyWirdToday()){dailyWirdState.completedWirds++;dailyWirdState.lastCompletedDay=dailyWirdToday()}dailyWirdSave();var next=dailyWirdCurrent();if(next!==idx||complete){var content=document.getElementById('pageContent');if(content)content.innerHTML=dailyWirdRender()}else{var n=dailyWirdState.counts[idx],total=dailyWirdState.counts.reduce((a,b)=>a+b,0),percent=Math.round(total/1000*100);var number=document.getElementById('dw-number'),itemCount=document.getElementById('dw-item-count-'+idx),fill=document.getElementById('dw-progress-fill'),label=document.getElementById('dw-progress-label'),grand=document.getElementById('dw-total-count');if(number)number.textContent=n.toLocaleString('en-US');if(itemCount)itemCount.textContent=n+' / 100';if(fill)fill.style.width=percent+'%';if(label)label.textContent=total.toLocaleString('en-US')+' من 1,000 تسبيحة • '+percent+'%';if(grand)grand.textContent=dailyWirdState.totalCount.toLocaleString('en-US');}if(complete)dailyWirdShowCompletion()}
function dailyWirdShowCompletion(){var old=document.getElementById('dailyWirdCompletion');if(old)old.remove();var duas=['اللهم تقبل ذكري واجعله خالصًا لوجهك الكريم','اللهم أعني على ذكرك وشكرك وحسن عبادتك','اللهم اجعل قلبي عامرًا بذكرك ولساني رطبًا بحمدك','اللهم اجعل هذا الورد نورًا لقلبك وسببًا لرضاك'];var dua=duas[(dailyWirdState.completedWirds-1+duas.length)%duas.length];var el=document.createElement('div');el.id='dailyWirdCompletion';el.className='dw-complete-overlay';el.innerHTML='<div class="dw-complete-card"><h3>ما شاء الله، أتممت وردك اليومي</h3><p>أحسنت، جعلت لسانك عامرًا بذكر الله، فلا تجعل هذا الورد آخر عهدك بالذكر، واجعل ذكر الله رفيق يومك دائمًا.</p><p>نسأل الله أن يتقبل منك، ويجعل ذكرك نورًا لقلبك وطمأنينة لروحك.</p><p>'+dua+'</p><button onclick="document.getElementById(\\'dailyWirdCompletion\\').remove()">الحمد لله</button></div>';document.body.appendChild(el)}
function dailyWirdAchievementsHTML(){dailyWirdState=dailyWirdLoad();dailyWirdSave();return '<div class="dw-achievements"><div class="dw-head"><div class="dw-head-sub">كل ورد أتممته خطوة جميلة في رحلتك مع الذكر</div></div><div class="dw-achievement-card"><strong>الأوراد المكتملة</strong><div class="dw-achievement-count">'+dailyWirdState.completedWirds.toLocaleString('en-US')+'</div><span>عدد المرات التي أتممت فيها الورد اليومي كاملًا</span></div><div class="dw-achievement-card"><strong>إجمالي تسبيحات الورد</strong><div class="dw-achievement-count">'+dailyWirdState.totalCount.toLocaleString('en-US')+'</div><span>عداد تراكمي مستقل لا يُصفّر مع بداية يوم جديد</span></div><button class="dw-ach-link" onclick="openPage(\\'dailyWird\\')">العودة إلى ورد التسبيح ←</button></div>'}
`;
if(!s.includes('var dailyWirdTexts'))s=s.replace("function openPage(id){",js+"\nfunction openPage(id){");
s=s.replace(pageVars,pageVars+"if(id==='dailyWird'){title.textContent='وِرد تسبيحك اليومي';content.innerHTML=dailyWirdRender();return;}if(id==='dailyAchievements'){title.textContent='إنجازاتك مع الذكر';content.innerHTML=dailyWirdAchievementsHTML();return;}");
function routeTile(label,marker,expected,target){
 const labelAt=s.indexOf(label);
 if(labelAt<0)throw new Error('Home tile label not found: '+label);
 const markerAt=s.lastIndexOf(marker,labelAt);
 const quote=String.fromCharCode(39);
 const route='onclick="openPage('+quote+expected+quote+')"';
 const routeAt=s.lastIndexOf(route,labelAt);
 if(markerAt<0||routeAt<markerAt)throw new Error('Home tile route not found: '+label);
 const replacement='onclick="openPage('+quote+target+quote+')"';
 s=s.slice(0,routeAt)+replacement+s.slice(routeAt+route.length);
}
routeTile('السبحة الإلكترونية</button>','<button class="tile"','tasbih','tasbih');
routeTile('وِرد تسبيحك اليومي</span></button>','<button class="tile bottom-tile"','tasbih','dailyWird');
s=s.replace('الإصدار 1.2.0','الإصدار 1.4.5');
fs.writeFileSync(path,s,'utf8');
console.log('Daily wird and achievements integrated');
