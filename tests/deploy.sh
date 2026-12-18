#!/bin/bash
# Mise en ligne de Gendargotchi : vérifie le JavaScript, lance le test de survie, puis publie sur GitHub Pages.
# Usage : bash tests/deploy.sh "message du commit"
set -e
cd "$(dirname "$0")/.."
python3 - <<'PY'
import re,subprocess,tempfile,sys
s=open('index.html',encoding='utf8').read()
for i,m in enumerate(re.findall(r'<script>([\s\S]*?)</script>',s)):
  f=tempfile.NamedTemporaryFile('w',suffix='.js',delete=False);f.write(m);f.close()
  r=subprocess.run(['node','--check',f.name],capture_output=True,text=True)
  if r.returncode:print('❌ Erreur de syntaxe dans le script',i,r.stderr[:400]);sys.exit(1)
print('✅ JavaScript valide')
PY
python3 tests/survie.py index.html
python3 - <<'PY'
import time,json,re
s=open('index.html',encoding='utf8').read();b=str(int(time.time()))
s=re.sub(r"const BUILD_ID='\d+'",f"const BUILD_ID='{b}'",s,count=1);open('index.html','w',encoding='utf8').write(s)
open('version.json','w').write(json.dumps({"build":b},separators=(',',':')))
PY
git add -A
git commit -qm "$1

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01F2ofxtXWQsdR3Ev6bet2nh"
git push -q origin main && echo "✅ En ligne : $(git log --oneline -1)"
