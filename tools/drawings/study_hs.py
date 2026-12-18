"""High school layer of the study features, read by study.py: the check-yourself questions under every lesson, the links
to school physics, and the key words before each lab. Every text becomes a t('...') literal in the page.

CHK: lesson id -> list of (question, [right answer, wrong, wrong], why). The right answer is written first here; the
page shows the options in a fixed shuffled order (see order()), so the right one is not always first.
"""

CHK = {
    'mooring': [
        ('What do fenders do when a ship comes alongside?', ['Take the bump and keep the hull off the quay', 'Pull the ship towards the quay', 'Stop the ship moving ahead'],
         'Fenders sit between the hull and the quay edge, take the bump and keep the steel apart.'),
        ('Which lines stop the ship moving ahead or astern along the quay?', ['Spring lines', 'Breast lines', 'Head and stern lines only'],
         'Springs run along the ship\'s side, so they hold her against moving forward or back.'),
        ('Why do the crew keep checking the lines in port?', ['The ship rises and falls with the tide and with loading', 'Lines get shorter when they are wet', 'The law asks for new lines every hour'],
         'As the ship moves up and down, lines go slack or too tight, so they must be tended.'),
    ],
    'docking': [
        ('Why does a big ship need help to move sideways onto a berth?', ['Her rudder cannot push her sideways', 'Her engine cannot go astern', 'Berths are too shallow for her'],
         'A big ship cannot move sideways on her own rudder, so a tug and the bow thruster push her.'),
        ('What is a bow thruster?', ['A propeller in a tunnel across the bow', 'A small anchor at the bow', 'A rope that pulls the bow in'],
         'It throws water out to one side, so the bow moves the other way.'),
        ('When does the tug let go?', ['Once the ship is held by her lines', 'As soon as the ship stops', 'Before the ship reaches the berth'],
         'The first lines go ashore, and the tug lets go once the ship is held.'),
    ],
    'lights': [
        ('At night you see only another ship\'s red light. Which side of her are you looking at?', ['Her port side', 'Her starboard side', 'Her stern'],
         'The red sidelight is on the port side, the green one on the starboard side.'),
        ('Two power-driven ships meet head-on. What do they both do?', ['Turn to starboard and pass port to port', 'Turn to port and pass starboard to starboard', 'Both stop'],
         'Both alter course to starboard, so they pass port side to port side.'),
        ('Two ships are crossing. Which one gives way?', ['The one that has the other on her starboard side', 'The bigger one', 'The faster one'],
         'She sees the other ship\'s red light, turns to starboard and passes astern.'),
    ],
    'propulsion': [
        ('Why does a ship move forward when the propeller pushes water aft?', ['The water pushes the propeller forward with an equal force', 'The water pulls the ship along', 'The shaft pushes on the seabed'],
         'Every push has an equal and opposite push back: that reaction is the thrust.'),
        ('Which part passes the thrust from the shaft to the hull?', ['The thrust bearing', 'The rudder', 'The stern tube'],
         'The thrust bearing takes the push of the shaft and passes it to the hull.'),
        ('Why does the rudder do little at very low speed?', ['Little water flows past it', 'It is too small', 'The engine is switched off'],
         'The rudder works by bending the stream of water; with little flow there is little force.'),
    ],
    'anchoring': [
        ('How much chain is usually paid out?', ['Several times the depth of the water', 'Exactly the depth of the water', 'Half the depth of the water'],
         'Most of the chain should lie on the seabed, so it takes several times the depth.'),
        ('What does the chain lying on the seabed do?', ['Keeps the pull on the anchor flat, so it digs in', 'Stops the ship turning with the wind', 'Holds the bow down'],
         'A flat pull makes the anchor dig in; an upward pull would lift it out.'),
        ('Which way does the ship head when she anchors?', ['Into the current or the wind', 'Across the current', 'With the wind behind her'],
         'Heading into the current or the wind, she can stop over the spot and drift back to lay out the chain.'),
    ],
    'cargo': [
        ('Why does an empty ship take on ballast water?', ['To sit deeper and steadier, with the propeller under water', 'To clean her tanks', 'To make her faster'],
         'An empty ship floats high; ballast brings her down so she is steady and the propeller and rudder work.'),
        ('Too much cargo in the middle of the ship bends the hull. What is this called?', ['Sagging', 'Hogging', 'Heeling'],
         'The middle goes down: sagging. Too much weight at the ends gives hogging.'),
        ('Why is ballast water from another port treated before it is pumped out?', ['So it does not carry sea life to a new place', 'So it weighs less', 'So the pumps last longer'],
         'Animals and plants from one sea can do harm in another, so ballast water is treated.'),
    ],
    'stability': [
        ('Through which point does the whole weight of the ship act?', ['The centre of gravity, G', 'The centre of buoyancy, B', 'The metacentre, M'],
         'All the weight on board acts straight down through G.'),
        ('When the ship heels, why does the centre of buoyancy B move?', ['The underwater shape changes', 'The cargo slides', 'The ship gets heavier'],
         'More of the hull goes under water on the low side, so B moves that way.'),
        ('What can happen if G rises above M?', ['The ship heels further over and can capsize', 'The ship comes upright faster', 'Nothing changes'],
         'With G above M, weight and buoyancy turn the ship further over instead of back.'),
    ],
    'jackup': [
        ('How does a jack-up rig get to a new drilling site?', ['Tugs tow it', 'It sails on its own engines', 'It walks on its legs'],
         'It has no engines to sail far, so tugs tow it like a barge.'),
        ('Why does the hull take on ballast before it jacks up?', ['To press the legs firmly into the seabed', 'To make the hull lighter', 'To clean the legs'],
         'The extra weight, the preload, tests and sets the legs before the hull is lifted.'),
        ('What is the air gap?', ['The clearance between the waves and the hull', 'The space inside the legs', 'The gap between two rigs'],
         'The hull is raised high enough that the biggest waves pass underneath.'),
    ],
    'locks': [
        ('What fills the lock chamber when a ship goes up?', ['Water flowing down from the higher canal', 'Big pumps', 'Rain and rivers'],
         'No pumps are needed: the water runs downhill by itself through tunnels.'),
        ('Why is the lower gate closed before the chamber fills?', ['So the water cannot run out to the lower canal', 'To stop other ships coming in', 'To hold the ship still'],
         'Shut on both sides, the chamber can fill up to the higher level.'),
        ('How does a ship go down through a lock?', ['The chamber is emptied into the lower canal', 'The ship is lowered by cranes', 'The chamber is pumped dry'],
         'It works the other way round: water flows out to the lower canal and the ship floats down.'),
    ],
    'anchorhandling': [
        ('Why do many floating drilling rigs use eight or more anchors?', ['To be held in place in every direction', 'Because one anchor is too heavy', 'To stop the rig sinking'],
         'Anchors spread out all around hold the rig against wind and current from any side.'),
        ('Where does the anchor handling tug carry the anchor?', ['On her open aft deck', 'Hanging from her bow', 'Inside her hold'],
         'The rig\'s crane passes the anchor down to the AHTS\'s open aft deck.'),
        ('How is the mooring line made tight at the end?', ['The rig\'s winch heaves in the chain', 'The tug pulls harder', 'Divers tighten it'],
         'The rig heaves in until the anchor digs in and the line is tight.'),
    ],
    'tankcargo': [
        ('Why is inert gas blown into a tanker\'s cargo tanks?', ['Oil vapour mixed with air can explode', 'To push the oil out faster', 'To keep the oil warm'],
         'Inert gas has very little oxygen, so the vapour above the oil cannot burn.'),
        ('Whose pumps push the oil ashore when a tanker discharges?', ['The ship\'s own cargo pumps', 'Pumps on the terminal', 'No pumps: it flows by itself'],
         'To discharge, the ship\'s pumps push the oil ashore; to load, the pumps ashore push it on board.'),
        ('Why does an empty tanker take on ballast for her next voyage?', ['Empty, she floats much higher', 'To clean the cargo tanks', 'To carry water to the next port'],
         'Ballast brings her down to a safe draught for the voyage.'),
    ],
    'roro': [
        ('What does a ro-ro ship carry?', ['Cargo on wheels', 'Containers stacked in cells', 'Oil and gas'],
         'Ro-ro means roll-on, roll-off: cars, trucks and trailers drive on and off.'),
        ('Why is every vehicle lashed to the deck?', ['So it cannot shift when the ship rolls', 'So it cannot be stolen', 'To keep it clean'],
         'A load that shifts at sea can damage the ship and make her heel.'),
        ('Why can some decks be raised or lowered?', ['To make room for tall trucks and machinery', 'To make the ship lighter', 'To load faster'],
         'Moving the decks changes the height between them.'),
    ],
    'turning': [
        ('When the rudder is put hard over, which way does the stern first swing?', ['Out, away from the turn', 'Into the turn', 'It does not move'],
         'The water on the rudder pushes the stern sideways, away from the turn.'),
        ('About which point does a ship going ahead turn?', ['A point about a third of her length from the bow', 'Her middle', 'Her stern'],
         'That point is the pivot point: the bow swings in and the stern swings wide.'),
        ('What is the advance?', ['How far she goes ahead by the time her heading has changed 90°', 'How far she moves sideways', 'Her top speed in a turn'],
         'The sideways distance is the transfer; after 180° it is the tactical diameter.'),
    ],
    'loadline': [
        ('What is the freeboard?', ['The height of the side from the deck line down to the water', 'The depth of the ship under water', 'The width of the deck'],
         'Freeboard is hull kept above the water, as a reserve.'),
        ('Why may a ship load deeper in fresh water?', ['Fresh water is less dense, so she rises again in the sea', 'Rivers have no waves', 'Fresh water is heavier'],
         'In the denser sea water she floats higher, back to her sea water mark.'),
        ('The water just touches the bottom of the draught figure for 8.40 m. What is the draught?', ['8.40 m', '8.30 m', '8.50 m'],
         'Where the water touches the bottom of a figure, the draught is that figure. The figures are 10 cm high and 20 cm apart.'),
    ],
    'lifeboats': [
        ('What is the general alarm?', ['Seven or more short blasts and one long blast', 'One long blast', 'Three short blasts'],
         'Everyone puts on warm clothes and a lifejacket and goes to the muster station.'),
        ('Which way does everyone sit in a free-fall lifeboat?', ['Facing aft', 'Facing forward', 'Sideways'],
         'Facing aft, they are pressed into their seats when the boat hits the water.'),
        ('What sets a liferaft free if the ship sinks before it is thrown over?', ['A hydrostatic release', 'The captain\'s radio', 'A timer'],
         'A few metres under water it lets the canister go, and the raft floats up and inflates.'),
    ],
    'helideck': [
        ('Why does a helicopter land into the wind?', ['The rotor gets extra lift at low speed over the ground', 'The pilot can see better', 'It uses less fuel on the way back'],
         'Air flowing over the rotor gives lift, so a headwind helps at low ground speed.'),
        ('How should passengers leave the helicopter?', ['Towards the front, where the pilot can see them', 'Past the tail', 'Whichever way is shortest'],
         'They never walk towards the tail rotor.'),
        ('What shows the pilot which way the wind is blowing?', ['The windsock', 'The H', 'The safety net'],
         'The windsock points downwind.'),
    ],
    'pilot': [
        ('Why does the ship turn so that the pilot ladder is on the lee side?', ['It is out of the wind and waves', 'It is nearer the bridge', 'The pilot boat must come from the bow'],
         'On the lee side the water is calmer for the pilot boat and the climb.'),
        ('What does flag H mean?', ['I have a pilot on board', 'I need a pilot', 'I am turning to starboard'],
         'Flag G means "I need a pilot"; flag H that the pilot is on board.'),
        ('Who is in command of the ship while the pilot is on board?', ['The captain', 'The pilot', 'The harbour master'],
         'The pilot advises; the captain stays in command.'),
    ],
    'trawl': [
        ('What holds the mouth of a trawl net open?', ['Water pushing on the angled trawl doors', 'A steel frame', 'The trawler\'s speed alone'],
         'The water spreads the doors apart; floats lift the top of the net.'),
        ('About how fast does a trawler tow her net?', ['3 to 4 knots', '15 to 20 knots', 'Under 1 knot'],
         'Towing is slow, so the net stays near the seabed.'),
        ('Where in the net does the catch gather?', ['In the cod-end', 'In the trawl doors', 'At the groundrope'],
         'The cod-end is the narrow end of the net.'),
    ],
    'stowage': [
        ('In the slot number 140384, what is 84?', ['The tier, on deck', 'The bay', 'The row'],
         'Bay 14, row 03, tier 84: tiers from 82 up are on deck.'),
        ('Why do containers in the hold need no lashing?', ['The cell guides hold the stacks', 'They are too heavy to move', 'The hatch covers press them down'],
         'Upright steel rails divide the hold into cells that hold each stack.'),
        ('Where do heavy containers go in the stow plan?', ['Low down', 'High up', 'On the hatch covers'],
         'Heavy containers low and light ones high keep the ship stable.'),
    ],
    'shipbuild': [
        ('What is a block?', ['A big piece of the hull, welded from panels', 'A wooden support under the keel', 'A single steel plate'],
         'Panels are welded into box-shaped blocks, already fitted with pipes and cables.'),
        ('What is the keel laying?', ['Placing the first block in the building dock', 'Painting the keel', 'The ship\'s first voyage'],
         'It is often marked with a ceremony and a coin under the block.'),
        ('How does a ship built in a dock float for the first time?', ['The dock is flooded', 'Cranes lift her into the sea', 'She is pushed down a slipway'],
         'Other yards build on a sloping slipway and let the hull slide into the water.'),
    ],
    'hogsag': [
        ('A wave crest is under the middle of the ship and troughs are at both ends. How does she bend?', ['Hogging: the middle up', 'Sagging: the middle down', 'She does not bend'],
         'The ends lose support and drop, so the middle bends up.'),
        ('When a ship hogs, what happens to the deck?', ['It is pulled apart', 'It is squeezed', 'Nothing'],
         'The deck is on the outside of the bend, so it is stretched; the bottom is squeezed.'),
        ('Why do the deck and bottom get the thickest plates?', ['Like the flanges of an I-beam, they carry most of the bending', 'They get wet most', 'They are walked on'],
         'The hull works as one long box girder; the parts furthest from the middle carry most of the bending.'),
    ],
    'materials': [
        ('Why do fast ferries often use aluminium?', ['It weighs about half as much as steel for the same strength', 'It is cheaper than steel', 'It is easier to weld'],
         'Less weight means more speed; aluminium costs more and is harder to weld.'),
        ('Why are minehunters built of composite?', ['It is not magnetic', 'It is the strongest material', 'It does not burn'],
         'A steel hull would set off magnetic mines.'),
        ('Why are steel and aluminium joined with a special bonded strip?', ['They cannot simply be welded and corrode when touching in sea water', 'To make the joint look neat', 'To save weight'],
         'The bonded strip lets each metal be welded to its own kind.'),
    ],
    'corrosion': [
        ('What does steel need to rust?', ['Water and oxygen', 'Only heat', 'Only sunlight'],
         'Salty sea water makes rusting much faster.'),
        ('What does a sacrificial anode do?', ['It corrodes instead of the steel', 'It makes the paint stick', 'It keeps barnacles off'],
         'Zinc or aluminium corrodes more easily than steel, so it is sacrificed.'),
        ('Why does a fouled hull cost money?', ['It is rough, so the ship needs more fuel', 'It is heavier to lift in dock', 'It changes the ship\'s colour'],
         'A fouled hull may need a third more fuel for the same speed.'),
    ],
    'sailing': [
        ('Where can a sailing boat not sail?', ['Straight into the wind', 'With the wind from the side', 'With the wind from behind'],
         'Within about 40° to 45° of the wind the sails only flap, so she sails a zigzag instead.'),
        ('What stops the yacht sliding sideways?', ['The keel', 'The rudder alone', 'The boom'],
         'The keel works like a wing in the water and holds against the sideways pull of the sails.'),
        ('The front edge of the sail flaps. What does the crew do?', ['Pull the sheet in until it just stops', 'Let the sheet out further', 'Take in a reef'],
         'A flapping luff means the sail is too far out for this course.'),
        ('Why can a gybe be dangerous?', ['The boom can sweep across fast and hard', 'The yacht stops dead', 'The keel comes out of the water'],
         'That is why the sheet is pulled in first and everyone keeps their head down.'),
    ],
}

# one short box per technical lesson: the school topic behind it
PHYS = {
    'stability': ('Moments and centre of gravity', 'A force that acts at a distance from a pivot makes a turning effect, a moment: force times distance. The righting moment is the weight of the ship times GZ. It is the same idea as a seesaw.'),
    'cargo': ('Archimedes\' principle', 'A floating body pushes aside its own weight of water. Load 1,000 tonnes of cargo and the ship sinks until she pushes aside 1,000 tonnes more water.'),
    'loadline': ('Density', 'Density is mass divided by volume. Sea water (about 1.025 t/m³) is denser than fresh water (1.000 t/m³), so the same ship has to push aside more volume of fresh water, and floats deeper.'),
    'hogsag': ('Forces on a beam', 'A plank resting on two supports bends down in the middle: its top is squeezed and its bottom stretched. A hull bends the same way, with the water as the support.'),
    'propulsion': ('Newton\'s third law', 'Every force has an equal and opposite force. The propeller pushes water back, and the water pushes the propeller, and the ship, forward.'),
    'locks': ('Water finds its own level', 'Connected water flows from high to low until both levels are equal. That is why the chamber fills from the higher canal with no pump.'),
    'corrosion': ('Oxidation and the reactivity series', 'Rust forms when iron reacts with oxygen and water. Zinc is higher in the reactivity series than iron, so it reacts first and protects the steel.'),
    'helideck': ('Lift', 'A rotor blade makes lift from the air flowing over it. Lift grows with the speed of that air, so a headwind gives more lift at the same speed over the ground.'),
    'turning': ('Circular motion', 'To move in a circle, a body needs a force towards the centre. For a ship that force comes from the water pushing on her side as she slides through the turn.'),
    'anchoring': ('Friction and the direction of a force', 'A pull along the seabed makes the anchor dig in; a pull upward lifts it out. The chain\'s own weight keeps the pull low and flat.'),
    'tankcargo': ('The fire triangle', 'A fire needs fuel, oxygen and heat. Inert gas takes away the oxygen, so the oil vapour in the tank cannot burn.'),
    'materials': ('Properties of materials', 'Strength, density, stiffness and resistance to corrosion decide which material suits which job. A light, strong material suits a fast boat, a cheap, easy-to-weld one a big cargo ship.'),
    'sailing': ('Splitting a force into parts', 'One slanting force can be split into two at right angles. The pull of the sail has a large sideways part and a small forward part. The keel balances the first, so only the second is left to move the yacht.'),
}

# key words before each lab: (word, plain explanation)
PREP = {
    'stability': [
        ('Displacement', 'The weight of the whole ship and everything on board, in tonnes. It equals the weight of the water she pushes aside.'),
        ('KG', 'The height of the centre of gravity G above the keel. Cargo loaded high raises it.'),
        ('GM', 'The metacentric height: how far the metacentre M is above G. The bigger it is, the stiffer the ship.'),
        ('GZ', 'The righting lever: the sideways distance between weight and buoyancy when the ship is heeled. Like the arm of a seesaw, a longer one turns her back harder.'),
        ('Free surface', 'Liquid sloshing in a half-full tank moves to the low side and works like a higher G.'),
    ],
    'hogsag': [
        ('Buoyancy along the ship', 'The water pushes up on every metre of the bottom. Where the ship floats deeper, it pushes harder.'),
        ('Shear force', 'The force that tries to slide one part of the hull past the next, like scissors. It is largest where a heavy part meets a light one.'),
        ('Bending moment', 'The turning effect that bends the hull, like a plank carried on two people\'s shoulders bending under a load in the middle.'),
        ('Allowed values', 'The biggest shear force and bending moment the hull may take, set when the ship is designed. The loading computer checks them.'),
        ('MN and MN·m', 'Meganewtons and meganewton metres. 1 MN is about the weight of 100 tonnes.'),
    ],
}


def order(q, n):
    """A fixed shuffle for a question: where the right answer goes among n options."""
    return sum(map(ord, q)) % n
