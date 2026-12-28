from pathlib import Path
p = Path('app/src/main/java/com/dhikr/waduaa/FloatingReminderService.java')
s = p.read_text(encoding='utf-8')
s = s.replace('import android.view.Gravity;\n', 'import android.view.Gravity;\nimport android.view.MotionEvent;\n')
s = s.replace('    private long intervalMs = 60L * 60L * 1000L;\n', '    private long intervalMs = 60L * 60L * 1000L;\n    private int savedX = 8;\n    private int savedY = 72;\n    private Runnable driftRunnable;\n    private int driftDx = 1;\n    private int driftDy = 1;\n    private boolean userDragging = false;\n')
s = s.replace('            intervalMs = Math.max(15, prefs.getInt(KEY_INTERVAL, 60)) * 60L * 1000L;\n', '            intervalMs = Math.max(15, prefs.getInt(KEY_INTERVAL, 60)) * 60L * 1000L;\n            savedX = prefs.getInt("position_x", 8); savedY = prefs.getInt("position_y", 72);\n')
s = s.replace('            intervalMs = Math.max(15, minutes) * 60L * 1000L;\n', '            intervalMs = Math.max(15, minutes) * 60L * 1000L;\n            savedX = prefs.getInt("position_x", 8); savedY = prefs.getInt("position_y", 72);\n')
s = s.replace('        pill.setTextColor(Color.WHITE);', '        pill.setTextColor(Color.rgb(49, 91, 69));')
s = s.replace('        background.setColor(Color.rgb(49, 91, 69));', '        background.setColor(Color.rgb(243, 235, 221));\n        background.setStroke(dp(1), Color.rgb(182, 154, 120));')
s = s.replace('        pill.setOnClickListener(v -> dismissFloatingReminder());\n', '')
s = s.replace('        params.gravity = Gravity.TOP | Gravity.RIGHT;\n        params.x = dp(8);\n        params.y = dp(72);', '        params.gravity = Gravity.TOP | Gravity.RIGHT;\n        params.x = dp(savedX);\n        params.y = dp(savedY);')
needle = '        floatingView = pill;\n        try { windowManager.addView(floatingView, params); }'
replacement = """        floatingView = pill;
        pill.setOnTouchListener(new View.OnTouchListener() {
            private float downRawX, downRawY;
            private int startX, startY;
            @Override public boolean onTouch(View v, MotionEvent event) {
                if (event.getAction() == MotionEvent.ACTION_DOWN) {
                    userDragging = true;\n                    downRawX = event.getRawX(); downRawY = event.getRawY();
                    startX = params.x; startY = params.y; return true;
                }
                if (event.getAction() == MotionEvent.ACTION_MOVE) {
                    params.x = Math.max(0, startX - (int)(event.getRawX() - downRawX));
                    params.y = Math.max(0, startY + (int)(event.getRawY() - downRawY));
                    try { windowManager.updateViewLayout(pill, params); } catch (Exception ignored) { }
                    return true;
                }
                if (event.getAction() == MotionEvent.ACTION_UP) {
                    userDragging = false;\n                    savedX = params.x; savedY = params.y;
                    getSharedPreferences(PREFS, MODE_PRIVATE).edit()
                        .putInt("position_x", savedX).putInt("position_y", savedY).apply();
                    return true;
                }
                return true;
            }
        });
        try { windowManager.addView(floatingView, params); }"""
if needle not in s: raise SystemExit('Could not locate overlay attachment point')
s = s.replace(needle, replacement)
s = s.replace('        handler.postDelayed(hideRunnable, 15_000L);', """        driftRunnable = new Runnable() {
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
        handler.postDelayed(hideRunnable, 3_000L);""")
if 'handler.postDelayed(hideRunnable, 3_000L);' not in s or 'MotionEvent.ACTION_MOVE' not in s or 'driftRunnable' not in s:
    raise SystemExit('Floating reminder patch verification failed')
p.write_text(s, encoding='utf-8')
html = Path('app/src/main/assets/index.html')
h = html.read_text(encoding='utf-8')
h = h.replace('.floating-demo{background:#315B45;color:#fff;', '.floating-demo{background:#F3EBDD;color:#315B45;border:1px solid #B69A78;')
h = h.replace('يظهر أعلى يمين الشاشة، ويختفي بالضغط عليه أو بعد 15 ثانية', 'يظهر فوق التطبيقات لمدة 3 ثوانٍ، ويمكن سحبه إلى المكان المناسب ليُحفظ موضعه')
html.write_text(h, encoding='utf-8')
print('Floating reminder patch applied')
