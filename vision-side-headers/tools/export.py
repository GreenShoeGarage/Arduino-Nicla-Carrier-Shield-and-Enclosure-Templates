"""Use the family ZIP-first native verification and two-layer Gerber export workflow."""
from pathlib import Path
import importlib.util
S = Path(__file__).resolve().parents[1]
name='Vision-Side-Headers'
spec=importlib.util.spec_from_file_location('family_export',S.parent/'vision-rev-d/tools/export.py')
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
module.D=S
module.export(name)
log=S/'verification'/name/'export-log.txt'
log.write_text(log.read_text().replace('REV-D/','S1/'))
