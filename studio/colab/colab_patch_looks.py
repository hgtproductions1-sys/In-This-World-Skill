import time, os
SETS = "/content/tse/bounce/render/sets.py"
src = open(SETS).read()
marker = "\n# --- v5 readability looks (appended)"
if marker in src:
    src = src[:src.index(marker)]
src = src.rstrip("\n") + "\n" + open("/content/looks_v5.py").read()
tmp = SETS + ".tmp"
open(tmp, "w").write(src)
os.replace(tmp, SETS)
open("/content/look_change_ts.txt", "w").write(str(time.time()))
print("PATCHED", time.strftime("%H:%M:%S"), src.count("kr_crimson_severance_v5"))
