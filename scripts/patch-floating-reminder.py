from pathlib import Path

java = Path('app/src/main/java/com/dhikr/waduaa/FloatingReminderService.java')
s = java.read_text(encoding='utf-8')
s = s.replace('import android.view.Gravity;\n', 'import android.view.Gravity;\nimport android.view.MotionEvent;\nimport org.json.JSONArray;\nimport java.util.ArrayList;\nimport java.util.Random;\n')
s = s.replace(
    '    private long intervalMs = 60L * 60L * 1000L;\n',
    '    private long intervalMs = 60L * 60L * 1000L;\n'
    '    private int savedX = 8;\n'
    '    private int savedY = 72;\n'
    '    private Runnable driftRunnable;\n'
    '    private int driftDx = 1;\n'
    '    private int driftDy = 1;\n'
    '    private boolean userDragging = false;\n'
    '    private final ArrayList<String> reminderTexts = new ArrayList<>();\n'
    '    private int lastReminderIndex = -1;\n'
    '    private final Random reminderRandom = new Random();\n'
)
s = s.replace(
    '            dhikrText = prefs.getString(KEY_TEXT, dhikrText);\n',
    '            dhikrText = prefs.getString(KEY_TEXT, dhikrText);\n            loadReminderTexts(dhikrText);\n'
)
s = s.replace(
    '            intervalMs = Math.max(15, prefs.getInt(KEY_INTERVAL, 60)) * 60L * 1000L;\n',
    '            intervalMs = Math.max(15, prefs.getInt(KEY_INTERVAL, 60)) * 60L * 1000L;\n'
    '            savedX = prefs.getInt("position_x", 8); savedY = prefs.getInt("position_y", 72);\n'
)
s = s.replace(
    '            if (incoming != null && !incoming.trim().isEmpty()) dhikrText = incoming;\n',
    '            if (incoming != null && !incoming.trim().isEmpty()) dhikrText = incoming;\n'
    '            loadReminderTexts(dhikrText);\n'
)
s = s.replace(
    '            intervalMs = Math.max(15, minutes) * 60L * 1000L;\n',
    '            intervalMs = Math.max(15, minutes) * 60L * 1000L;\n'
    '            savedX = prefs.getInt("position_x", 8); savedY = prefs.getInt("position_y", 72);\n'
)
s = s.replace('        pill.setText(dhikrText);', '        pill.setText(nextReminderText());')
s = s.replace('        pill.setTextColor(Color.WHITE);', '        pill.setTextColor(Color.rgb(49, 91, 69));')
s = s.replace(
    '        background.setColor(Color.rgb(49, 91, 69));',
    '        background.setColor(Color.rgb(243, 235, 221));\n'
    '        background.setStroke(dp(1), Color.rgb(182, 154, 120));'
)
s = s.replace('        pill.setOnClickListener(v -> dismissFloatingReminder());\n', '')
s = s.replace(
    '        params.gravity = Gravity.TOP | Gravity.RIGHT;\n'
    '        params.x = dp(8);\n'
    '        params.y = dp(72);',
    '        params.gravity = Gravity.TOP | Gravity.RIGHT;\n'
    '        params.x = dp(savedX);\n'
    '        params.y = dp(savedY);'
)
needle = '        floatingView = pill;\n        try { windowManager.addView(floatingView, params); }'
replacement = """        floatingView = pill;
        pill.setOnTouchListener(new View.OnTouchListener() {
            private float downRawX, downRawY;
            private int startX, startY;
            @Override public boolean onTouch(View v, MotionEvent event) {
                if (event.getAction() == MotionEvent.ACTION_DOWN) {
                    userDragging = true;
                    downRawX = event.getRawX(); downRawY = event.getRawY();
                    startX = params.x; startY = params.y; return true;
                }
                if (event.getAction() == MotionEvent.ACTION_MOVE) {
                    params.x = Math.max(0, startX - (int)(event.getRawX() - downRawX));
                    params.y = Math.max(0, startY + (int)(event.getRawY() - downRawY));
                    try { windowManager.updateViewLayout(pill, params); } catch (Exception ignored) { }
                    return true;
                }
                if (event.getAction() == MotionEvent.ACTION_UP) {
                    userDragging = false;
                    savedX = params.x; savedY = params.y;
                    getSharedPreferences(PREFS, MODE_PRIVATE).edit()
                        .putInt("position_x", savedX).putInt("position_y", savedY).apply();
                    return true;
                }
                return true;
            }
        });
        try { windowManager.addView(floatingView, params); }"""
if needle not in s:
    raise SystemExit('Could not locate overlay attachment point')
s = s.replace(needle, replacement)
s = s.replace(
    '        handler.postDelayed(hideRunnable, 15_000L);',
    """        driftRunnable = new Runnable() {
            @Override public void run() {
                if (floatingView == null) return;
                if (!userDragging) {
                    int maxX = Math.max(0, getResources().getDisplayMetrics().widthPixels - params.width);
                    int maxY = Math.max(dp(24), getResources().getDisplayMetrics().heightPixels - dp(120));
                    params.x += dp(3) * driftDx;
                    params.y += dp(3) * driftDy;
                    if (params.x <= 0 || params.x >= maxX) driftDx *= -1;
                    if (params.y <= dp(24) || params.y >= maxY) driftDy *= -1;
                    params.x = Math.max(0, Math.min(maxX, params.x));
                    params.y = Math.max(dp(24), Math.min(maxY, params.y));
                    try { windowManager.updateViewLayout(floatingView, params); } catch (Exception ignored) { }
                }
                handler.postDelayed(this, 250L);
            }
        };
        handler.postDelayed(driftRunnable, 250L);
        handler.postDelayed(hideRunnable, 3_000L);"""
)
methods = """
    private void loadReminderTexts(String raw) {
        reminderTexts.clear();
        lastReminderIndex = -1;
        if (raw != null) {
            String value = raw.trim();
            if (value.startsWith("[")) {
                try {
                    JSONArray array = new JSONArray(value);
                    for (int i = 0; i < array.length(); i++) {
                        String item = array.optString(i, "").trim();
                        if (!item.isEmpty() && !reminderTexts.contains(item)) reminderTexts.add(item);
                    }
                } catch (Exception ignored) { }
            } else if (!value.isEmpty()) {
                reminderTexts.add(value);
            }
        }
        if (reminderTexts.isEmpty()) reminderTexts.add("سُبْحَانَ اللَّهِ وَبِحَمْدِهِ");
    }

    private String nextReminderText() {
        if (reminderTexts.isEmpty()) return dhikrText;
        if (reminderTexts.size() == 1) return reminderTexts.get(0);
        int next;
        do { next = reminderRandom.nextInt(reminderTexts.size()); }
        while (next == lastReminderIndex);
        lastReminderIndex = next;
        return reminderTexts.get(next);
    }

"""
s = s.replace('    private void dismissFloatingReminder() {', methods + '    private void dismissFloatingReminder() {')
s = s.replace(
    '        if (hideRunnable != null) handler.removeCallbacks(hideRunnable);\n',
    '        if (hideRunnable != null) handler.removeCallbacks(hideRunnable);\n'
    '        if (driftRunnable != null) handler.removeCallbacks(driftRunnable);\n'
    '        driftRunnable = null;\n        userDragging = false;\n'
)
s = s.replace('        handler.postDelayed(hideRunnable, 15_000L);', '        handler.postDelayed(hideRunnable, 3_000L);')
if ('handler.postDelayed(hideRunnable, 3_000L);' not in s or
        'MotionEvent.ACTION_MOVE' not in s or
        'nextReminderText()' not in s or
        'loadReminderTexts(dhikrText)' not in s):
    raise SystemExit('Native reminder validation failed')
java.write_text(s, encoding='utf-8')

html = Path('app/src/main/assets/index.html')
h = html.read_text(encoding='utf-8')
h = h.replace(
    '.floating-demo{background:#315B45;color:#fff;',
    '.floating-demo{background:#F3EBDD;color:#315B45;border:1px solid #B69A78;'
)
h = h.replace(
    'let floatInterval=Number(saved.floatInterval||60);let floatEnabled=!!saved.floatEnabled;',
    "let floatInterval=Number(saved.floatInterval||60);let floatEnabled=!!saved.floatEnabled;let floatContentType=saved.floatContentType||'adhkar';"
)
h = h.replace(
    'floatInterval,floatEnabled,selectedColor',
    'floatInterval,floatEnabled,floatContentType,selectedColor'
)
reminder_fns = """
function floatingReminderTexts(){
 const adhkar=['سُبْحَانَ اللَّهِ','الْحَمْدُ لِلَّهِ','لَا إِلَهَ إِلَّا اللَّهُ','اللَّهُ أَكْبَرُ','سُبْحَانَ اللَّهِ وَبِحَمْدِهِ','سُبْحَانَ اللَّهِ الْعَظِيمِ','أَسْتَغْفِرُ اللَّهَ وَأَتُوبُ إِلَيْهِ','لَا حَوْلَ وَلَا قُوَّةَ إِلَّا بِاللَّهِ','اللَّهُمَّ صَلِّ وَسَلِّمْ عَلَى نَبِيِّنَا مُحَمَّدٍ','لَا إِلَهَ إِلَّا أَنْتَ سُبْحَانَكَ إِنِّي كُنْتُ مِنَ الظَّالِمِينَ','سُبْحَانَ اللَّهِ وَبِحَمْدِهِ، سُبْحَانَ اللَّهِ الْعَظِيمِ'];
 const duas=[];
 if(typeof pages!=='undefined'){
  if(Array.isArray(pages.quran&&pages.quran[1])) pages.quran[1].forEach(x=>{if(Array.isArray(x)&&x[0])duas.push(String(x[0]))});
  if(Array.isArray(pages.sunnah&&pages.sunnah[1])) pages.sunnah[1].forEach(x=>{if(Array.isArray(x)&&x[1])duas.push(String(x[1]))});
 }
 const unique=[...new Set(duas)];
 if(floatContentType==='dua')return unique.length?unique:adhkar;
 if(floatContentType==='both')return [...new Set(adhkar.concat(unique))];
 return adhkar;
}
function setFloatContentType(type){floatContentType=type;persist();syncFloating();openPage('float')}
"""
h = h.replace('function syncFloating(){', reminder_fns + '\nfunction syncFloating(){')
h = h.replace(
    "AndroidApp.startFloatingReminder(selectedDhikr||'سُبْحَانَ اللَّهِ وَبِحَمْدِهِ',floatInterval)",
    'AndroidApp.startFloatingReminder(JSON.stringify(floatingReminderTexts()),floatInterval)'
)
h = h.replace(
    '<div class="switchrow"><span>تفعيل التذكير العائم</span>',
    """<div class="card"><b>نوع المحتوى</b><div class="goals" style="flex-wrap:wrap;margin-top:12px"><button class="goal \${floatContentType==='adhkar'?'active':''}" onclick="setFloatContentType('adhkar')">أذكار فقط</button><button class="goal \${floatContentType==='dua'?'active':''}" onclick="setFloatContentType('dua')">أدعية فقط</button><button class="goal \${floatContentType==='both'?'active':''}" onclick="setFloatContentType('both')">الاثنان</button></div></div><div class="switchrow"><span>تفعيل التذكير العائم</span>"""
)
h = h.replace(
    'يظهر أعلى يمين الشاشة، ويختفي بالضغط عليه أو بعد 15 ثانية',
    'يظهر فوق التطبيقات لمدة 3 ثوانٍ، ويمكن سحبه إلى المكان المناسب ليُحفظ موضعه'
)
html.write_text(h, encoding='utf-8')
print('Floating reminder patch applied')
