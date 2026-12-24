#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""図の依頼文を組み立てる: 頭（jobNN_head.md）+ 仕様から作る「描くもの」+ 共通の決まり（job_fig_tail.md）。

使い方（Surveying/ で）:
  python notes/session11_20261224/codex/assemble_fig_job.py 01 fig_photo_job01.py 11-08-fig 11-15-fig 11-19-fig
"""
import subprocess
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
job, script, ids = sys.argv[1], sys.argv[2], sys.argv[3:]
head = (here / f"job{job}_head.md").read_text(encoding="utf-8")
figs = subprocess.run([sys.executable, str(here / "make_fig_prompt.py"), *ids],
                      capture_output=True, encoding="utf-8", check=True).stdout
tail = (here / "job_fig_tail.md").read_text(encoding="utf-8").replace("__SCRIPT__", script)
out = here / f"job{job}_prompt.md"
out.write_text(head.rstrip() + "\n\n" + figs.rstrip() + "\n\n" + tail, encoding="utf-8", newline="\n")
print(out.name, len(out.read_text(encoding="utf-8")), "字")
