import re, os, sys, json

packs = [d for d in os.listdir('.') if d.startswith('BigWigs_') or d=='BigWigs']
files = []
for p in packs:
    for root,_,fs in os.walk(p):
        if 'Locales' in root: continue
        for f in fs:
            if f.endswith('.lua') and f not in ('Options.lua',):
                files.append(os.path.join(root,f))

flagre = re.compile(r'\{\s*(-?\d+|"[A-Za-z0-9_]+")\s*(?:,\s*("(?:[^"]+)")?\s*(?:,\s*("(?:[^"]+)")?\s*(?:,\s*"(?:[^"]+)")?)?)?\s*\}\s*,')
idre = re.compile(r'^\s*(?:\{\s*)?(-?\d+)\s*,\s*--', re.M)
getopts = re.compile(r'function mod:GetOptions\(\)(.*?)\nend\b', re.S)
calls = {
 'SAY': re.compile(r'self:Say(?:Countdown)?\( *(-?\d+) *[,)]'),
 'FLASH': re.compile(r'self:Flash\( *(-?\d+) *[,)]'),
 'PROXIMITY': re.compile(r'self:(?:Open|Update|Close)Proximity\( *(-?\d+) *[,)]'),
}
report=[]
for f in sorted(files):
    src=open(f, encoding='utf-8', errors='replace').read()
    m=getopts.search(src)
    optblk = m.group(1) if m else ''
    # split at the first "},{" or "},{ " -> only first (flags) table
    first = re.split(r'\n\s*\}\s*,\s*\{', optblk)[0]
    flags={}
    for line in first.splitlines():
        line=line.split('--')[0] if not line.strip().startswith('--') else ''
        mm=re.search(r'\{\s*(-?\d+)\s*((?:,\s*"[A-Z_]+")*)\s*\}', line)
        if mm:
            key=mm.group(1); fl=re.findall(r'"([A-Z_]+)"', mm.group(2))
            flags.setdefault(key,set()).update(fl)
        else:
            mm2=re.match(r'\s*(-?\d+)\s*(?:,|$)', line)
            if mm2: flags.setdefault(mm2.group(1), set())
    for flag,rx in calls.items():
        for mo in rx.finditer(src):
            key=mo.group(1)
            line=src[:mo.start()].count('\n')+1
            if key not in flags:
                report.append((f,line,flag,key,'not in GetOptions'))
            elif flag not in flags[key]:
                report.append((f,line,flag,key,'option lacks %s flag'%flag))
for r in sorted(set(report)):
    print(f"{r[0]}:{r[1]}  {r[2]}({r[3]})  -> {r[4]}")
print(f"\n{len(set(report))} findings across {len(files)} files")
