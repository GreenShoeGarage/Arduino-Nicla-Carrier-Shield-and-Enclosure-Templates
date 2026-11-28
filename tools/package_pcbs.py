"""Package complete KiCad projects, reopen the extracted ZIPs, run native checks and plot the fabrication ZIPs."""
import subprocess,sys,zipfile,tempfile,shutil,concurrent.futures as cf,hashlib,os
from pathlib import Path
from layout import ROOT
def writezip(f,files,base):
    with zipfile.ZipFile(f,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
        for p in sorted(files):
            if p.is_file():z.write(p,p.relative_to(base))
def package(src):
    root = src.parent.parent
    title=src.name;release=root/'downloads'/title;release.mkdir(exist_ok=True)
    proof=root/'verification'/title;proof.mkdir(exist_ok=True)
    camzip=release/(title+'-OSH-Park.zip')
    sourcezip=release/(title+'-KiCad-Flux.zip')
    writezip(sourcezip,[p for p in src.rglob('*') if not(p.suffix in ('.kicad_prl','.lck') or p.name.startswith('~'))],src)
    with tempfile.TemporaryDirectory() as t:
        folder=Path(t)
        with zipfile.ZipFile(sourcezip) as z:z.extractall(folder)
        pcb=folder/(title+'.kicad_pcb');sch=folder/(title+'.kicad_sch')
        cmdlog=[]
        def run(*args):
            av=['kicad-cli',*map(str,args)]
            p=subprocess.run(av,cwd=folder,capture_output=True,text=True)
            cmdlog.append(' '.join([s.replace(str(folder),'EXTRACTED_ZIP').replace(str(ROOT),'REPO') for s in av])+'\n'+(p.stdout+p.stderr).replace(str(folder),'EXTRACTED_ZIP').replace(str(ROOT),'REPO'))
            if p.returncode:raise RuntimeError(cmdlog[-1])
        run('sch','erc','--exit-code-violations','-o',proof/'ERC.rpt',sch)
        run('pcb','drc','--schematic-parity','--exit-code-violations','-o',proof/'DRC-and-parity.rpt',pcb)
        run('sch','export','pdf','-o',root/'docs/drawings'/(title+'-schematic.pdf'),sch)
        run('sch','export','netlist','--format','kicadxml','-o',proof/'netlist.xml',sch)
        c=folder/'gerber';c.mkdir()
        run('pcb','export','gerbers','--layers','F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts','--subtract-soldermask','-o',c,pcb)
        run('pcb','export','drill','--format','excellon','--excellon-units','mm','--excellon-zeros-format','decimal','--excellon-separate-th','-o',c,pcb)
        files=[p for p in c.iterdir() if p.suffix.lower() in ('.gtl','.gbl','.gts','.gbs','.gto','.gbo','.gm1','.gbr','.drl') and not (p.suffix=='.drl' and '\nX' not in p.read_text())]
        writezip(camzip,files,c)
        for view in ('top','bottom'):
            run('pcb','render','--width','1600','--height','1120','--side',view,'--background','opaque','-o',root/'docs/previews'/(title+'-'+view+'.jpg'),pcb)
        (proof/'export-log.txt').write_text('\n'.join(cmdlog))
    print(title,flush=True)
if __name__=='__main__':
    with cf.ThreadPoolExecutor(2) as executor:list(executor.map(package,sorted((ROOT/'hardware').iterdir())))
