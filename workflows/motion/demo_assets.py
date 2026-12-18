"""Original, offline illustrative artwork for the library's missing photo fixtures.
These are explicitly test illustrations, not the upstream photographs or user media.
"""
from pathlib import Path
import re
NAMES=['cloud-streets-over-the-bering-sea.jpg','earth-observations-taken-by-expedition-26.jpg','earth-observations-taken-by-the-expedition.jpg','hokianga-tide-out.jpg','seaweed-farms-in-south-korea.jpg','waves-009.jpg']
def install(project):
    project=Path(project);assets=project/'public/img';assets.mkdir(parents=True,exist_ok=True)
    palettes=[('#10283d','#8bd0cd'),('#30213c','#e9ae89'),('#233b36','#bce995'),('#162b59','#a7c9ff'),('#4b2336','#ffbfa4'),('#263849','#d1dfeb')]
    for i,((bg,ink),name) in enumerate(zip(palettes,NAMES)):
        shapes=''.join(f'<path d="M-40 {180+j*48} Q380 {80+j*55+i*15} 720 {310+j*25} T1400 {150+j*43}" fill="none" stroke="{ink}" stroke-width="{4+j*1.8}" opacity="{.2+j*.08}"/>' for j in range(9))
        (assets/f'reel-art-{i}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="900" viewBox="0 0 1400 900"><rect width="1400" height="900" fill="{bg}"/><circle cx="{900-i*70}" cy="{230+i*30}" r="160" fill="{ink}" opacity=".7"/>{shapes}<path d="M0 740L390 470 700 760 1100 400 1400 700V900H0Z" fill="{ink}" opacity=".22"/></svg>')
    for path in (project/'src/films/library').glob('*.tsx'):
        code=path.read_text()
        for i,name in enumerate(NAMES):code=code.replace(name,f'reel-art-{i}.svg')
        path.write_text(code)
    (assets/'CREDITS.md').write_text('Original Reel Kit vector illustrations for offline component demos. These replace absent upstream photo fixtures; they are not stock photographs. Repository MIT license.\n')
