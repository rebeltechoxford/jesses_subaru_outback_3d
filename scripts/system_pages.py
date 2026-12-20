"""Rebuild the field notes for all registered assemblies. Requires Python-Markdown."""
import json, markdown, re
from pathlib import Path
from urllib.parse import quote

folder=Path('dist/systems')
groups=['Power steering','Cooling','Fuel delivery','Exhaust','5-speed automatic','Electrical','HVAC']
for key,entry in json.loads((folder/'index.json').read_text()).items():
    phase=entry['phase']
    target=quote(groups[int(phase)-6])
    source=Path('documentation/steering06.md' if phase=='06' else f'documentation/phase{phase}.md').read_text(encoding='utf8')
    page=f'phase{phase}'
    if key=='sender06':
        page=key
        target='Wiring&amp;section=Oil%20pressure%20switch'
        source='\n\n'.join(Path(f'documentation/{name}.md').read_text(encoding='utf8') for name in ['phase06-saddle','phase06-joint','phase06-drive','phase06-mount-limits','phase06-threads','phase06-seat','phase06-exhaust-seat','phase06-tools','phase06-cover','e11-route'])
    assert not re.search(r'4S4[A-Z0-9]{14}|[A-Z]:[\\/]',source)
    html=markdown.markdown(source,extensions=['tables','fenced_code','sane_lists'])
    html=re.sub(r'href="(?!https?://|#)(?:\.\./)?',r'href="https://github.com/rebeltechoxford/jesses_subaru_outback_3d/blob/main/',html)
    output=f'''<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="icon" href="data:,"><title>Phase {phase} · Outback 3.6R</title>
<style>
body{{background:#11171c;color:#dce4ea;max-width:830px;padding:5vh 5vw;margin:auto;font:16px/1.65 system-ui;overflow-wrap:anywhere}}
nav{{border-bottom:1px solid #37414a;padding-bottom:1.2rem;font-size:14px}}a{{color:#ffba80;text-underline-offset:3px}}h1,h2,h3{{line-height:1.15;color:white;letter-spacing:-.025em}}h1{{font-size:clamp(28px,4vw,44px);margin-top:1.2em}}h2{{margin-top:2em;font-size:23px}}table{{width:100%;font-size:14px;text-align:left;display:block;overflow:auto;border-collapse:collapse}}td,th{{padding:10px;border-bottom:1px solid #34414a;vertical-align:top}}th,code{{color:#98decf}}pre{{white-space:pre-wrap}}li{{margin:.6em 0}}img{{max-width:100%}}
</style>
<nav><a href="../?system={target}#anatomy">← View assembly</a> · Outback 3.6R / Engineering preview</nav>
<main>{html}</main></html>'''
    (folder/f'{page}.html').write_text(output,encoding='utf8',newline='\n')
