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

html = html_path.read_text(encoding="utf-8")

# Add full tashkeel to the ten approved daily wird phrases without changing their wording or order.
old_texts = 'var dailyWirdTexts=["سبحان الله","الحمد لله","لا إله إلا الله","الله أكبر","لا حول ولا قوة إلا بالله العلي العظيم","سبحان الله وبحمده سبحان الله العظيم","سبحان الله وبحمده عدد خلقه ورضا نفسه وزنة عرشه ومداد كلماته","أستغفر الله العظيم الذي لا إله إلا هو الحي القيوم وأتوب إليه","اللهم صل على سيدنا محمد وعلى آله وصحبه أجمعين","لا إله إلا الله وحده لا شريك له له الملك وله الحمد وهو على كل شيء قدير"];'
new_texts = 'var dailyWirdTexts=["سُبْحَانَ اللَّهِ","الْحَمْدُ لِلَّهِ","لَا إِلَهَ إِلَّا اللَّهُ","اللَّهُ أَكْبَرُ","لَا حَوْلَ وَلَا قُوَّةَ إِلَّا بِاللَّهِ الْعَلِيِّ الْعَظِيمِ","سُبْحَانَ اللَّهِ وَبِحَمْدِهِ، سُبْحَانَ اللَّهِ الْعَظِيمِ","سُبْحَانَ اللَّهِ وَبِحَمْدِهِ، عَدَدَ خَلْقِهِ وَرِضَا نَفْسِهِ وَزِنَةَ عَرْشِهِ وَمِدَادَ كَلِمَاتِهِ","أَسْتَغْفِرُ اللَّهَ الْعَظِيمَ الَّذِي لَا إِلَهَ إِلَّا هُوَ الْحَيُّ الْقَيُّومُ وَأَتُوبُ إِلَيْهِ","اللَّهُمَّ صَلِّ عَلَى سَيِّدِنَا مُحَمَّدٍ وَعَلَى آلِهِ وَصَحْبِهِ أَجْمَعِينَ","لَا إِلَهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ، لَهُ الْمُلْكُ وَلَهُ الْحَمْدُ، وَهُوَ عَلَى كُلِّ شَيْءٍ قَدِيرٌ"];'
if old_texts in html:
    html = html.replace(old_texts, new_texts, 1)
elif new_texts not in html:
    raise SystemExit("Could not locate the exact daily wird text list for tashkeel update")

# Make the four requested labels easier to read while keeping the existing cards and palette.
readability = '.dw-notice-link{font-size:18px!important;font-weight:900!important}.dw-notice-link span{font-size:17px!important;font-weight:900!important}.dw-head-sub{font-size:18px!important;font-weight:900!important;line-height:1.8!important;margin-bottom:3px!important}.dw-progress{margin:6px 0 0!important}.dw-progress-label{display:block!important;text-align:center!important;margin-top:9px!important;padding:2px 0 4px!important;font-size:15px!important;font-weight:900!important;line-height:1.8!important;color:#F4D99A!important}.dw-stat span{font-size:14px!important;font-weight:900!important;line-height:1.7!important}'
if readability not in html:
    if "</style>" not in html:
        raise SystemExit("Could not locate the page stylesheet")
    html = html.replace("</style>", readability + "</style>", 1)

html_path.write_text(html, encoding="utf-8")
print("Applied daily wird tashkeel and requested label readability; splash and launcher icon intentionally deferred.")
