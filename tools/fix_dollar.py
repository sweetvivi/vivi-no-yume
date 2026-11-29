"""修 CE 里被 PowerShell 吃掉 $ 的脚本。"""

import io
import json

with io.open("data/CommonEvents.json", encoding="utf-8") as f:
    ces = json.load(f)

fixed = 0
for ce in ces:
    if not ce:
        continue
    for c in ce["list"]:
        if c["code"] != 355 or not c["parameters"]:
            continue
        s = c["parameters"][0]
        if s.startswith("."):
            # 被吃掉 $ 的脚本
            if "erasePicture" in s:
                c["parameters"][0] = (
                    "$gameScreen.erasePicture(100);"
                    "$gameScreen.erasePicture(96);"
                    "$gameScreen.erasePicture(98);"
                    "$gameScreen.erasePicture(99);"
                )
            else:
                c["parameters"][0] = "$" + s
            print(f"  CE{ce['id']}: {s[:40]!r} -> 修复")
            fixed += 1

with io.open("data/CommonEvents.json", "w", encoding="utf-8", newline="\n") as f:
    json.dump(ces, f, ensure_ascii=False, separators=(",", ":"))

print(f"共修 {fixed}")
