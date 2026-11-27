"""Dimensioned Samtec socket, polarization and removable Nicla header models. Coordinates in mm."""
from pathlib import Path
import json
import cadquery as cq
from layout import ROOT,MODELS,NAMES

PITCH=2.54
SKUS={'sense-me':3,'vision':4,'voice':5,'sense-env':6}
LATCH_COUNTS={'sense-me':12,'vision':10,'voice':14,'sense-env':20}
SOCKET_HEIGHT=8.51
MATING_GAP=0.02
COLLAR=2.54
WIRE_CLEARANCE=2.30
SIGNAL_POST=4.50
KEY_POST=5.84
MODULE_BOTTOM=SOCKET_HEIGHT+MATING_GAP+COLLAR+WIRE_CLEARANCE
def thickness(model):
    sources=json.loads((ROOT/'reference/arduino-step-envelopes-mm.json').read_text())
    return -sources[model]['Board'][2]
def box(x,y,z,dx,dy,dz):
    return cq.Solid.makeBox(dx,dy,dz,cq.Vector(x,y,z))
def keys(model):
    return {1,SKUS[model],8}
def socket(model,n):
    """Component-local x follows the Nicla row, outer row forms the key comb."""
    off=PITCH if n==8 else -PITCH
    lower=min(0,off)-1.205
    body=box(-1.525,lower,0,n*PITCH+.51,4.95,SOCKET_HEIGHT)
    assembly=cq.Assembly(name='Female-dock-'+str(n))
    for i in range(n):
        for outer,y in [(False,0.),(True,off)]:
            x=i*PITCH
            body=body.cut(box(x-.49,y-.49,1.55,.98,.98,7.1))
            assembly.add(box(x-.24,y-.32,-2.64,.48,.64,2.64),color=cq.Color(.77,.65,.37))
            if outer and (n==9 or i+1 not in keys(model)):
                # Polarizer stop represented by the occupied mouth, flush to socket face.
                assembly.add(box(x-.46,y-.46,SOCKET_HEIGHT-2,.92,.92,2),color=cq.Color(.86,.45,.17))
    assembly.add(body,color=cq.Color(.12,.15,.16))
    return assembly
def male(model,n):
    """Returned in host-board local axes. z=0 is the male collar's socket-facing surface."""
    x=1.27 if n==8 else 21.59
    cx=x-PITCH if n==8 else x
    assembly=cq.Assembly(name='Male-module-'+str(n))
    body=box(cx-1.27,0,0,x-cx+PITCH,n*PITCH,COLLAR)
    assembly.add(body,color=cq.Color(.12,.16,.18))
    for i in range(n):
        y=1.27+i*PITCH
        assembly.add(box(x-.32,y-.32,-SIGNAL_POST,.64,.64,SIGNAL_POST+COLLAR+3.85),color=cq.Color(.83,.69,.37))
        if n==8 and i+1 in keys(model):
            assembly.add(box(cx-.32,y-.32,-KEY_POST,.64,.64,KEY_POST+COLLAR),color=cq.Color(.82,.63,.26))
    return assembly
def emit():
    for model in MODELS:
        dest=ROOT/'hardware'/('Carrier-'+NAMES[model].replace(' ','-'))/'models'
        for n in (8,9):
            socket(model,n).save(str(dest/f'Dock_{n:02}.step'))
            male(model,n).save(str(dest/f'ModuleMale_{n:02}.step'))
if __name__=='__main__':emit()
