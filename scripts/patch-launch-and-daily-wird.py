from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import shutil

ROOT = Path("app/src/main")
assets = ROOT / "assets"
html_path = assets / "index.html"
icon_path = ROOT / "res" / "drawable-nodpi" / "dhikr_app_icon.png"
splash_path = ROOT / "res" / "drawable-nodpi" / "dhikr_splash.png"

if not html_path.exists() or not icon_path.exists():
    raise SystemExit("Required app HTML or approved launcher icon is missing")

# Reuse the exact approved launcher artwork as a lossless asset in the splash.
assets.mkdir(parents=True, exist_ok=True)
shutil.copyfile(icon_path, assets / "dhikr_app_icon.png")

# Replace the previous busy native splash artwork with the clean agreed layout.
try:
    title_font = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf", 58)
    dhikr_font = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf", 36)
    app_font = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf", 48)
    tagline_font = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf", 32)
except OSError:
    fallback = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    title_font = ImageFont.truetype(fallback, 52)
    dhikr_font = ImageFont.truetype(fallback, 30)
    app_font = ImageFont.truetype(fallback, 42)
    tagline_font = ImageFont.truetype(fallback, 28)

splash = Image.new("RGB", (720, 1600), "#173D2B")
draw = ImageDraw.Draw(splash)
# A restrained, subtle gold frame keeps the artwork clean and uncluttered.
draw.rounded_rectangle((28, 28, 692, 1572), radius=34, outline="#B99A5A", width=3)
with Image.open(icon_path) as source:
    logo = source.convert("RGBA")
logo.thumbnail((500, 500), Image.Resampling.LANCZOS)
x = (720 - logo.width) // 2
y = 300
splash.paste(logo, (x, y), logo if logo.mode == "RGBA" else None)
draw = ImageDraw.Draw(splash)
draw.text((360, 900), "سُبْحَانَ اللَّهِ وَبِحَمْدِهِ", font=dhikr_font, fill="#F4D99A", anchor="mm", direction="rtl", language="ar")
draw.text((360, 962), "سُبْحَانَ اللَّهِ الْعَظِيمِ", font=dhikr_font, fill="#F4D99A", anchor="mm", direction="rtl", language="ar")
draw.line((190, 1030, 530, 1030), fill="#B99A5A", width=2)
draw.text((360, 1120), "ذِكْر وَدُعَاء", font=app_font, fill="#FFFEFA", anchor="mm", direction="rtl", language="ar")
draw.text((360, 1185), "رَفِيقُكَ الْيَوْمِيُّ", font=tagline_font, fill="#F4D99A", anchor="mm", direction="rtl", language="ar")
splash.save(splash_path, format="PNG", optimize=True)

html = html_path.read_text(encoding="utf-8")

# Add full tashkeel to the ten approved daily wird phrases without changing their wording or order.
old_texts = 'var dailyWirdTexts=["سبحان الله","الحمد لله","لا إله إلا الله","الله أكبر","لا حول ولا قوة إلا بالله العلي العظيم","سبحان الله وبحمده سبحان الله العظيم","سبحان الله وبحمده عدد خلقه ورضا نفسه وزنة عرشه ومداد كلماته","أستغفر الله العظيم الذي لا إله إلا هو الحي القيوم وأتوب إليه","اللهم صل على سيدنا محمد وعلى آله وصحبه أجمعين","لا إله إلا الله وحده لا شريك له له الملك وله الحمد وهو على كل شيء قدير"];'
new_texts = 'var dailyWirdTexts=["سُبْحَانَ اللَّهِ","الْحَمْدُ لِلَّهِ","لَا إِلَهَ إِلَّا اللَّهُ","اللَّهُ أَكْبَرُ","لَا حَوْلَ وَلَا قُوَّةَ إِلَّا بِاللَّهِ الْعَلِيِّ الْعَظِيمِ","سُبْحَانَ اللَّهِ وَبِحَمْدِهِ، سُبْحَانَ اللَّهِ الْعَظِيمِ","سُبْحَانَ اللَّهِ وَبِحَمْدِهِ، عَدَدَ خَلْقِهِ وَرِضَا نَفْسِهِ وَزِنَةَ عَرْشِهِ وَمِدَادَ كَلِمَاتِهِ","أَسْتَغْفِرُ اللَّهَ الْعَظِيمَ الَّذِي لَا إِلَهَ إِلَّا هُوَ الْحَيُّ الْقَيُّومُ وَأَتُوبُ إِلَيْهِ","اللَّهُمَّ صَلِّ عَلَى سَيِّدِنَا مُحَمَّدٍ وَعَلَى آلِهِ وَصَحْبِهِ أَجْمَعِينَ","لَا إِلَهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ، لَهُ الْمُلْكُ وَلَهُ الْحَمْدُ، وَهُوَ عَلَى كُلِّ شَيْءٍ قَدِيرٌ"];'
if old_texts in html:
    html = html.replace(old_texts, new_texts, 1)
elif new_texts not in html:
    raise SystemExit("Could not locate the exact daily wird text list for tashkeel update")

# Make the four requested labels easier to read while keeping the existing cards and palette.
readability = '.dw-notice-link{font-size:18px!important;font-weight:900!important}.dw-notice-link span{font-size:17px!important;font-weight:900!important}.dw-head-sub{font-size:18px!important;font-weight:900!important;line-height:1.8!important;margin-bottom:3px!important}.dw-progress{margin:11px 0 0!important}.dw-progress-label{display:block!important;text-align:center!important;margin-top:9px!important;padding:2px 0 4px!important;font-size:15px!important;font-weight:900!important;line-height:1.8!important;color:#F4D99A!important}.dw-stat span{font-size:14px!important;font-weight:900!important;line-height:1.7!important}'
if readability not in html:
    if "</style>" not in html:
        raise SystemExit("Could not locate the page stylesheet")
    html = html.replace("</style>", readability + "</style>", 1)

# A three-second in-app opening screen, using the same approved icon at native resolution.
if 'id="launchSplash"' not in html:
    splash_css = """#launchSplash{position:fixed;inset:0;z-index:100000;background:#173D2B;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:30px 22px;text-align:center;color:#FFFEFA;opacity:1;transition:opacity .35s ease}#launchSplash img{display:block;width:min(62vw,220px);height:auto;aspect-ratio:1;object-fit:contain;image-rendering:auto;margin:0 auto 28px}#launchSplash .launch-dhikr{color:#F4D99A;font-size:clamp(17px,4.8vw,22px);font-weight:800;line-height:1.9}#launchSplash .launch-divider{width:46%;height:1px;background:#B99A5A;margin:18px auto}#launchSplash .launch-name{font-size:clamp(25px,7vw,32px);font-weight:900;color:#FFFEFA;line-height:1.8}#launchSplash .launch-tagline{font-size:clamp(17px,4.8vw,21px);font-weight:800;color:#F4D99A}#launchSplash.is-hidden{opacity:0;pointer-events:none}"""
    html = html.replace("</style>", splash_css + "</style>", 1)
    if "<body" not in html:
        raise SystemExit("Could not locate the HTML body for splash insertion")
    body_end = html.index(">", html.index("<body")) + 1
    splash_markup = """
<div id="launchSplash" role="img" aria-label="ذِكْر وَدُعَاء">
  <img src="dhikr_app_icon.png" alt="أيقونة ذِكْر وَدُعَاء">
  <div class="launch-dhikr">سُبْحَانَ اللَّهِ وَبِحَمْدِهِ<br>سُبْحَانَ اللَّهِ الْعَظِيمِ</div>
  <div class="launch-divider"></div>
  <div class="launch-name">ذِكْر وَدُعَاء</div>
  <div class="launch-tagline">رَفِيقُكَ الْيَوْمِيُّ</div>
</div>
"""
    html = html[:body_end] + splash_markup + html[body_end:]
    hide_script = """<script>(function(){var splash=document.getElementById('launchSplash');if(!splash)return;window.setTimeout(function(){splash.classList.add('is-hidden');window.setTimeout(function(){if(splash.parentNode)splash.parentNode.removeChild(splash)},400)},3000)})();</script>"""
    html = html.replace("</body>", hide_script + "</body>", 1)

html_path.write_text(html, encoding="utf-8")
print("Applied three-second clean splash, approved icon asset, daily wird tashkeel, and requested label readability.")
