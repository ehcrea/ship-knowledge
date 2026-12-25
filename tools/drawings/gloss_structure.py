"""Glossary: hull structure, shipbuilding and materials terms, inserted after 'Deck' (between markers)."""
import json
import os
import re

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'design', 'project', 'Main.dc.html')
C = 'Hull and structure'
TERMS = [
    ('plating', 'Shell plating', 'The steel plates that form the skin of the hull: bottom, sides and deck. They are welded edge to edge and are usually 10 to 25 mm thick on a big ship.', ['hull', 'side', 9], ['shell plating', 'plating']),
    ('strake', 'Strake', 'One row of hull plates running along the ship. The sheer strake is the top row of the side, where the side meets the deck; it is extra thick because the stress there is highest.', ['hull', 'side', 12], ['strake', 'strakes', 'sheer strake']),
    ('frame', 'Frame', 'One of the ribs of the ship: a stiffener on the inside of the shell, repeated every half metre to a metre. Frames are numbered from the stern, so “frame 120” tells you where something is.', ['hull', 'side', 10], ['frames', 'side frame', 'side frames', 'web frame', 'web frames']),
    ('longitudinal', 'Longitudinal', 'A stiffener running along the ship, under the deck, on the bottom and in the tanks. Long ships are built with longitudinals, because they add to the strength of the hull along its length.', ['hull', 'side', 17], ['longitudinal', 'longitudinals']),
    ('girder', 'Girder', 'A deep plate or beam that carries the stiffeners, like the centre girder in the double bottom. The whole hull also works as one long box girder: the hull girder.', ['hull', 'side', 4], ['girder', 'girders', 'hull girder']),
    ('bilge', 'Bilge', 'The rounded turn of the hull between the bottom and the side. Inside the ship it also means the lowest part, where leaking water collects and is pumped out.', ['hull', 'side', 19], ['bilge', 'bilges', 'bilge keel', 'bilge keels']),
    ('hopper', 'Hopper and topside tanks', 'The sloping ballast tanks in the lower and upper corners of a bulk carrier\'s hold. The slopes guide the cargo to the middle and stop grain from shifting.', ['hull', 'side', 7], ['hopper tank', 'hopper tanks', 'topside tank', 'topside tanks']),
    ('sheer-camber', 'Sheer and camber', 'Sheer is the upward curve of the deck towards the bow and stern; camber is the curve across the deck, higher in the middle, so water runs off to the sides.', ['hull', 'side', 13], ['sheer', 'camber']),
    ('cofferdam', 'Cofferdam', 'A narrow empty space between two tanks or bulkheads. It keeps different liquids apart, for example fuel and drinking water, so a leak cannot mix them.', None, ['cofferdam', 'cofferdams']),
    ('scantlings', 'Scantlings', 'The sizes of the structural parts: plate thicknesses and the dimensions of frames, longitudinals and girders. They are worked out from the rules of a classification society.', None, ['scantlings']),
    ('class', 'Classification society', 'An organisation such as Lloyd\'s Register, DNV, ABS or Bureau Veritas that writes rules for building ships, checks the drawings and surveys the ship throughout its life. Insurers and ports want a ship “in class”.', None, ['classification society', 'classification societies', 'class rules']),
    ('hogging-sagging', 'Hogging and sagging', 'The bending of the hull in waves. Hogging: a crest under the middle, the ends drop and the deck is stretched. Sagging: crests at the ends, the middle drops and the deck is squeezed.', None, ['hogging', 'sagging']),
    ('fatigue', 'Fatigue', 'Cracks that grow in steel because the load changes again and again, even when each load is small. In a ship every wave counts as one cycle.', None, ['fatigue']),
    ('block', 'Block', 'A large section of a ship, built and fitted out in the shipyard\'s workshops and then lifted into the dock. A big ship is put together from a few hundred blocks.', None, ['block construction', 'building block', 'building blocks']),
    ('welding', 'Welding', 'Joining steel by melting the edges together. Welded hulls replaced riveted ones in the 1940s and 1950s: they are lighter and watertight without caulking.', None, ['welding', 'welded', 'weld', 'welds']),
    ('aluminium', 'Aluminium', 'A light metal used for fast ferries, patrol boats and superstructures. An aluminium structure weighs roughly half as much as the same structure in steel, but costs more and loses strength sooner in a fire.', None, ['aluminium']),
    ('composite', 'Composite (GRP)', 'Glass or carbon fibre set in resin, also called fibreglass or GRP. It is light, does not rust and can be moulded into any shape; yachts, lifeboats and minehunters are made of it.', None, ['composite', 'composites', 'GRP', 'fibreglass', 'glass fibre', 'carbon fibre']),
    ('antifouling', 'Antifouling', 'Special paint on the underwater hull that stops weed, shells and barnacles from growing on it. A fouled hull is rough and needs much more fuel.', None, ['antifouling']),
    ('anode', 'Anode', 'A block of zinc or aluminium fixed to the hull. In sea water it corrodes instead of the steel, so it is “sacrificed” and renewed in dry dock. Most big ships use a small electric current instead.', None, ['anode', 'anodes']),
    ('cathodic-protection', 'Cathodic protection', 'Keeping steel from rusting in sea water by feeding it electrons, so that it becomes the cathode of a battery. The electrons come from sacrificial anodes or from a power unit.', None, ['cathodic protection']),
    ('impressed-current', 'Impressed current', 'Cathodic protection with a power unit, also called ICCP. Anodes that hardly wear send a small direct current through the water to the hull, and reference electrodes measure whether it is enough.', None, ['impressed current', 'ICCP']),
    ('degaussing', 'Degaussing', 'Making the magnetic field of a ship smaller with electric cables in large loops. Their current makes a field opposite to the ship\'s own, so magnetic mines do not notice her.', None, ['degaussing', 'deperming']),
    ('magnetic-signature', 'Magnetic signature', 'The change in the Earth\'s field that a ship causes around her. It can be measured on a range with sensors on the seabed.', None, ['magnetic signature']),
]


def line(t):
    i, term, d, see, kw = t
    o = {'id': i, 'cat': C, 'term': term, 'def': d}
    js = '{ ' + ', '.join(f'{k}: {json.dumps(v, ensure_ascii=False)}' for k, v in o.items())
    if see:
        js += ', see: ' + json.dumps(see)
    return '  ' + js + ', kw: ' + json.dumps(kw, ensure_ascii=False) + ' },'


if __name__ == '__main__':
    s = open(P, encoding='utf-8').read()
    s = re.sub(r'\n  /\*G:struct\*/.*?/\*end G:struct\*/', '', s, flags=re.S)
    m = re.search(r"\n  \{ id: 'deck', cat: 'Hull and structure'[^\n]*", s)
    s = s[:m.end()] + '\n  /*G:struct*/\n' + '\n'.join(line(t) for t in TERMS) + '\n  /*end G:struct*/' + s[m.end():]
    open(P, 'w', encoding='utf-8').write(s)
    print(len(TERMS), 'glossary terms written')
