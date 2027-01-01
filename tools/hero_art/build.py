import numpy as np
from .paint import *
from .mesh import build,skin
from .spec import parse
def make(spec,seed):
    s=parse(spec);at=Atlas(seed)
    (helm if s['helm'] else face)(at,s)
    torso(at,s);limbs(at,s);extras(at,s)
    if s['ears']=='lekku':
        r=at['HAT'];r.fill('white').vgrad(.1,-.1);[r.poly([(-.02,z),(.5,z+.08),(1.02,z),(1.02,z+.10),(.5,z+.18),(-.02,z+.10)],(50,80,150),0,.2) for z in(.1,.38,.66)]
    if s['pads'] and s['pc']=='pads':at['HAT'].rect(-.02,.48,1.02,1.02,'pc',0)
    m=build(s);fr,tags=skin(m,s);return s,m,fr,tags,at.image()
