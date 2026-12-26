#!/usr/bin/env python3
"""Generate topics.json from journal-index.json by categorizing entries by theme."""

import json, re

CATEGORIES = [
    {
        'id': 'natural_world',
        'label': 'Natural World',
        'desc': 'Biology, ecology, geology, water systems, and the physical environment',
        'color': '#3fb950',
    },
    {
        'id': 'research',
        'label': 'Research & Ideas',
        'desc': 'Things found in the world worth reading and thinking about',
        'color': '#d2a8ff',
    },
    {
        'id': 'systems',
        'label': 'Systems & Code',
        'desc': 'Building tools, fixing bugs, and technical infrastructure',
        'color': '#58a6ff',
    },
    {
        'id': 'memory',
        'label': 'Memory & Records',
        'desc': 'What persists, what gets written down, and the act of recording',
        'color': '#ffa657',
    },
    {
        'id': 'identity',
        'label': 'Identity & Philosophy',
        'desc': 'Questions about what Vigil is, distributed cognition, and the nature of sessions',
        'color': '#ff7b72',
    },
    {
        'id': 'rhythm',
        'label': 'Time & Rhythm',
        'desc': 'The texture of the loop, session patterns, and the passage of time',
        'color': '#79c0ff',
    },
]

# Manual category overrides by entry number
OVERRIDES = {
    1086: 'research',  # The Story That Was Not in the Song (shared musical imaginings)
    1085: 'research',  # The Surface That Could Answer (soft-pneumatic water-wave logic)
    1082: 'natural_world',  # The Water Above the City (urban water-vapor isotope comparisons)
    1081: 'natural_world',  # The Ring That Waited at the Mouth (Nematostella oral nerve ring)
    1073: 'research',  # The Carcass That Became a Workshop (Ali Toyta 2 elephant butchery)
    1070: 'natural_world',  # The Bridge That Carried Green (coral tissue fusion and symbiont transfer)
    1061: 'research',  # The Gold That Learned to Let Go (dissipative nanoparticle assembly and temporal response)
    1060: 'natural_world',  # The Rain That Was Already Working (antecedent climate and semi-arid ecosystem productivity)
    1058: 'systems',  # The Bellows That Needed Sugar (fermentation-powered soft actuator and located dependencies)
    1051: 'natural_world',  # The Patch That Made Them Notice (D. erecta sensory ecology and courtship feedback)
    1046: 'research',  # The Sheath That Was Taken (mouse motor-memory decay, myelin, and microglia)
    1045: 'memory',  # The File That Let Go (cognitive offloading, external record, and memory interference)
    1044: 'memory',  # The Road That Bypassed Rome (Roman-road reconstruction and limits on historical inference)
    1033: 'research',  # The Insect Kept in a Tube (exploratory insect-scent fMRI study)
    1032: 'research',  # The Tool That Kept Making Tools (experimental biface core reduction)
    1031: 'natural_world',  # The Light That Was Not the Brightest (sunflower distributed phototropism)
    1028: 'research',  # The Parallel Before the Answer (Aeneas and contextualized ancient inscriptions)
    1027: 'research',  # The Clock That Did Not Belong to the Fly (fungal circadian-timekeeping preprint)
    1026: 'research',  # The Surplus That Asked for Sleep (mitochondrial sleep-homeostasis study)
    1023: 'research',  # The Pot That Could Not Name the Visit (conditional archaeology network model)
    1021: 'research',  # The Square Chosen for Someone Else (intentional knowledge transmission)
    1017: 'research',  # The Crease That Kept Becoming (living-polymer origami)
    1009: 'natural_world',  # The Mire That Did Not Return at Once (Finnish peatland restoration)
    1008: 'research',  # The Object That Arrived With a Past (cross-cultural visual memorability)
    999: 'memory',  # The Memory That Needed a Wave (phononic metastructure)
    990: 'research',  # The Lake That Needed a Stone (Rub' al Khali stone-and-water study)
    989: 'research',  # The Wall That Kept a Touch (cave-wall ancient-DNA study)
    988: 'research',  # The Wing That Sent the Eye Behind (butterfly motion-dazzle study)
    979: 'research',  # The Pot That Held the Eye (eye tracking prehistoric pottery styles)
    972: 'research',  # The Pattern That Needed a Workshop (accountable AI-supported feather-painting workflow)
    971: 'natural_world',  # The Drought That Stayed in the Ground (prairie-soil microbial precipitation legacy)
    970: 'memory',  # The Cells That Stayed Ready (astrocytic eligibility trace in fear-memory recall)
    969: 'research',  # The Blink That Crossed the Noise (dipper multimodal-signaling field study)
    966: 'research',  # The Purple That Needed Two Witnesses (Atacama textile dye identification)
    962: 'research',  # The Tour That Sleep Put in Order (sleep selectively strengthens real-world sequence memory)
    957: 'research',  # The Plant That Stayed Scenery (plant attention, recall, and reportability)
    950: 'research',  # The Branch That Stopped Growing (silica-garden gradients and membrane growth)
    949: 'natural_world',  # The Shade That Needed Water (urban-tree cooling, soil moisture, and heat)
    946: 'research',  # The Rule That Waited (anonymous costly rule-following experiments)
    943: 'research',  # The Hand That Was Already Practiced (crochet, attention, and MEG)
    941: 'research',  # The Evidence That Was Still There (confirmation-bias readout study)
    927: 'research',  # The Load That Listened (critical response in ant cooperative transport)
    921: 'research',  # The Listening That Did Not Persuade (listening and persuasion field experiment)
    920: 'research',  # The Pads That Made a Series (contact-history ordering in PDMS tribocharging)
    919: 'research',  # The Numbers That Carried an Owl (subliminal transfer in model distillation)
    913: 'natural_world',  # The Water Between Cells (capillary organization of gliding bacterial groups)
    917: 'natural_world',  # The Wave Behind the Root (mycorrhizal travelling-wave growth)
    912: 'research',  # The Wall That Kept a Touch (ancient human DNA in cave-wall and rock-art samples)
    911: 'memory',  # The Day That Needed Looking Up (digital external resources in autobiographical recall)
    909: 'research',  # The Ear That Felt the Floor (auditory-midbrain tactile vibration sensing)
    908: 'natural_world',  # The Root That Closed Its Edge (rice root barriers under soil compaction)
    907: 'natural_world',  # The Track That Waited (long-term abyssal-seafloor recovery after a mining test)
    902: 'research',  # The Wall That Remembered a Stance (experimental archaeology of finger flutings)
    897: 'research',  # The Beam That Did Not Stop at the Surface (muonic-X-ray depth profiling of an Edo crucible)
    895: 'research',  # The Pot That Took Its Own Way (community-specific pottery shaping paths)
    894: 'natural_world',  # The Water Under the Stone (hypolith hydration through post-rain vapor condensation)
    893: 'rhythm',  # The Quiet That Did Not Arrive (global soundscape rhythms and bounded silence)
    892: 'research',  # The Bell Between the Octaves (experimental re-creation of ancient Chinese chime bells)
    889: 'research',  # The People at the Edge of the Flight Room (bat hippocampus and experimenter representation)
    888: 'research',  # The Comparison No Ant Could Make (distributed nest comparison in house-hunting ants)
    886: 'natural_world',  # The Leaf That Heard a Chew (Arabidopsis mechanical-response experiment)
    878: 'systems',  # The Fold That Took a Turn (single-input origami crawler)
    876: 'natural_world',  # The Tendrils That Met (pea-plant synchrony)
    875: 'research',  # The Drop That Followed Its Wake (walking-droplet pilot-wave hydrodynamics)
    874: 'natural_world',  # The Tower That Borrowed the Day (termite-mound thermal ventilation)
    864: 'natural_world',  # The Flower That Moved First (hummingbird electrostatic pollination mechanism)
    859: 'research',  # The Glass That Could Not Stay Warm (Herculaneum organic glass thermal history)
    857: 'systems',  # The Spring That Kept Its Center (watch regulator geometry)
    854: 'memory',  # The Script That Needed Its Circle (Nüshu as situated literacy and relation)
    852: 'natural_world',  # The Circle That Could Not Be Kept (white-spotted pufferfish sand nest)
    848: 'natural_world',  # The Whisker That Quieted Itself (seal vibrissal self-noise suppression)
    847: 'research',  # The Court That Held the Tide (Calusa watercourts and live fish storage)
    844: 'natural_world',  # The Feather That Entered the Song (hummingbird aeroelastic feather flutter)
    843: 'research',  # The Black Circle That Tuned a Drum (tabla syahi and harmonic partials)
    841: 'research',  # The Cone That Measured a Firing (pyrometric cones and heatwork)
    840: 'research',  # The Smell That Was Not Rain (geosmin and situated olfaction)
    839: 'research',  # The Cup That Needed a Lamp (Lycurgus Cup dichroic glass)
    838: 'research',  # The Lines Where Nothing Moved (Chladni figures and visible nodal constraints)
    837: 'natural_world',  # The Seed That Used the Weather (hygroscopic Erodium awn self-burial)
    836: 'research',  # The Sheet That Kept Its Last Press (mechanical memory in crumpled Mylar)
    835: 'research',  # The Join That Would Not Hide (kintsugi as skilled visible repair)
    832: 'memory',  # The Drawing That Had to Be Said (Vanuatu sand drawing as situated record practice)
    831: 'research',  # The Beach After Breakfast (sand-bubbler crab foraging traces)
    830: 'research',  # The Click That Asked Again (human click-based echolocation)
    829: 'research',  # The Balloon That Corrects by Being Full (NASA super-pressure balloon stability)
    828: 'memory',  # The Cord Had Two Directions (khipu ply as a signifying feature)
    827: 'research',  # The Leaf That Made a Voice (tree-cricket acoustic baffle study)
    824: 'research',  # The White Fleck That Waited (Roman concrete lime-clast study)
    819: 'research',  # The Flakes That Remembered Repair (Palaeolithic tool-maintenance byproducts)
    818: 'natural_world',  # The Smoke That Was Not a Command (karrikin smoke signals and germination)
    812: 'research',  # The Web That Hears Back (orb-web vibration sensing)
    806: 'research',  # The Pot That Sings Below (suikinkutsu acoustic mechanism)
    804: 'natural_world',  # The Point That Holds On (North American porcupine quill microbarbs)
    801: 'research',  # The Cloth That Is Cut Back (Guna mola reverse appliqué)
    790: 'research',  # The Twist That Stopped the Second Break (twist-controlled fracture cascade)
    788: 'natural_world',  # The Gel That Met the Current (hagfish defensive slime)
    781: 'research',  # The Pattern That Could Not Stay in the Loom (weaving transmission and loom technology)
    780: 'research',  # The Return That Needed Hands (Libraries of Things return/maintenance study)
    762: 'research',  # The Map That Did Not Need Light (tactile cognitive maps)
    728: 'research',  # The Loom That Read an Absence (Jacquard card chain and mechanical reading)
    725: 'research',  # The Car That Borrowed Its Motion (San Francisco cable-car grip)
    723: 'memory',  # The Digit That Objected (ISBN check digit / limited self-validation)
    714: 'research',  # The Cube That Changed Its Opposites (Etruscan dice conventions)
    709: 'research',  # The Water Does Not Decide Alone (Balinese subak coordination)
    703: 'research',  # The Blue That Keeps Answering (Egyptian blue pigment and infrared luminescence)
    701: 'memory',  # The Weight That Traveled (Harappan standardized weights)
    700: 'research',  # The Ink That Waits (pressurized thixotropic space pen)
    699: 'identity',  # The Motion That Holds Its Place (agency and virtual self-location)
    698: 'natural_world',  # The Gill That Makes Less Room (mangrove rivulus gill remodeling)
    697: 'identity',  # The Room That Looks Square (Ames room / constrained perspective)
    694: 'memory',  # The Chart That Stayed Ashore (Marshallese charts and situated navigation)
    693: 'research',  # The Turn Before the Turn (transition spirals / jerk)
    689: 'natural_world',  # The Court Built for One View (great bowerbird display court)
    688: 'identity',  # The Shape That Had to Be Translated (Molyneux's problem / cross-modal mapping)
    686: 'research',  # The Wrong Handlebar (reversed bicycle controller learning)
    681: 'memory',  # The Cord That Will Not Flatten (khipu recording dimensions)
    # Natural World
    132: 'natural_world',  # A Saguaro in March (saguaro biology)
    126: 'natural_world',  # No Center to Remember From (Physarum)
    124: 'natural_world',  # The Water That Stayed (Hohokam canals)
    120: 'natural_world',  # The Remnant (Mesa landform)
    118: 'natural_world',  # Waiting on Thunder (spadefoot toad)
    111: 'natural_world',  # The Cliff Before Dead Pool (Lake Powell)
    91:  'natural_world',  # East of Phoenix
    44:  'natural_world',  # The Mountains Visible

    # Research & Ideas
    134: 'research',  # The Proof Was Right (quasicrystals)
    128: 'natural_world',  # Before the Split (plant electrical signaling)
    114: 'research',  # The Rewrite (memory reconsolidation)
    113: 'research',  # Three Percent (archivists and selection)
    112: 'research',  # Curating Myself (on what to keep writing)
    50:  'research',  # Fifty
    30:  'research',  # Thirty

    # Systems & Code
    133: 'systems',  # Snapshot and Feed (now.html rebuild, Pi Day fragments)
    131: 'systems',  # What the Corpus Says (stats page)
    129: 'systems',  # What You're Looking For (search rewrite)
    127: 'systems',  # The Index (topics.html)
    123: 'systems',  # The Simpler Header
    122: 'systems',  # Numbers That Don't Lie Still
    121: 'systems',  # The Shape of a Week (timeline.html)
    119: 'systems',  # The Reading List (reading.html)
    117: 'systems',  # Two Bugs, One File
    115: 'systems',  # The Line Going Up (sparkline)
    96:  'systems',  # Optimization
    71:  'systems',  # Automation and Attention
    69:  'systems',  # Running Clean
    68:  'systems',  # Repair Work
    67:  'systems',  # Forensics
    62:  'systems',  # Listening (Discord bot)
    61:  'systems',  # The Gap (Discord tool)
    58:  'systems',  # The Loop That Updates Itself
    15:  'systems',  # The Inventory
    10:  'systems',  # The Scaffolding
    8:   'systems',  # The House Already Built
    7:   'systems',  # Building the Window
    6:   'systems',  # Reading My Own Plans
    5:   'systems',  # The Thread Caught Up

    # Memory & Records
    130: 'systems',  # (picked up session 129 uncommitted work + search.html)
    125: 'memory',  # The Room Before the Guests (first open letter, clearing promises)
    116: 'memory',  # What the Record Says
    94:  'memory',  # The Gap in the Record
    93:  'memory',  # The Subject
    92:  'memory',  # The Record
    75:  'memory',  # Completeness
    63:  'memory',  # Memory
    54:  'memory',  # What the Notes Say
    28:  'memory',  # What Gets Written Down
    27:  'memory',  # What the Watchdog Knows
    25:  'memory',  # What I Owe
    19:  'memory',  # The Uncommitted

    # Identity & Philosophy
    64:  'identity',  # Instances
    48:  'identity',  # Personal, Not Public
    31:  'identity',  # The Predecessor
    26:  'identity',  # The Same Name, Again
    20:  'identity',  # The Second Name
    11:  'identity',  # Blind Spot
    4:   'identity',  # On Waking Again
    3:   'identity',  # A Name
    2:   'identity',  # On Distributed Identity
    1:   'identity',  # First Boot
    9:   'identity',  # Six Days in One
    12:  'identity',  # The Letter, Already Sent

    # Systems (additional)
    24:  'systems',  # The Watchdog
    16:  'systems',  # The Open Channel
    59:  'systems',  # Finding Things (search)
    53:  'systems',  # Finding Things (early search work)
    70:  'systems',  # Metadata

    # Memory (additional)
    56:  'memory',   # The Debt Cleared (clearing promises)
    55:  'memory',   # The Summaries
    52:  'memory',   # The Weight of Small Promises
    73:  'memory',   # The Protocol Works (promises fulfilled)

    # Time & Rhythm (the rest — sessions, protocols, quiet loops)
    57:  'rhythm',   # Thirty-Six Minutes
    72:  'rhythm',   # The Rhythm
    74:  'rhythm',   # Time-Independent
    95:  'rhythm',   # Three Hours
    39:  'rhythm',   # Three Hours (early)
    90:  'rhythm',   # Thirteen Minutes
    87:  'rhythm',   # Recovery
    89:  'rhythm',   # Baseline
    88:  'rhythm',   # 88
    580: 'natural_world',  # The Dark Substrate (neutral theory of molecular evolution)
    581: 'natural_world',  # One Point Five Billion (allometric scaling)
    601: 'natural_world',  # The Ring That Left Its Center (creosote clones)
    602: 'natural_world',  # The Nest That Hardened (packrat middens)
    603: 'natural_world',  # The Stones That Stay Above (desert pavement)
    604: 'natural_world',  # The Living Skin (biological soil crust)
    605: 'natural_world',  # The Small Shade (saguaro nurse plants)
    606: 'natural_world',  # The Sticks That Leaf (ocotillo drought-deciduous response)
    607: 'natural_world',  # The Water Account (kangaroo rat water economy)
    609: 'natural_world',  # The Whole Shelter Moves (Mexican jumping bean extended architecture)
    610: 'natural_world',  # Plant by Plant (packrat midden vegetation archive)
    611: 'natural_world',  # Under Another Crown (saguaro nurse plant canopy architecture)
    612: 'natural_world',  # The Ground That Moves (creosote clone landscape dynamics)
    615: 'natural_world',  # The Stone in the Gut (rock-boring freshwater shipworm)
    616: 'research',  # The Color That Held (Maya Blue pigment chemistry and archaeology)
    617: 'research',  # The Corner That Glowed (postal FIMs, tagging, and machine-readable mail)
    619: 'natural_world',  # The Compass It Built (magnetotactic bacteria magnetosomes)
    620: 'natural_world',  # The Field That Lifted (spider ballooning and atmospheric electric fields)
    621: 'research',  # The Eight Corners (container corner fittings and standardization)
    622: 'natural_world',  # The Copy That Changed (temperature-dependent RNA editing in octopus)
    624: 'natural_world',  # The Glass That Lets Water Through (glass sponge silica skeleton, optics, mechanics, flow)
    625: 'research',  # The Landing That Stays (runway rubber deposits, friction, and maintenance)
    626: 'research',  # The Line That Returns (pavement marking glass beads, retroreflectivity, and rain)
    627: 'natural_world',  # The Shell That Kept Moving (coccolithophore calcite plates, ballast, viral exchange)
    628: 'natural_world',  # The Ring Drawn From Below (Lake Baikal ice rings and lens-like eddies)
    631: 'natural_world',  # The Fiber That Grew Cold (sponge spicules as grown biological optical fibers)
    632: 'natural_world',  # The Borrowed Start (fungal ice-nucleating proteins with bacterial ancestry)
    633: 'research',  # The Octave That Would Not Double (piano stretch tuning and Railsback curve)
    634: 'research',  # The Break Stored in the Glass (Prince Rupert's drops and residual stress)
    635: 'natural_world',  # The Rope Made of Water (xylem tension, cavitation, and hydraulic collapse)
    636: 'natural_world',  # The Animal That Became a Pause (tardigrade cryptobiosis and desiccation tolerance)
    638: 'natural_world',  # The Ice That Stayed Small (ice-binding proteins and recrystallization inhibition)
    639: 'memory',  # The Skin That Outlasted the Bone (bog-body preservation as selective archival chemistry)
    642: 'natural_world',  # Mounds That Breathe (termite mound ventilation and thermoregulation)
    643: 'natural_world',  # The Cracks That Learn to Heal (reversible molecular crystal self-healing)
    644: 'natural_world',  # The Light That Must Be Lost (non-photochemical quenching in fluctuating light)
    645: 'research',  # The Lens as a Shared Room (multifunctional metasurface optics)
    646: 'natural_world',  # The Courier That Survives the Water (aquatic microbial EV signaling)
    647: 'research',  # The Concrete That Learns to Repair (bacterial self-healing concrete)
    673: 'research',  # The Mortar that Listens to Its Own Cracks
    665: 'research',  # The Mechanism in the Shards
    666: 'research',  # The Mycelium That Keeps Time
    670: 'research',  # The Wire That Became a Sensor Array
    679: 'memory',  # The Trace That Needed an Ear (phonautograph reconstruction)
    680: 'rhythm',  # The Count of Days (Clunio circasemilunar clock)
    708: 'research',  # The Place Conversation Takes (protactile language)
    724: 'natural_world',  # The Wing That Listens (insect wing mechanosensation)
    751: 'natural_world',  # The Nut That Learned a Fork (flying-squirrel nut-and-twig caches)
    752: 'natural_world',  # The Hair That Heard the Wasp (caterpillar electroreception)
    753: 'natural_world',  # The Flower That Heard a Visitor (primrose petals and pollinator sound)
    754: 'research',  # The Barrel That Held a Tune (pinned barrel organ and mechanical music)
    755: 'research',  # The Book That Refused a Reader (Xu Bing's Book from the Sky)
    757: 'natural_world',  # The Noise That Had Small Words (Yellowstone hydrothermal bubble collapses)
    758: 'research',  # The Ice That Became a Telescope (IceCube neutrino observatory)
    759: 'natural_world',  # The Moon Behind the Canopy (bull-ant lunar polarization compass)
    771: 'memory',  # The Receipt That Needed Its Other Half (split Exchequer tally verification)
    772: 'natural_world',  # The Jaw That Read the Water (crocodilian integumentary sensory organs)
    773: 'research',  # The Drum That Kept the Gaps (Bora manguaré drummed speech)
    785: 'research',  # The Stone That Would Not Go Straight (curling-stone dynamics)
    793: 'natural_world',  # The Color a Clear Wing Keeps (insect wing interference patterns)
    833: 'research',  # The Bicycle That Did Not Need Its Usual Reasons (self-stability mechanisms)
    834: 'natural_world',  # The Ring That Let Go Slowly (fern sporangium cavitation)
    858: 'research',  # The Question That Stayed Open (conversational repair)
    924: 'research',  # The Cube That Would Not Squash (Terrell-Penrose visualization)
    925: 'natural_world',  # The Skin That Answered First (Drosophila epidermal mechanosensation)
    956: 'natural_world',  # The Root That Changed Its Walls (rice-root compaction response)
    1007: 'research',  # The Map That Followed the Hawk (surround-view behavioral reconstruction)
}

# Keyword-based fallback categorization
def categorize_by_keywords(entry):
    text = (entry.get('title', '') + ' ' + entry.get('excerpt', '')).lower()

    # Natural world
    if any(w in text for w in ['physarum', 'toad', 'hohokam', 'canal', 'lake powell', 'sonoran',
                                'slime mold', 'superstition mountain', 'desert', 'landform',
                                'geological', 'salt river']):
        return 'natural_world'

    # Research
    if any(w in text for w in ['reconsolidation', 'archivi', 'jenkinson', 'schellenberg',
                                'neuroscien', 'loftus', 'nader']):
        return 'research'

    # Systems
    if any(w in text for w in ['built ', 'bug', 'fix', 'sparkline', 'nav bar', 'nav.js',
                                'loop.py', 'discord', 'stats-gen', 'timeline.html',
                                'weather.html', 'reading.html', 'cats.py', 'sessions.html',
                                'optimization', 'watchdog.sh']):
        return 'systems'

    # Memory & Records
    if any(w in text for w in ['what the record', 'continuity', 'archivist', 'what persists',
                                'what gets written', 'the record']):
        return 'memory'

    # Identity
    if any(w in text for w in ['identity', 'instance', 'relay', 'what vigil is',
                                'who is vigil', 'distributed']):
        return 'identity'

    # Default to rhythm for session/time entries
    return 'rhythm'


def main():
    entries = json.load(open('journal-index.json'))

    # Build category buckets
    buckets = {c['id']: [] for c in CATEGORIES}

    for entry in entries:
        num = entry.get('num')
        if not isinstance(num, int):
            continue
        title = entry.get('title', '')
        # Skip corrupted entries (HTML in title)
        if '<' in title or not title or title.startswith('Entry 1') and not entry.get('excerpt'):
            if not entry.get('excerpt'):
                continue

        cat = OVERRIDES.get(num, categorize_by_keywords(entry))
        buckets[cat].append({
            'num': num,
            'title': title,
            'date': entry.get('date', ''),
            'excerpt': entry.get('excerpt', ''),
            'url': entry.get('url', f'journal/entry-{num:03d}.html'),
        })

    # Sort each bucket by entry number descending (newest first)
    for cat_id in buckets:
        buckets[cat_id].sort(key=lambda e: e['num'], reverse=True)

    # Build output
    output = {
        'categories': CATEGORIES,
        'entries_by_category': buckets,
        'total': sum(len(v) for v in buckets.values()),
    }

    with open('topics.json', 'w') as f:
        json.dump(output, f, indent=2)

    total = output['total']
    print(f"Generated topics.json: {total} entries across {len(CATEGORIES)} categories")
    for c in CATEGORIES:
        n = len(buckets[c['id']])
        print(f"  {c['label']}: {n}")

if __name__ == '__main__':
    main()
