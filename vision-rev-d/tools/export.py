"""Reopen each ZIP with KiCad, check it, and plot the inspected source files."""
from pathlib import Path
import subprocess,shutil,tempfile,zipfile,json
D=Path(__file__).resolve().parents[1]
def compress(path,base,files):
 with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for f in sorted(files):z.write(f,f.relative_to(base))
def export(title):
 src=D/'hardware'/title;out=D/'downloads'/title;out.mkdir(exist_ok=True)
 proof=D/'verification'/title;proof.mkdir(exist_ok=True)
 pkg=out/(title+'-KiCad-Flux.zip');compress(pkg,src,[p for p in src.rglob('*') if p.is_file() and not p.name.startswith('~') and p.suffix not in ('.lck','.kicad_prl')])
 with tempfile.TemporaryDirectory() as tmp:
    base=Path(tmp);zipfile.ZipFile(pkg).extractall(base);pcb=base/(title+'.kicad_pcb');sch=base/(title+'.kicad_sch')
    log=[]
    def run(*args):
        cmd=['kicad-cli',*map(str,args)];a=subprocess.run(cmd,cwd=base,capture_output=True,text=True)
        log.append(' '.join(cmd)+'\n'+a.stdout+a.stderr)
        if a.returncode:raise RuntimeError(log[-1])
    run('sch','erc','--severity-all','--exit-code-violations','-o',proof/'ERC.rpt',sch)
    run('pcb','drc','--severity-all','--schematic-parity','--exit-code-violations','-o',proof/'DRC-parity.rpt',pcb)
    run('sch','export','netlist','--format','kicadxml','-o',proof/'netlist.xml',sch)
    run('sch','export','pdf','-o',D/'docs'/(title+'-schematic.pdf'),sch)
    g=base/'cam';g.mkdir()
    layers='F.Cu,'+('In1.Cu,In2.Cu,' if title=='Vision-Carrier-D' else '')+'B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts'
    run('pcb','export','gerbers','--layers',layers,'--disable-aperture-macros','--subtract-soldermask','-o',g,pcb)
    run('pcb','export','drill','--format','excellon','--excellon-units','mm','--excellon-zeros-format','decimal','--excellon-separate-th','-o',g,pcb)
    compress(out/(title+'-OSH-Park.zip'),g,[p for p in g.iterdir() if p.suffix not in ('.gbrjob',) and (p.suffix!='.drl' or '\nX' in p.read_text())])
    (proof/'export-log.txt').write_text(('\n'.join(log)).replace(str(base),'EXTRACTED').replace(str(D),'REV-D'))
if __name__=='__main__':
 for title in ['Vision-Carrier-D','Vision-Cartridge-D']:export(title)
