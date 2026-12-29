"""The puzzles for Jake's Leftovers, and a check that they're put together properly.

To add one, copy a puzzle in PUZZLES, change it, and run this from the project folder:

  python -m games.daily.leftovers.puzzles

A puzzle has:

  boxes      three boxes: what links the words, then the four words
  leftovers  the two words that fit in none of the boxes
  link       what links the leftovers
  wrong      three wrong guesses at that link. None may be true of both leftovers
  also       (optional) words that would fit another box too. Write down every one you can
             think of: the check then makes sure there's still only one way to pack it all
  proof      (needed for word tricks) what each word turns into or hides, in the same order.
             The first word of the label says which trick it is: see TRICKS

Write 'Go before "paper"' or 'Go after "sun"' for words that go with another word. The
check compares those across all the puzzles.
"""

import re
from itertools import combinations

PUZZLES = [
    {
        "boxes": {
            "Parts of a tree": "BARK TRUNK ROOT TWIG",
            "Sounds a dog makes": "GROWL YAP HOWL WHIMPER",
            "Bags and cases": "SUITCASE BACKPACK HANDBAG BRIEFCASE",
        },
        "also": {"Sounds a dog makes": "BARK", "Bags and cases": "TRUNK"},
        "leftovers": "PALM SOLE",
        "link": "Both are parts of the body",
        "wrong": ["Both are kinds of tree", "Both are parts of a shoe", "Both are kinds of fish"],
    },
    {
        "boxes": {
            "Ways to cook": "BOIL BAKE STEAM SIMMER",
            "Make fun of": "ROAST RIB KID NEEDLE",
            "Baby animals": "CUB CALF KITTEN FAWN",
        },
        "also": {"Ways to cook": "ROAST", "Baby animals": "KID"},
        "leftovers": "PRESSURE SLOW",
        "link": 'Both go before "cooker"',
        "wrong": ['Both go before "point"', 'Both go before "motion"', 'Both go before "down"'],
    },
    {
        "boxes": {
            "Kinds of fish": "TROUT TUNA COD HADDOCK",
            "Complain": "CARP GROUSE MOAN WHINE",
            "Birds": "CROW FINCH GULL HERON",
        },
        "also": {"Kinds of fish": "CARP", "Birds": "GROUSE"},
        "leftovers": "JELLY SWORD",
        "link": 'Both go before "fish"',
        "wrong": ['Both go before "roll"', 'Both go before "play"', "Both are weapons"],
    },
    {
        "boxes": {
            "Golf clubs": "IRON WEDGE DRIVER PUTTER",
            "Metals": "ZINC COPPER TIN LEAD",
            "Kinds of shoe": "LOAFER SANDAL CLOG SNEAKER",
        },
        "also": {"Metals": "IRON", "Kinds of shoe": "WEDGE"},
        "leftovers": "SOLE LACE",
        "link": "Both are parts of a shoe",
        "wrong": ["Both are kinds of fish", "Both are fabrics", "Both are in a sewing box"],
    },
    {
        "boxes": {
            'Go before "paper"': "SAND WALL TISSUE TRACING",
            "Seen at the beach": "SHELL SURFER UMBRELLA LIFEGUARD",
            "Parts of a castle": "MOAT TOWER DUNGEON DRAWBRIDGE",
        },
        "also": {"Seen at the beach": "SAND", "Parts of a castle": "WALL"},
        "leftovers": "VOLLEY CANNON",
        "link": 'Both go before "ball"',
        "wrong": ['Both go before "fodder"', "Both are tennis shots", "Both are old weapons"],
    },
    {
        "boxes": {
            "Dances": "TANGO WALTZ SALSA REEL",
            "Found at a playground": "SLIDE SEESAW SANDBOX SWING",
            "Fishing gear": "ROD HOOK BAIT NET",
        },
        "also": {"Dances": "SWING SLIDE", "Fishing gear": "REEL"},
        "leftovers": "SURF SKATE",
        "link": 'Both go before "board"',
        "wrong": ["Both are kinds of fish", "Both happen on ice", "Both need big waves"],
    },
    {
        "boxes": {
            "Sound like numbers": "WON TOO FOR ATE",
            'Words for "in addition"': "ALSO PLUS BESIDES LIKEWISE",
            "Had some food": "DINED GRAZED FEASTED SNACKED",
        },
        "also": {'Words for "in addition"': "TOO", "Had some food": "ATE"},
        "leftovers": "BEAT LEAK",
        "link": "Both sound like vegetables",
        "wrong": ['Both mean "won"', "Both are problems with pipes", "Both sound like metals"],
    },
    {
        "boxes": {
            "Card games": "BRIDGE POKER RUMMY HEARTS",
            "At the dentist": "CROWN FILLING BRACES FLOSS",
            "By the fireplace": "LOG GRATE ASH CHIMNEY",
        },
        "also": {"At the dentist": "BRIDGE", "By the fireplace": "POKER"},
        "leftovers": "SPADE RAKE",
        "link": "Both are garden tools",
        "wrong": ["Both are card suits", 'Both go before "work"', "Both are kinds of shovel"],
    },
    {
        "boxes": {
            "Sound like weather": "SON REIGN MISSED DUE",
            "Be in charge": "RULE LEAD GOVERN COMMAND",
            "Relatives": "AUNT NIECE COUSIN UNCLE",
        },
        "also": {"Be in charge": "REIGN", "Relatives": "SON"},
        "leftovers": "KNIGHT HEIR",
        "link": "Both start with a silent letter",
        "wrong": ["Both sound like times of day", "Both are chess pieces", "Both will be king one day"],
    },
    {
        "boxes": {
            "Hide a number": "WEIGHT OFTEN CANINE STONE",
            "Found at a gym": "BENCH TREADMILL DUMBBELL MAT",
            'Go before "tooth"': "WISDOM SWEET MILK BABY",
        },
        "proof": {"Hide a number": "EIGHT TEN NINE ONE"},
        "also": {"Found at a gym": "WEIGHT", 'Go before "tooth"': "CANINE"},
        "leftovers": "POUND CUP",
        "link": 'Both go before "cake"',
        "wrong": ["Both are sums of money", 'Both go before "board"', "Both are trophies"],
    },
    {
        "boxes": {
            "Shuffle the letters to get a fruit": "CHEAP LUMP AMONG MILE",
            "Units of length": "INCH YARD FOOT METER",
            "Raised spots": "BUMP BULGE SWELLING MOUND",
        },
        "proof": {"Shuffle the letters to get a fruit": "PEACH PLUM MANGO LIME"},
        "also": {"Units of length": "MILE", "Raised spots": "LUMP"},
        "leftovers": "RULER QUEEN",
        "link": "Both can sit on a throne",
        "wrong": ["Both are chess pieces", "Both belong in a pencil case", "Both are kinds of bee"],
    },
    {
        "boxes": {
            "Used to do magic": "SPELL CHARM WAND POTION",
            "Jewelry": "BROOCH LOCKET ANKLET TIARA",
            "Stretches of time": "PERIOD ERA DECADE AGE",
        },
        "also": {"Jewelry": "CHARM", "Stretches of time": "SPELL"},
        "leftovers": "WITCH AIR",
        "link": 'Both go before "craft"',
        "wrong": ['Both go before "port"', 'Both go before "hunt"', 'Both go before "hazel"'],
    },
    {
        "boxes": {
            "Golf scores": "BIRDIE PAR BOGEY EAGLE",
            "Birds of prey": "HAWK FALCON OWL VULTURE",
            'Words for "ordinary"': "NORMAL STANDARD TYPICAL USUAL",
        },
        "also": {"Birds of prey": "EAGLE", 'Words for "ordinary"': "PAR"},
        "leftovers": "TEE JAY",
        "link": "Both sound like letters of the alphabet",
        "wrong": ["Both are garden birds", 'Both go before "shirt"', 'Both go before "walk"'],
    },
    {
        "boxes": {
            'Go before "bean"': "KIDNEY JELLY GREEN COFFEE",
            "Organs in the body": "HEART LIVER LUNG BRAIN",
            'Go before "table"': "DINING POOL CARD PICNIC",
        },
        "also": {"Organs in the body": "KIDNEY", 'Go before "table"': "COFFEE"},
        "leftovers": "PEANUT BODY",
        "link": 'Both go before "butter"',
        "wrong": ['Both go before "guard"', 'Both go before "brittle"', 'Both go before "language"'],
    },
    {
        "boxes": {
            "Seen at a boxing match": "RING GLOVE JAB REFEREE",
            "Reach someone by phone": "CALL DIAL BUZZ TEXT",
            "Used in baseball": "BAT BASE MITT HELMET",
        },
        "also": {"Reach someone by phone": "RING", "Used in baseball": "GLOVE"},
        "leftovers": "CRICKET FLY",
        "link": "Both are insects",
        "wrong": ["Both are sports", "Both are ways to travel", "Both are birds"],
    },
    {
        "boxes": {
            "Have a trunk or trunks": "TREE ELEPHANT CAR SWIMMER",
            "Animals at the zoo": "GIRAFFE LION ZEBRA HIPPO",
            "Have keys": "PIANO MAP COMPUTER JAILER",
        },
        "also": {"Animals at the zoo": "ELEPHANT", "Have keys": "CAR"},
        "leftovers": "COMB SAW",
        "link": "Both have teeth",
        "wrong": ["Both have keys", "Both have wings", "Both have hands"],
    },
    {
        "boxes": {
            "Found on a map": "KEY SCALE LEGEND GRID",
            "Old stories": "MYTH FABLE TALE SAGA",
            "Parts of a fish": "FIN GILL TAIL BONE",
        },
        "also": {"Old stories": "LEGEND", "Parts of a fish": "SCALE"},
        "leftovers": "NOTE COMIC",
        "link": 'Both go before "book"',
        "wrong": ['Both go before "relief"', 'Both go before "strip"', 'Both go before "worthy"'],
    },
    {
        "boxes": {
            'Go before "fly"': "BUTTER DRAGON HOUSE FRUIT",
            "Spread on toast": "JAM HONEY MARMALADE MARGARINE",
            "Mythical creatures": "UNICORN MERMAID PHOENIX GIANT",
        },
        "also": {"Spread on toast": "BUTTER", "Mythical creatures": "DRAGON"},
        "leftovers": "TRAFFIC MOON",
        "link": 'Both go before "light"',
        "wrong": ['Both go before "jam"', 'Both go before "walk"', 'Both go before "cone"'],
    },
    {
        "boxes": {
            "Hide a country": "INCUBATE PERUSE ROMANCE MALICE",
            "Kinds of novel": "MYSTERY HORROR FANTASY THRILLER",
            "Look through": "SCAN BROWSE SKIM STUDY",
        },
        "proof": {"Hide a country": "CUBA PERU OMAN MALI"},
        "also": {"Kinds of novel": "ROMANCE", "Look through": "PERUSE"},
        "leftovers": "HATCH PAPER",
        "link": 'Both go before "back"',
        "wrong": ['Both go before "weight"', 'Both go before "clip"', "Both are ways out of an egg"],
    },
    {
        "boxes": {
            "Parts of a ship": "BOW STERN DECK MAST",
            "Strict": "HARSH FIRM TOUGH SEVERE",
            "Ways to greet someone": "NOD WAVE CURTSY SALUTE",
        },
        "also": {"Strict": "STERN", "Ways to greet someone": "BOW"},
        "leftovers": "HAND MILK",
        "link": 'Both go before "shake"',
        "wrong": ['Both go before "rail"', 'Both go before "man"', 'Both go before "cuff"'],
    },
    {
        "boxes": {
            "Computer equipment": "MOUSE KEYBOARD MONITOR PRINTER",
            "Rodents": "RAT SQUIRREL HAMSTER GERBIL",
            "Keep an eye on": "WATCH GUARD OBSERVE MIND",
        },
        "also": {"Rodents": "MOUSE", "Keep an eye on": "MONITOR"},
        "leftovers": "LAP DESK",
        "link": 'Both go before "top"',
        "wrong": ['Both go before "dog"', 'Both go before "chair"', 'Both go before "job"'],
    },
    {
        "boxes": {
            "Words for money": "CASH BREAD DOUGH BUCK",
            "Male animals": "BULL RAM STAG ROOSTER",
            "Sold at a bakery": "BAGEL MUFFIN PIE CROISSANT",
        },
        "also": {"Male animals": "BUCK", "Sold at a bakery": "BREAD DOUGH"},
        "leftovers": "BATTER PITCHER",
        "link": "Both play baseball",
        "wrong": ["Both hold drinks", "Both go into pancakes", "Both work on a farm"],
    },
    {
        "boxes": {
            "Shades of green": "LIME OLIVE MINT EMERALD",
            "Citrus fruits": "LEMON GRAPEFRUIT TANGERINE ORANGE",
            "Gemstones": "RUBY SAPPHIRE OPAL TOPAZ",
        },
        "also": {"Citrus fruits": "LIME", "Gemstones": "EMERALD"},
        "leftovers": "PEEL ZEST",
        "link": "Both come from the outside of a fruit",
        "wrong": ['Both mean "enthusiasm"', "Both are sour drinks", "Both are kinds of knife"],
    },
    {
        "boxes": {
            "Spell a kitchen thing backwards": "GUM TOP NAP REWARD",
            "Words for sleep": "SNOOZE DOZE SIESTA SLUMBER",
            "Candy": "TOFFEE FUDGE CARAMEL LOLLIPOP",
        },
        "proof": {"Spell a kitchen thing backwards": "MUG POT PAN DRAWER"},
        "also": {"Words for sleep": "NAP", "Candy": "GUM"},
        "leftovers": "DREAM TIME",
        "link": 'Both go after "day"',
        "wrong": ['Both go after "bed"', 'Both go after "pipe"', 'Both go after "half"'],
    },
    {
        "boxes": {
            "Chess pieces": "ROOK KNIGHT BISHOP PAWN",
            "Church people": "PRIEST NUN MONK VICAR",
            "Birds": "RAVEN SPARROW MAGPIE WREN",
        },
        "also": {"Church people": "BISHOP", "Birds": "ROOK"},
        "leftovers": "BOARD MASTER",
        "link": 'Both go after "head"',
        "wrong": ['Both go after "grand"', 'Both go after "black"', 'Both go after "card"'],
    },
    {
        "boxes": {
            "Ways to walk": "MARCH AMBLE STROLL STRIDE",
            "Months": "APRIL JUNE AUGUST MAY",
            'Fit in "I ___ do it"': "CAN WILL SHOULD MUST",
        },
        "also": {"Months": "MARCH", 'Fit in "I ___ do it"': "MAY"},
        "leftovers": "LEAP LIGHT",
        "link": 'Both go before "year"',
        "wrong": ['Both go before "frog"', 'Both go before "house"', 'Both go before "weight"'],
    },
    {
        "boxes": {
            "Parts of a river": "MOUTH BANK BED DELTA",
            "Parts of a face": "NOSE CHIN CHEEK BROW",
            "Places to keep money": "SAFE WALLET PURSE VAULT",
        },
        "also": {"Parts of a face": "MOUTH", "Places to keep money": "BANK"},
        "leftovers": "PILLOW BOOK",
        "link": 'Both go before "case"',
        "wrong": ['Both go before "worm"', 'Both go before "fight"', 'Both go before "shelf"'],
    },
    {
        "boxes": {
            "Parts of a car": "HOOD HORN TIRE BUMPER",
            "Make weak or sleepy": "DRAIN FATIGUE WEARY SAP",
            "Parts of a jacket": "SLEEVE COLLAR POCKET CUFF",
        },
        "also": {"Make weak or sleepy": "TIRE", "Parts of a jacket": "HOOD"},
        "leftovers": "GUTTER STRIKE",
        "link": "Both are heard at a bowling alley",
        "wrong": ["Both carry rainwater", "Both are ways to stop work", "Both are boxing moves"],
    },
    {
        "boxes": {
            "Fasteners": "NAIL SCREW BOLT STAPLE",
            "Run away": "FLEE ESCAPE SCRAM SPLIT",
            "Parts of a hand": "PALM KNUCKLE THUMB FINGER",
        },
        "also": {"Run away": "BOLT", "Parts of a hand": "NAIL"},
        "leftovers": "HAMMER STIRRUP",
        "link": "Both are tiny bones in the ear",
        "wrong": ["Both are parts of a saddle", "Both are carpenter's tools", "Both are kinds of shark"],
    },
    {
        "boxes": {
            'Go before "ball"': "SNOW MEAT CANNON EYE",
            "Seen in winter": "SLED ICICLE MITTENS SCARF",
            "Seen on a pirate ship": "PARROT PLANK TREASURE CAPTAIN",
        },
        "also": {"Seen in winter": "SNOW", "Seen on a pirate ship": "CANNON"},
        "leftovers": "FLAKE FIELD",
        "link": 'Both go after "corn"',
        "wrong": ['Both go after "air"', 'Both go after "soap"', 'Both go after "battle"'],
    },
    {
        "boxes": {
            "Herbs": "BASIL MINT SAGE PARSLEY",
            "In tip-top shape": "FLAWLESS PRISTINE SPOTLESS PERFECT",
            "Clever": "WISE SMART BRIGHT BRAINY",
        },
        "also": {"In tip-top shape": "MINT", "Clever": "SAGE"},
        "leftovers": "OWL BAT",
        "link": "Both come out at night",
        "wrong": ["Both are birds", "Both hang upside down", "Both lay eggs"],
    },
    {
        "boxes": {
            "Hide a kitchen thing": "PANIC SPOTLESS HICCUP AWOKE",
            "Fear": "TERROR DREAD ALARM FRIGHT",
            "Very clean": "IMMACULATE GLEAMING SCRUBBED SPARKLING",
        },
        "proof": {"Hide a kitchen thing": "PAN POT CUP WOK"},
        "also": {"Fear": "PANIC", "Very clean": "SPOTLESS"},
        "leftovers": "COUGH DOUGH",
        "link": "They look like they rhyme, but don't",
        "wrong": ["Both are signs of a cold", "Both sound just like another word", "Both can mean money"],
    },
    {
        "boxes": {
            "Parts of a shoe": "TONGUE SOLE LACE HEEL",
            "Said to a dog": "SIT STAY FETCH COME",
            "Kinds of fish": "COD HERRING SALMON SARDINE",
        },
        "also": {"Said to a dog": "HEEL", "Kinds of fish": "SOLE"},
        "leftovers": "SILK VELVET",
        "link": "Both are fabrics",
        "wrong": ["Both are spun by worms", "Both are kinds of cake", "Both grow on plants"],
    },
    {
        "boxes": {
            "Hairstyles": "BUN BOB BRAID PONYTAIL",
            "Found in a burger": "PATTY LETTUCE TOMATO CHEESE",
            "Tricky spots to be in": "PICKLE JAM BIND FIX",
        },
        "also": {"Found in a burger": "BUN PICKLE"},
        "leftovers": "TOAST VOW",
        "link": "Both are made at weddings",
        "wrong": ["Both are eaten at breakfast", "Both are promises", "Both are ways to cook"],
    },
    {
        "boxes": {
            "Dips": "HUMMUS SALSA GUACAMOLE RANCH",
            "Places to live": "CABIN COTTAGE VILLA IGLOO",
            "Dances": "POLKA RUMBA BALLET FLAMENCO",
        },
        "also": {"Places to live": "RANCH", "Dances": "SALSA"},
        "leftovers": "CREAM GOAT",
        "link": 'Both go before "cheese"',
        "wrong": ["Both come from cows", 'Both go before "puff"', "Both live on farms"],
    },
    {
        "boxes": {
            "Start with a silent letter": "KNIFE GNOME WRIST HOUR",
            "Used for cutting": "SCISSORS SAW RAZOR AXE",
            "Fairy-tale folk": "ELF TROLL FAIRY OGRE",
        },
        "also": {"Used for cutting": "KNIFE", "Fairy-tale folk": "GNOME"},
        "leftovers": "MINUTE TEAR",
        "link": "Both can be said two ways",
        "wrong": ["Both are parts of an hour", 'Both mean "tiny"', "Both start with a silent letter"],
    },
    {
        "boxes": {
            "Shuffle the letters to get an animal": "LOAF SHORE BALM SNEAK",
            "Kinds of bread": "ROLL BAGEL PITA BAGUETTE",
            "Where land meets water": "COAST BEACH SEASIDE BANK",
        },
        "proof": {"Shuffle the letters to get an animal": "FOAL HORSE LAMB SNAKE"},
        "also": {"Kinds of bread": "LOAF", "Where land meets water": "SHORE"},
        "leftovers": "LIP BREAD",
        "link": 'Both go before "stick"',
        "wrong": ['Both go before "crumb"', 'Both go before "gloss"', 'Both go before "winner"'],
    },
    {
        "boxes": {
            "Hide a body part": "CHINA TULIP FARMER SHINE",
            "Countries": "SPAIN BRAZIL KENYA EGYPT",
            "Flowers": "DAISY ORCHID POPPY ROSE",
        },
        "proof": {"Hide a body part": "CHIN LIP ARM SHIN"},
        "also": {"Countries": "CHINA", "Flowers": "TULIP"},
        "leftovers": "PANDA SKUNK",
        "link": "Both are black-and-white animals",
        "wrong": ["Both eat bamboo", "Both are kinds of bear", "Both make a nasty smell"],
    },
    {
        "boxes": {
            "Hide a drink": "GINGER DRUM STEAK WHALE",
            "Sea creatures": "DOLPHIN SQUID LOBSTER OCTOPUS",
            "At the butcher's": "BACON SAUSAGE HAM BRISKET",
        },
        "proof": {"Hide a drink": "GIN RUM TEA ALE"},
        "also": {"Sea creatures": "WHALE", "At the butcher's": "STEAK"},
        "leftovers": "GUITAR PUPPET",
        "link": "Both have strings",
        "wrong": ["Both are toys", "Both make music", "Both have keys"],
    },
    {
        "boxes": {
            'Go before "house"': "GREEN LIGHT DOG DOLL",
            "On a golf course": "TEE BUNKER FAIRWAY HOLE",
            "Light up a room": "LAMP CANDLE BULB LANTERN",
        },
        "also": {"On a golf course": "GREEN", "Light up a room": "LIGHT"},
        "leftovers": "PUPPY TRUE",
        "link": 'Both go before "love"',
        "wrong": ['Both go before "story"', 'Both go before "north"', 'Both go before "training"'],
    },
    {
        "boxes": {
            'Go before "stone"': "GRAVE LIME COBBLE MILE",
            "Not joking": "SOLEMN EARNEST SERIOUS SOBER",
            "Tropical fruits": "MANGO PAPAYA GUAVA PINEAPPLE",
        },
        "also": {"Not joking": "GRAVE", "Tropical fruits": "LIME"},
        "leftovers": "HEAVY SCRAP",
        "link": 'Both go before "metal"',
        "wrong": ['Both go before "weight"', 'Both go before "book"', 'Both go before "duty"'],
    },
    {
        "boxes": {
            "Punctuation marks": "COLON COMMA DASH HYPHEN",
            "Ways to run": "SPRINT JOG GALLOP TROT",
            "Little bits": "PINCH DROP SPLASH SPRINKLE",
        },
        "also": {"Ways to run": "DASH", "Little bits": "DASH"},
        "leftovers": "HORSE SOLAR",
        "link": 'Both go before "power"',
        "wrong": ['Both go before "shoe"', 'Both go before "panel"', 'Both go before "system"'],
    },
    {
        "boxes": {
            "Things you pay": "BILL TAB RENT FINE",
            "Parts of a bird": "WING BEAK TALON CREST",
            "Keys on a keyboard": "SHIFT ESCAPE ENTER DELETE",
        },
        "also": {"Parts of a bird": "BILL", "Keys on a keyboard": "TAB"},
        "leftovers": "LOCK PIANO",
        "link": "Both are no use without keys",
        "wrong": ["Both have strings", "Both are found on doors", "Both have pedals"],
    },
    {
        "boxes": {
            "Moves in poker": "FOLD RAISE CALL CHECK",
            "Laundry jobs": "WASH DRY IRON RINSE",
            "Move up": "HOIST LIFT ELEVATE BOOST",
        },
        "also": {"Laundry jobs": "FOLD", "Move up": "RAISE"},
        "leftovers": "STRAIGHT FLUSH",
        "link": "Both are poker hands",
        "wrong": ['Both mean "honest"', "Both happen in a bathroom", "Both are kinds of hair"],
    },
    {
        "boxes": {
            "Nobody wins": "TIE DRAW DEADLOCK STALEMATE",
            "Make art": "PAINT SKETCH DOODLE SCULPT",
            "Worn around the neck": "SCARF NECKLACE CHOKER PENDANT",
        },
        "also": {"Make art": "DRAW", "Worn around the neck": "TIE"},
        "leftovers": "PENCIL GRASS",
        "link": 'Both go before "skirt"',
        "wrong": ['Both go before "case"', 'Both go before "sharpener"', 'Both go before "hopper"'],
    },
    {
        "boxes": {
            'Words for "hit"': "SOCK BELT CUFF DECK",
            "Clothes": "SHIRT JACKET SKIRT SWEATER",
            "Parts of a ship": "MAST HULL RUDDER ANCHOR",
        },
        "also": {"Clothes": "SOCK BELT", "Parts of a ship": "DECK"},
        "leftovers": "LINE BOWL",
        "link": 'Both go after "punch"',
        "wrong": ['Both go after "dust"', 'Both go after "clothes"', 'Both go after "dead"'],
    },
    {
        "boxes": {
            "Vegetables": "BEET RADISH CELERY TURNIP",
            "Played with a racket or paddle": "SQUASH TENNIS BADMINTON PICKLEBALL",
            "Press flat": "MASH CRUSH FLATTEN TRAMPLE",
        },
        "also": {"Vegetables": "SQUASH", "Press flat": "SQUASH"},
        "leftovers": "LOVE DEUCE",
        "link": "Both are tennis scores",
        "wrong": ["Both are feelings", 'Both mean "zero"', "Both are playing cards"],
    },
    {
        "boxes": {
            "Trees": "PINE ASH PALM MAPLE",
            "Want something badly": "YEARN LONG ACHE CRAVE",
            "Left by a fire": "SMOKE SOOT EMBER CHARCOAL",
        },
        "also": {"Want something badly": "PINE", "Left by a fire": "ASH"},
        "leftovers": "SHORT HAIR",
        "link": 'Both go before "cut"',
        "wrong": ['Both go before "bread"', 'Both go before "brush"', 'Both go before "stop"'],
    },
    {
        "boxes": {
            "Ways to cook eggs": "POACHED SCRAMBLED FRIED BOILED",
            "Mixed up": "JUMBLED MUDDLED SHUFFLED CONFUSED",
            "Taken by a thief": "LIFTED PINCHED SWIPED SNATCHED",
        },
        "also": {"Mixed up": "SCRAMBLED", "Taken by a thief": "POACHED"},
        "leftovers": "CRACKED BROKEN",
        "link": "Both can happen to an egg or a secret code",
        "wrong": ["Both are ways to cook an egg", 'Both mean "mixed up"', 'Both mean "stolen"'],
    },
    {
        "boxes": {
            "Flowers": "ROSE VIOLET LILAC DAISY",
            "Went up": "SOARED CLIMBED ASCENDED MOUNTED",
            "Shades of purple": "PLUM MAUVE GRAPE AMETHYST",
        },
        "also": {"Went up": "ROSE", "Shades of purple": "VIOLET LILAC"},
        "leftovers": "THORN NORTH",
        "link": "They're spelled with the same letters",
        "wrong": ["Both are sharp", "Both are on a compass", "Both spell another word backwards"],
    },
    {
        "boxes": {
            "Parts of a clock": "HAND FACE PENDULUM ALARM",
            "Parts of the body": "ELBOW SHOULDER KNEE ANKLE",
            "Deal with": "TACKLE HANDLE MANAGE ADDRESS",
        },
        "also": {"Parts of the body": "HAND FACE", "Deal with": "FACE SHOULDER"},
        "leftovers": "TICK FLEA",
        "link": "Both are tiny pests that bite",
        "wrong": ["Both are sounds a clock makes", "Both can jump a long way", "Both mark a right answer"],
    },
    {
        "boxes": {
            "Words in music": "SHARP FLAT CHORD TEMPO",
            'Words for "pointy"': "SPIKY PRICKLY JAGGED THORNY",
            "Without ups and downs": "EVEN SMOOTH LEVEL STEADY",
        },
        "also": {'Words for "pointy"': "SHARP", "Without ups and downs": "FLAT"},
        "leftovers": "CACTUS HEDGEHOG",
        "link": "Both are covered in spines",
        "wrong": ["Both are plants", "Both curl into a ball", "Both store water"],
    },
    {
        "boxes": {
            "Speedy": "FAST QUICK SWIFT RAPID",
            "Small birds": "ROBIN SPARROW WREN LARK",
            'Go before "food"': "JUNK PET SEA BABY",
        },
        "also": {"Small birds": "SWIFT", 'Go before "food"': "FAST"},
        "leftovers": "NEST WEB",
        "link": "Both are built by animals",
        "wrong": ["Both are built by birds", "Both are traps", "Both are made of silk"],
    },
    {
        "boxes": {
            "Repair": "MEND FIX PATCH DARN",
            "Mild curses": "DRAT HECK GOSH SHOOT",
            "Pieces of land": "PLOT LOT FIELD MEADOW",
        },
        "also": {"Mild curses": "DARN", "Pieces of land": "PATCH"},
        "leftovers": "SOCK HAND",
        "link": 'Both go before "puppet"',
        "wrong": ['Both go before "shake"', 'Both go before "drawer"', 'Both go before "bag"'],
    },
    {
        "boxes": {
            "Wild cats": "LION LEOPARD CHEETAH TIGER",
            "Signs of the zodiac": "BULL RAM CRAB TWINS",
            'Go before "print"': "FINGER FOOT BLUE SMALL",
        },
        "also": {"Signs of the zodiac": "LION TIGER", 'Go before "print"': "LEOPARD CHEETAH TIGER"},
        "leftovers": "WOLF ICE",
        "link": 'Both go before "pack"',
        "wrong": ['Both go before "cube"', 'Both go before "cap"', 'Both go before "hound"'],
    },
    {
        "boxes": {
            "Also the past tense of a verb": "SAW SPOKE FELT LEFT",
            "Tools": "HAMMER DRILL WRENCH PLIERS",
            "Fabrics": "DENIM COTTON LINEN WOOL",
        },
        "also": {"Tools": "SAW", "Fabrics": "FELT"},
        "leftovers": "RIM HUB",
        "link": "Both are parts of a wheel",
        "wrong": ["Both are parts of a cup", "Both are basketball words", "Both are city centers"],
    },
    {
        "boxes": {
            "Can be said two ways": "WIND DESERT BASS LEAD",
            "Weather": "THUNDER HAIL FOG SLEET",
            "Landscapes": "JUNGLE SWAMP PRAIRIE VALLEY",
        },
        "also": {"Weather": "WIND", "Landscapes": "DESERT"},
        "leftovers": "MIRAGE DREAM",
        "link": "Both seem real but aren't",
        "wrong": ["Both happen in your sleep", "Both need hot weather", "Both are bodies of water"],
    },
    {
        "boxes": {
            "Shuffle the letters to get a country": "ENEMY PAINS PANEL CHAIN",
            "They hurt": "ACHES SORES CRAMPS BRUISES",
            'Words for "opponent"': "RIVAL FOE ADVERSARY COMPETITOR",
        },
        "proof": {"Shuffle the letters to get a country": "YEMEN SPAIN NEPAL CHINA"},
        "also": {"They hurt": "PAINS", 'Words for "opponent"': "ENEMY"},
        "leftovers": "FRIEND HARD",
        "link": 'Both go before "ship"',
        "wrong": ['Both go before "ware"', 'Both go before "cover"', 'Both go before "zone"'],
    },
    {
        "boxes": {
            "Sound like instruments": "SYMBOL LIAR LOOT BASE",
            "A robber's takings": "HAUL PLUNDER SPOILS SWAG",
            "Someone who tricks people": "CHEAT FRAUD PHONY IMPOSTOR",
        },
        "also": {"A robber's takings": "LOOT", "Someone who tricks people": "LIAR"},
        "leftovers": "CAMP CROSS",
        "link": 'Both go before "fire"',
        "wrong": ['Both go before "word"', 'Both go before "ground"', 'Both go before "bow"'],
    },
    {
        "boxes": {
            "Spell an animal backwards": "FLOW TAR REED TAB",
            "Move like water": "STREAM POUR GUSH RUN",
            "Used to build roads": "GRAVEL CONCRETE ASPHALT BRICK",
        },
        "proof": {"Spell an animal backwards": "WOLF RAT DEER BAT"},
        "also": {"Move like water": "FLOW", "Used to build roads": "TAR"},
        "leftovers": "PIPE DEAD",
        "link": 'Both go before "line"',
        "wrong": ['Both go before "dream"', 'Both go before "lock"', 'Both go before "beat"'],
    },
    {
        "boxes": {
            "Lose the first letter to get an animal": "SHARE TAPE BRAT WANT",
            "Long for": "DESIRE CRAVE COVET YEARN",
            "In a desk drawer": "STAPLER ENVELOPE PENCIL RULER",
        },
        "proof": {"Lose the first letter to get an animal": "HARE APE RAT ANT"},
        "also": {"Long for": "WANT", "In a desk drawer": "TAPE"},
        "leftovers": "STICKY FOOT",
        "link": 'Both go before "note"',
        "wrong": ['Both go before "print"', 'Both go before "fingers"', 'Both go before "ball"'],
    },
    {
        "boxes": {
            "Same forwards and backwards": "LEVEL KAYAK NOON RADAR",
            "Boats": "CANOE FERRY YACHT RAFT",
            "Times of day": "DAWN DUSK MIDNIGHT EVENING",
        },
        "proof": {"Same forwards and backwards": "LEVEL KAYAK NOON RADAR"},
        "also": {"Boats": "KAYAK", "Times of day": "NOON"},
        "leftovers": "SEA TABLE",
        "link": 'Both go before "salt"',
        "wrong": ['Both go before "horse"', 'Both go before "cloth"', 'Both go before "tennis"'],
    },
    {
        "boxes": {
            'Go before "cake"': "PAN SPONGE CARROT WEDDING",
            "Kitchen gear": "KETTLE TOASTER OVEN WHISK",
            "Bathroom things": "SOAP TOWEL SHOWER RAZOR",
        },
        "also": {"Kitchen gear": "PAN SPONGE SOAP TOWEL", "Bathroom things": "SPONGE"},
        "leftovers": "RING DRUM",
        "link": 'Both go after "ear"',
        "wrong": ['Both go after "key"', 'Both go after "bass"', 'Both go after "onion"'],
    },
    {
        "boxes": {
            "Eat quickly": "WOLF BOLT GOBBLE DEVOUR",
            "Noises birds make": "CLUCK QUACK HONK CHEEP",
            "Wild cousins of the dog": "COYOTE JACKAL DINGO FOX",
        },
        "also": {"Noises birds make": "GOBBLE", "Wild cousins of the dog": "WOLF"},
        "leftovers": "LIGHTNING CAMERA",
        "link": "Both make a flash",
        "wrong": ["Both make a loud bang", "Both take pictures", "Both need batteries"],
    },
    {
        "boxes": {
            "Put an S in front for a new word": "TABLE WORD CREAM NAIL",
            "Furniture": "COUCH DRESSER BOOKCASE STOOL",
            "Made from milk": "YOGURT BUTTER CHEESE CUSTARD",
        },
        "proof": {"Put an S in front for a new word": "STABLE SWORD SCREAM SNAIL"},
        "also": {"Furniture": "TABLE", "Made from milk": "CREAM"},
        "leftovers": "POLISH TURKEY",
        "link": "Both mean something else with a capital letter",
        "wrong": ["Both are countries", "Both are used on furniture", "Both are holiday meals"],
    },
    {
        "boxes": {
            "Card suits": "HEART CLUB SPADE DIAMOND",
            "Shapes": "SQUARE OVAL TRIANGLE CIRCLE",
            "Groups of people": "SOCIETY TEAM GANG CREW",
        },
        "also": {"Shapes": "HEART DIAMOND", "Groups of people": "CLUB CIRCLE"},
        "leftovers": "JOKER CLOWN",
        "link": "Both try to make you laugh",
        "wrong": ["Both are in a deck of cards", "Both work in a circus", "Both wear a crown"],
    },
    {
        "boxes": {
            "Sound like animals": "BARE DEAR HOARSE FLEE",
            "With nothing in it or on it": "EMPTY BLANK VACANT HOLLOW",
            "Much loved": "BELOVED PRECIOUS CHERISHED TREASURED",
        },
        "also": {"With nothing in it or on it": "BARE", "Much loved": "DEAR"},
        "leftovers": "HEAL TOW",
        "link": "Both sound like parts of a foot",
        "wrong": ["Both sound like animals", "Both are jobs for a doctor", "Both sound like vegetables"],
    },
    {
        "boxes": {
            "Parts of a book": "SPINE COVER PAGE CHAPTER",
            "Parts of a skeleton": "SKULL RIB JAW PELVIS",
            "Servants in a big house": "MAID BUTLER COOK FOOTMAN",
        },
        "also": {"Parts of a skeleton": "SPINE", "Servants in a big house": "PAGE"},
        "leftovers": "WORM KEEPER",
        "link": 'Both go after "book"',
        "wrong": ['Both go after "goal"', 'Both go after "earth"', 'Both go after "silk"'],
    },
    {
        "boxes": {
            'Go after "butter"': "FLY CUP MILK NUT",
            "Insects": "ANT BEETLE MOTH WASP",
            "Prizes": "MEDAL TROPHY RIBBON PLAQUE",
        },
        "also": {"Insects": "FLY", "Prizes": "CUP"},
        "leftovers": "HONEY HALF",
        "link": 'Both go before "moon"',
        "wrong": ['Both go before "time"', 'Both go before "comb"', 'Both go before "way"'],
    },
    {
        "boxes": {
            "Jump": "LEAP HOP VAULT BOUND",
            "Tied up": "ROPED CHAINED SHACKLED FASTENED",
            "Underground places": "CELLAR BASEMENT BUNKER TUNNEL",
        },
        "also": {"Tied up": "BOUND", "Underground places": "VAULT"},
        "leftovers": "FROG PRINCE",
        "link": "In a fairy tale, a kiss turns one into the other",
        "wrong": ["Both live in a pond", "Both will be king one day", "Both are good at jumping"],
    },
]

# The word tricks: the first word of a label, and how to tell if a word does it. found comes from "proof".
TRICKS = {
    "Hide": lambda word, found: found in word and found != word,
    "Shuffle": lambda word, found: sorted(found) == sorted(word) and found != word,
    "Spell": lambda word, found: found == word[::-1] and found != word,
    "Lose": lambda word, found: found == word[1:],
    "Put": lambda word, found: found == "S" + word,
    "Same": lambda word, found: word == word[::-1],
}

GOES_WITH = re.compile(r'[Gg]o (before|after) "([a-z]+)"')


def shelf(puzzle: dict) -> list[str]:
    """All fourteen words."""
    return " ".join([*puzzle["boxes"].values(), puzzle["leftovers"]]).split()


def ways_to_pack(boxes: list[set[str]]) -> int:
    """How many ways there are to put four words that fit in every box, using no word twice."""
    if not boxes:
        return 1
    first, *rest = boxes
    return sum(ways_to_pack([box - set(four) for box in rest]) for four in combinations(first, 4))


def known_pairs(puzzles: list[dict]) -> dict[tuple[str, str], set[str]]:
    """Every word the puzzles say goes before or after another one: ("before", "PAPER") -> {"SAND", ...}"""
    known: dict[tuple[str, str], set[str]] = {}
    for puzzle in puzzles:
        claims = [*puzzle["boxes"].items(), *puzzle.get("also", {}).items(), (puzzle["link"], puzzle["leftovers"])]
        for label, words in claims:
            if goes := GOES_WITH.search(label):
                known.setdefault((goes[1], goes[2].upper()), set()).update(words.split())
    return known


def check(puzzles: list[dict] = PUZZLES) -> list[str]:
    """Everything that's wrong with the puzzles. An empty list means they're fine."""
    problems = []
    known = known_pairs(puzzles)
    pairs = [frozenset(puzzle["leftovers"].split()) for puzzle in puzzles]
    for puzzle, pair in zip(puzzles, pairs):

        def wrong(text: str) -> None:
            problems.append(f"{puzzle['leftovers']}: {text}")

        boxes, words, also = puzzle["boxes"], shelf(puzzle), puzzle.get("also", {})
        leftovers, choices = puzzle["leftovers"].split(), [puzzle["link"], *puzzle["wrong"]]

        # The right amount of everything, and nothing twice.
        if pairs.count(pair) > 1:
            wrong("another puzzle has the same leftovers")
        if len(boxes) != 3 or any(len(four.split()) != 4 for four in boxes.values()) or len(leftovers) != 2:
            wrong("it needs three boxes of four words, and two leftovers")
        if repeats := {word for word in words if words.count(word) > 1}:
            wrong(f"{repeats} is in it twice")
        if bad := [word for word in words if not re.fullmatch("[A-Z]{2,10}", word)]:
            wrong(f"{bad} should be 2 to 10 capital letters")
        if len(set(choices)) != 4 or any(not 3 <= len(text) <= 50 for text in [*choices, *boxes]):
            wrong("it needs one link and three different wrong ones, and no label over 50 letters")

        # Only one way to pack it.
        if not set(also) <= set(boxes) or not set(" ".join(also.values()).split()) <= set(words):
            wrong('"also" has a box or a word that isn\'t in the puzzle')
        if ways_to_pack([set(f"{four} {also.get(label, '')}".split()) for label, four in boxes.items()]) != 1:
            wrong("there's more than one way to pack it")

        # Word tricks have to work for their own words, and for no others.
        for label, four in boxes.items():
            trick = TRICKS.get(label.split()[0])
            if trick is None:
                continue
            found = puzzle.get("proof", {}).get(label, "").split()
            if len(found) != 4 or not all(map(trick, four.split(), found)):
                wrong(f'"{label}" doesn\'t work for all its words. Check its "proof"')
            for word in set(words) - set(four.split()):
                if any(trick(word, answer) for answer in found):
                    wrong(f'{word} also fits "{label}"')

        # Words that go before or after another one, going by what all the puzzles say.
        for label, four in boxes.items():
            if goes := GOES_WITH.search(label):
                fits = known[goes[1], goes[2].upper()] & set(words)
                if extra := fits - set(four.split()) - set(also.get(label, "").split()):
                    wrong(f'{extra} also fits "{label}", so add it to "also"')
        for label in [*boxes, puzzle["link"]]:
            if (goes := GOES_WITH.search(label)) and goes[2].upper() in words:
                wrong(f'"{label}" gives itself away: that word is on the shelf')
        for text in puzzle["wrong"]:
            if (goes := GOES_WITH.search(text)) and pair <= known.get((goes[1], goes[2].upper()), set()):
                wrong(f'"{text}" is true, so it can\'t be a wrong choice')
    return problems


if __name__ == "__main__":
    found = check()
    print("\n".join(found) or f"All {len(PUZZLES)} puzzles look fine.")
    raise SystemExit(bool(found))
