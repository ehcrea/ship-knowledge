"""Glossary: sailing words, inserted after 'Thruster' (between markers)."""
import os
import re
from gloss_structure import P, line as _line

C = 'Sailing'
TERMS = [
    ('windward', 'Windward and leeward', 'Windward is the side the wind comes from, leeward the side it blows to. The windward side of a yacht is the high side when she heels.', None, ['windward', 'leeward', 'lee side']),
    ('apparent-wind', 'Apparent wind', 'The wind you feel on board: the true wind and the wind made by your own movement, added together. The sails work with this wind, and it comes from further ahead than the true wind.', None, ['apparent wind']),
    ('close-hauled', 'Close-hauled', 'Sailing as close to the wind as the boat can, about 45° from it, with the sails pulled in tight.', None, ['close-hauled']),
    ('beam-reach', 'Beam reach', 'Sailing with the wind from the side, with the sails about half out. Most yachts are fastest near this course.', None, ['beam reach']),
    ('broad-reach', 'Broad reach', 'Sailing with the wind from the side and behind, with the sails well out.', None, ['broad reach']),
    ('running', 'Running', 'Sailing with the wind from behind and the sails all the way out. Here the wind simply pushes the sails along.', None, ['running before the wind']),
    ('tack', 'Tack', 'To turn the bow through the wind, so that the sails change sides. The word also names the side the wind comes from: on starboard tack it comes over the starboard side.', ['yacht', 'side', 4], ['tack', 'tacks', 'tacking']),
    ('gybe', 'Gybe', 'To turn the stern through the wind, so that the sails change sides. The boom can sweep across hard, so it is pulled in first. Spelled “jibe” in American English.', ['yacht', 'side', 4], ['gybe', 'gybes', 'gybing']),
    ('sheet', 'Sheet', 'A rope that pulls a sail in or lets it out. It is named after its sail, such as the mainsheet.', None, ['mainsheet', 'jib sheet', 'sheets in']),
    ('halyard', 'Halyard', 'A rope that hoists a sail up the mast and holds it there.', None, ['halyard', 'halyards']),
    ('luff', 'Luff', 'The front edge of a sail. When it flaps, the sail is said to be luffing: pull the sheet in or turn away from the wind.', ['yacht', 'side', 2], ['luff']),
    ('reef', 'Reef', 'To make a sail smaller in strong wind, by lowering it a little and tying the loose part to the boom. Also the name of that part of the sail.', ['yacht', 'side', 2], ['reefed', 'reefing', 'take in a reef']),
    ('heel', 'Heel', 'To lean over to one side because something pushes from outside, such as the wind. A list, in contrast, comes from weight that is not balanced on board.', ['yacht', 'side', 8], ['heels', 'heeling', 'heel over']),
    ('leeway', 'Leeway', 'How far a boat is pushed sideways by the wind, away from the course she steers. A keel keeps it small.', ['yacht', 'side', 8], ['leeway']),
]

if __name__ == '__main__':
    s = open(P, encoding='utf-8').read()
    s = re.sub(r'\n  /\*G:sailing\*/.*?/\*end G:sailing\*/', '', s, flags=re.S)
    m = re.search(r"\n  \{ id: 'thruster', cat: 'Moving and steering'[^\n]*", s)
    s = s[:m.end()] + '\n  /*G:sailing*/\n' + '\n'.join(_line(t).replace('"cat": ', '').replace('Hull and structure', C, 1) for t in TERMS) + '\n  /*end G:sailing*/' + s[m.end():]
    open(P, 'w', encoding='utf-8').write(s)
    print(len(TERMS), 'glossary terms written')
