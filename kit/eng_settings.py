"""Engineer: Settings, every option. New frames s-x-*, plus in-place corrections to s-general, s-chat, s-providers, s-labs, s-archive."""
import json
from eng_settings_d import *

body = '<p class="group-h">Settings, every option</p>' + "".join(x[3] for x in NEW)
toc = "".join('<a href="#' + x[0] + '">' + x[1] + '</a>' for x in NEW)
json.dump({"body": body, "toc": toc, "css": CSS, "replace": REPL, "map": MAP, "ids": [x[0] for x in NEW], "count": len(NEW)}, open(S + "/out/eng_settings.json", "w"))
print("ok", len(NEW), "new,", len(REPL), "corrected")
