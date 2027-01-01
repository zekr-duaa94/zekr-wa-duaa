from pathlib import Path
import base64
import xml.etree.ElementTree as ET

root = Path("app/src/main")
source_icon = Path("launcher-assets/ic_launcher.png")
encoded_icon = Path("launcher-assets/ic_launcher.png.b64")
if encoded_icon.exists():
    source_icon.write_bytes(base64.b64decode(encoded_icon.read_text(encoding="ascii")))

target_dir = root / "res" / "mipmap-xxxhdpi"
target_dir.mkdir(parents=True, exist_ok=True)
(target_dir / "ic_launcher.png").write_bytes(source_icon.read_bytes())

manifest = root / "AndroidManifest.xml"
ET.register_namespace("android", "http://schemas.android.com/apk/res/android")
tree = ET.parse(manifest)
app = tree.getroot().find("application")
ns = "{http://schemas.android.com/apk/res/android}"
app.set(ns + "label", "ذِكْر وَدُعَاء")
app.set(ns + "icon", "@mipmap/ic_launcher")
app.set(ns + "roundIcon", "@mipmap/ic_launcher")
tree.write(manifest, encoding="utf-8", xml_declaration=True)
print("Launcher icon installed and app label set to ذِكْر وَدُعَاء")
