"""The line-ups for Jake's Line-Up.

Each one is (title, what goes first, what goes last, how to show a value, things).
Each thing is (emoji, name, value). The game sorts them by value, smallest first.

- Give a line-up 8 things or more. With more, the game picks 8 of them at random.
- Leave a clear gap between any two values, and only use facts that are certain
  and won't change. Typical sizes are fine when the gaps are big.
- "How to show a value" is text with {} or {:,} (commas in big numbers) where the
  value goes, or one of the functions below. To write a thing's value out
  yourself, add the text as a fourth part: ("⛵", "Vikings ...", 1000, "about 1000").
- Titles have to be different, because the game remembers line-ups by title.
  They shouldn't give away what goes first or last.
- Keep names under 40 letters. Emoji from before 2020 show up on every computer.
"""


def year(n: int) -> str:
    if n < 0:
        return f"{-n} BC"
    return f"{n}" if n >= 1000 else f"AD {n}"


def ago(n: float) -> str:
    """Years ago. These values are negative, so the oldest comes first."""
    for size, word in ((1_000_000_000, "billion "), (1_000_000, "million ")):
        if -n >= size:
            return f"about {-n / size:g} {word}years ago"
    return f"about {-n:,} years ago"


def degrees(celsius: int) -> str:
    return f"{celsius:,}°C ({round(celsius * 9 / 5 + 32):,}°F)".replace("-", "−")


def weight(kg: float) -> str:
    if kg < 1:
        return f"about {kg * 1000:g} g"
    return f"about {kg:,} kg" if kg < 2000 else f"about {kg / 1000:,g} tonnes"


def length(meters: float) -> str:
    if meters < 1:
        return f"about {meters * 100:g} cm"
    return f"about {meters:,g} m" if meters < 1000 else f"about {meters / 1000:,g} km"


def latitude(n: float) -> str:
    return f"{abs(n)}° {'south' if n < 0 else 'north'}"


def longitude(n: float) -> str:
    return f"{abs(n)}° {'west' if n < 0 else 'east'}"


MONTHS = ("January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December")  # fmt: skip


def month(n: int) -> str:
    return MONTHS[n - 1]


def day(n: int) -> str:
    """214 is February 14."""
    return f"{month(n // 100)} {n % 100}"


LINEUPS = [
    # ---- space ----------------------------------------------------------------
    ("Planets by width", "Smallest", "Biggest", "{:,} km across", [
        ("🌑", "Mercury", 4879), ("🔴", "Mars", 6792), ("🟡", "Venus", 12104), ("🌍", "Earth", 12756),
        ("🔵", "Neptune", 49528), ("🧊", "Uranus", 51118), ("🪐", "Saturn", 120536), ("🟠", "Jupiter", 142984),
    ]),
    ("Planets by distance from the Sun", "Closest", "Farthest", "about {:,} million km", [
        ("🌑", "Mercury", 58), ("🟡", "Venus", 108), ("🌍", "Earth", 150), ("🔴", "Mars", 228),
        ("🟠", "Jupiter", 778), ("🪐", "Saturn", 1430), ("🧊", "Uranus", 2870), ("🔵", "Neptune", 4500),
    ]),
    ("Planets by mass", "Lightest", "Heaviest", "{} × Earth", [
        ("🌑", "Mercury", 0.055), ("🔴", "Mars", 0.107), ("🟡", "Venus", 0.815), ("🌍", "Earth", 1),
        ("🧊", "Uranus", 14.5), ("🔵", "Neptune", 17.1), ("🪐", "Saturn", 95.2), ("🟠", "Jupiter", 317.8),
    ]),
    ("Planets by how long one spin takes", "Fastest spin", "Slowest spin", "about {:,} hours", [
        ("🟠", "Jupiter", 9.9), ("🪐", "Saturn", 10.7), ("🔵", "Neptune", 16.1), ("🧊", "Uranus", 17.2),
        ("🌍", "Earth", 23.9), ("🔴", "Mars", 24.6), ("🌑", "Mercury", 1408), ("🟡", "Venus", 5832),
    ]),
    ("Things in space by width", "Smallest", "Biggest", "about {:,} km across", [
        ("🥔", "Phobos, a moon of Mars", 22), ("⚪", "Ceres, a dwarf planet", 940), ("💙", "Pluto", 2377),
        ("🌕", "The Moon", 3474), ("🔴", "Mars", 6792), ("🌍", "Earth", 12756), ("🔵", "Neptune", 49528),
        ("🟠", "Jupiter", 142984), ("🌞", "The Sun", 1391000),
    ]),
    ("Things in space by distance from Earth", "Closest", "Farthest", "about {:,} km", [
        ("🚀", "The edge of space", 100), ("🛰️", "The Space Station", 400), ("🌕", "The Moon", 384400),
        ("🌞", "The Sun", 150e6, "about 150 million km"),
        ("🔵", "Neptune", 4.5e9, "about 4.5 billion km"),
        ("⭐", "The nearest star after the Sun", 4.0e13, "about 4.2 light-years"),
        ("🌟", "Sirius, the brightest night star", 8.1e13, "about 8.6 light-years"),
        ("🌌", "The middle of the Milky Way", 2.5e17, "about 26,000 light-years"),
        ("🌀", "The Andromeda Galaxy", 2.4e19, "about 2.5 million light-years"),
    ]),
    ("Things above Earth by height", "Lowest", "Highest", "about {:,} km up", [
        ("🏙️", "The tip of the Burj Khalifa", 0.8), ("🤿", "A typical skydive jump", 4),
        ("🏔️", "The top of Mount Everest", 8.8), ("✈️", "A passenger jet", 11),
        ("🎈", "Where weather balloons burst", 30), ("🚀", "The edge of space", 100),
        ("🛰️", "The Space Station", 400), ("📍", "GPS satellites", 20200),
        ("📡", "TV satellites", 35800), ("🌕", "The Moon", 384400),
    ]),
    ("Space firsts", "Earliest", "Latest", year, [
        ("📡", "First satellite, Sputnik 1", 1957), ("👨", "First person in space", 1961),
        ("🧤", "First spacewalk", 1965), ("👣", "First steps on the Moon", 1969),
        ("📀", "Voyager 1 launches", 1977), ("🚀", "First Space Shuttle flight", 1981),
        ("🔭", "Hubble telescope launches", 1990), ("🛰️", "First piece of the Space Station", 1998),
        ("🔴", "Curiosity rover lands on Mars", 2012), ("💙", "First spacecraft to fly past Pluto", 2015),
        ("🌌", "Webb telescope launches", 2021),
    ]),

    # ---- materials and temperatures ---------------------------------------------
    ("Elements by atomic number", "Lowest", "Highest", "number {}", [
        ("💧", "Hydrogen", 1), ("🔋", "Lithium", 3), ("✏️", "Carbon", 6), ("🌬️", "Oxygen", 8),
        ("🧂", "Sodium", 11), ("💻", "Silicon", 14), ("🥛", "Calcium", 20), ("🔩", "Iron", 26),
        ("🥈", "Silver", 47), ("🥇", "Gold", 79), ("☢️", "Uranium", 92),
    ]),
    ("More elements by atomic number", "Lowest", "Highest", "number {}", [
        ("🎈", "Helium", 2), ("❄️", "Nitrogen", 7), ("🌃", "Neon", 10), ("✈️", "Aluminum", 13),
        ("🏊", "Chlorine", 17), ("🍌", "Potassium", 19), ("🔌", "Copper", 29), ("🥫", "Tin", 50),
        ("💍", "Platinum", 78), ("⚓", "Lead", 82), ("☢️", "Plutonium", 94),
    ]),
    ("Same-size blocks by weight", "Lightest", "Heaviest", "{} g for a 1 cm cube", [
        ("🍾", "Cork", 0.2), ("🧊", "Ice", 0.92), ("🥫", "Aluminum", 2.7), ("🚀", "Titanium", 4.5),
        ("🔩", "Iron", 7.9), ("🔌", "Copper", 9.0), ("🥈", "Silver", 10.5), ("⚓", "Lead", 11.3),
        ("🥇", "Gold", 19.3),
    ]),
    ("Melting points", "Coolest", "Hottest", degrees, [
        ("🌡️", "Mercury", -39), ("🧊", "Ice", 0), ("🐝", "Beeswax", 63), ("🥫", "Tin", 232),
        ("⚓", "Lead", 327), ("✈️", "Aluminum", 660), ("🥈", "Silver", 962), ("🔩", "Iron", 1538),
        ("💍", "Platinum", 1768), ("💡", "Tungsten", 3422),
    ]),
    ("Boiling points", "Coldest", "Hottest", degrees, [
        ("🎈", "Helium", -269), ("❄️", "Nitrogen", -196), ("🌬️", "Oxygen", -183), ("🔥", "Propane", -42),
        ("🍸", "Alcohol (ethanol)", 78), ("💧", "Water", 100), ("🌡️", "Mercury", 357), ("🔘", "Zinc", 907),
        ("⚓", "Lead", 1749), ("🔩", "Iron", 2862),
    ]),
    ("Temperatures, cold to extremely hot", "Coldest", "Hottest", degrees, [
        ("🥶", "Absolute zero", -273, "−273°C (−460°F)"), ("❄️", "Nitrogen boils", -196), ("🌫️", "Dry ice", -78),
        ("🧊", "Ice melts", 0), ("🧍", "Inside your body", 37, "about 37°C (99°F)"), ("💧", "Water boils", 100),
        ("🌋", "Lava", 1100, "about 1,100°C (2,000°F)"),
        ("🌞", "The surface of the Sun", 5500, "about 5,500°C (10,000°F)"),
        ("⚡", "A lightning bolt", 30000, "about 30,000°C (54,000°F)"),
        ("💥", "The center of the Sun", 15000000, "about 15 million°C"),
    ]),
    ("Everyday temperatures", "Coldest", "Hottest", degrees, [
        ("🌫️", "Dry ice", -78), ("🍦", "A freezer", -18), ("🥛", "A fridge", 3), ("🛋️", "A comfortable room", 21),
        ("🤒", "Inside your body", 37, "about 37°C (99°F)"),
        ("☕", "A cup of hot coffee", 65, "about 65°C (150°F)"), ("💧", "Boiling water", 100),
        ("🍪", "An oven baking cookies", 175, "about 175°C (350°F)"),
        ("🍕", "A wood-fired pizza oven", 430, "about 430°C (800°F)"),
    ]),
    ("Materials by hardness", "Softest", "Hardest", "{} on the hardness scale", [
        ("👶", "Talc", 1), ("💅", "A fingernail", 2.5), ("🏛️", "Calcite, in marble", 3), ("🟢", "Fluorite", 4),
        ("🥃", "Window glass", 5.5), ("🔮", "Quartz", 7), ("🟠", "Topaz", 8), ("❤️", "Ruby", 9),
        ("💎", "Diamond", 10),
    ]),

    # ---- history ------------------------------------------------------------------
    ("Famous inventions", "Earliest", "Latest", year, [
        ("📖", "Gutenberg's printing press", 1440, "about 1440"), ("🔭", "The telescope", 1608),
        ("🎈", "Hot-air balloon that carries people", 1783), ("✋", "Braille", 1824), ("🧨", "Dynamite", 1867),
        ("☎️", "The telephone", 1876), ("✈️", "The Wright brothers' airplane", 1903), ("🔦", "The laser", 1960),
        ("🌐", "The World Wide Web", 1989),
    ]),
    ("Sending messages through history", "Earliest", "Latest", year, [
        ("✉️", "First postage stamp", 1840), ("⚡", "Morse's telegraph line opens", 1844),
        ("🐎", "Pony Express starts", 1860), ("☎️", "Telephone patented", 1876),
        ("📻", "Titanic radios for help", 1912), ("📡", "Live TV crosses the sea by satellite", 1962),
        ("📱", "First handheld cell phone call", 1973), ("💬", "First text message", 1992),
    ]),
    ("Medicine through history", "Earliest", "Latest", year, [
        ("💉", "First smallpox vaccine", 1796), ("🩺", "Stethoscope invented", 1816),
        ("😴", "Surgery with ether shown in public", 1846), ("🦴", "X-rays discovered", 1895),
        ("🩸", "First insulin treatment", 1922), ("🍞", "Penicillin discovered", 1928),
        ("🧬", "Shape of DNA worked out", 1953), ("❤️", "First human heart transplant", 1967),
        ("🎉", "Smallpox declared gone", 1980), ("🐑", "Dolly the cloned sheep is born", 1996),
    ]),
    ("The ancient world", "Earliest", "Latest", year, [
        ("🐫", "Great Pyramid finished", -2560, "about 2560 BC"),
        ("⚱️", "Tutankhamun becomes king", -1332, "about 1332 BC"),
        ("🏃", "First recorded Olympics", -776), ("🏹", "Battle of Marathon", -490),
        ("🐴", "Alexander the Great becomes king", -336), ("🐉", "China gets its first emperor", -221),
        ("🗡️", "Julius Caesar is killed", -44), ("🌋", "Vesuvius buries Pompeii", 79),
        ("🏛️", "Western Roman Empire falls", 476),
    ]),
    ("The Middle Ages and after", "Earliest", "Latest", year, [
        ("⛵", "Vikings reach North America", 1000, "about 1000"), ("🏹", "Battle of Hastings", 1066),
        ("📜", "Magna Carta", 1215), ("🐀", "Black Death reaches Europe", 1347),
        ("⚔️", "Joan of Arc dies", 1431), ("🏰", "Constantinople falls to the Ottomans", 1453),
        ("🌎", "Columbus crosses the Atlantic", 1492), ("🚪", "Martin Luther's 95 Theses", 1517),
        ("🚢", "Spanish Armada sails", 1588), ("🔥", "Great Fire of London", 1666),
    ]),
    ("American history", "Earliest", "Latest", year, [
        ("🏕️", "Jamestown founded", 1607), ("⛵", "Mayflower crosses the Atlantic", 1620),
        ("🍵", "Boston Tea Party", 1773), ("🗺️", "Louisiana Purchase", 1803),
        ("⛏️", "Gold found in California", 1848), ("🥁", "Civil War begins", 1861),
        ("🐻", "US buys Alaska from Russia", 1867), ("🗽", "Statue of Liberty dedicated", 1886),
        ("🗳️", "Women win the vote nationwide", 1920), ("⚓", "Attack on Pearl Harbor", 1941),
        ("🎤", "March on Washington", 1963),
    ]),
    ("Modern history", "Earliest", "Latest", year, [
        ("🚢", "Titanic sinks", 1912), ("🕊️", "World War I ends", 1918), ("📉", "Wall Street crash", 1929),
        ("🎖️", "World War II ends", 1945), ("🏔️", "Everest climbed for the first time", 1953),
        ("👣", "First steps on the Moon", 1969), ("🌋", "Mount St. Helens erupts", 1980),
        ("🧱", "Berlin Wall opens", 1989), ("🗳️", "Nelson Mandela becomes president", 1994),
        ("💶", "Euro bills and coins arrive", 2002),
    ]),
    ("US states by when they joined", "Earliest", "Latest", year, [
        ("🥇", "Delaware", 1787), ("🍁", "Vermont", 1791), ("🎡", "Ohio", 1803), ("🦞", "Maine", 1820),
        ("🚗", "Michigan", 1837), ("🤠", "Texas", 1845), ("🌪️", "Kansas", 1861), ("🏔️", "Colorado", 1876),
        ("🏜️", "Utah", 1896), ("🐂", "Oklahoma", 1907), ("🌺", "Hawaii", 1959),
    ]),
    ("US presidents by when they took office", "Earliest", "Latest", year, [
        ("🍒", "George Washington", 1789), ("📜", "Thomas Jefferson", 1801), ("🌳", "Andrew Jackson", 1829),
        ("🎩", "Abraham Lincoln", 1861), ("🧸", "Theodore Roosevelt", 1901), ("📻", "Franklin D. Roosevelt", 1933),
        ("⛳", "Dwight D. Eisenhower", 1953), ("🚀", "John F. Kennedy", 1961), ("🎬", "Ronald Reagan", 1981),
        ("🌺", "Barack Obama", 2009),
    ]),
    ("Landmarks by when they were finished", "Oldest", "Newest", year, [
        ("🐫", "The Great Pyramid", -2560, "about 2560 BC"), ("🏛️", "The Parthenon", -432, "about 432 BC"),
        ("🏟️", "The Colosseum", 80), ("🦙", "Machu Picchu", 1450, "about 1450"),
        ("🕌", "The Taj Mahal", 1650, "about 1650"), ("🗼", "The Eiffel Tower", 1889),
        ("🏙️", "The Empire State Building", 1931), ("🌉", "The Golden Gate Bridge", 1937),
        ("🌈", "The Gateway Arch", 1965), ("🎭", "The Sydney Opera House", 1973), ("🏗️", "The Burj Khalifa", 2010),
    ]),
    ("Getting around through history", "Earliest", "Latest", year, [
        ("🎈", "First balloon flight with people", 1783), ("🚂", "First public steam railway", 1825),
        ("🚇", "First subway opens, in London", 1863), ("🚗", "Benz patents his car", 1886),
        ("✈️", "Wright brothers' first flight", 1903), ("🚢", "Panama Canal opens", 1914),
        ("🛩️", "First solo flight over the Atlantic", 1927), ("💥", "Sound barrier broken", 1947),
        ("👣", "First steps on the Moon", 1969), ("🚄", "Channel Tunnel opens", 1994),
    ]),
    ("Great explorations", "Earliest", "Latest", year, [
        ("🐫", "Marco Polo sets out for China", 1271), ("⛵", "Columbus crosses the Atlantic", 1492),
        ("🌍", "First trip around the world ends", 1522), ("🌺", "Captain Cook reaches Hawaii", 1778),
        ("🛶", "Lewis and Clark set out", 1804), ("🐧", "South Pole reached", 1911),
        ("⚱️", "King Tut's tomb found", 1922), ("🏔️", "Everest climbed for the first time", 1953),
        ("🌊", "Deepest spot in the sea reached", 1960), ("🚢", "Wreck of the Titanic found", 1985),
    ]),
    ("Women who made history", "Earliest", "Latest", year, [
        ("🩺", "First US woman with a medical degree", 1849), ("🗳️", "New Zealand women win the vote", 1893),
        ("🏅", "First woman to win a Nobel Prize", 1903), ("🗽", "US women win the vote nationwide", 1920),
        ("🛩️", "First woman to fly the Atlantic solo", 1932), ("🚀", "First woman in space", 1963),
        ("🏔️", "First woman to climb Everest", 1975), ("⚖️", "First woman on the US Supreme Court", 1981),
        ("🏛️", "First woman US vice president", 2021),
    ]),
    ("Computers through history", "Earliest", "Latest", year, [
        ("⚙️", "Babbage describes a computer", 1837), ("💡", "ENIAC computer unveiled", 1946),
        ("🔌", "First microchip", 1958), ("🖱️", "First computer mouse shown off", 1968),
        ("🌐", "First .com name registered", 1985), ("🕸️", "First website", 1991),
        ("♟️", "Computer beats world chess champion", 1997), ("⚫", "Computer beats a top Go champion", 2016),
    ]),
    ("Music makers and players", "Earliest", "Latest", year, [
        ("🎹", "Piano invented", 1700, "about 1700"), ("⏱️", "Metronome patented", 1815),
        ("🎷", "Saxophone patented", 1846), ("📯", "Phonograph invented", 1877), ("🎶", "LP records arrive", 1948),
        ("📼", "Cassette tapes arrive", 1963), ("💿", "First CD players go on sale", 1982),
        ("🎧", "MP3 files get their name", 1995),
    ]),
    ("Photography through history", "Earliest", "Latest", year, [
        ("🖼️", "Oldest photo that still exists", 1826, "about 1826"), ("🤳", "First photo selfie", 1839),
        ("🌈", "First color photo", 1861), ("🦴", "First X-ray picture", 1895),
        ("📸", "First instant camera goes on sale", 1948), ("🌍", "Earthrise photo from Moon orbit", 1968),
        ("💾", "First digital camera built", 1975), ("🕳️", "First picture of a black hole", 2019),
    ]),
    ("Sports firsts", "Earliest", "Latest", year, [
        ("⛵", "First America's Cup race", 1851), ("🐎", "First Kentucky Derby", 1875),
        ("🏀", "Basketball invented", 1891), ("🏛️", "First modern Olympics", 1896),
        ("🚴", "First Tour de France", 1903), ("⛷️", "First Winter Olympics", 1924),
        ("⚽", "First men's soccer World Cup", 1930), ("🏅", "First Paralympics", 1960),
        ("🏆", "First women's soccer World Cup", 1991),
    ]),
    ("Summer Olympics host cities", "Earliest", "Latest", year, [
        ("🥨", "Berlin", 1936), ("🌲", "Helsinki", 1952), ("🏟️", "Rome", 1960), ("🌮", "Mexico City", 1968),
        ("🍁", "Montreal", 1976), ("🍜", "Seoul", 1988), ("🎨", "Barcelona", 1992), ("🦘", "Sydney", 2000),
        ("🐼", "Beijing", 2008), ("🏖️", "Rio de Janeiro", 2016),
    ]),
    ("Countries by year of independence", "Earliest", "Latest", year, [
        ("🗽", "United States", 1776), ("🥁", "Haiti", 1804), ("🦜", "Brazil", 1822), ("🌲", "Finland", 1917),
        ("🐘", "India", 1947), ("🍫", "Ghana", 1957), ("🏝️", "Jamaica", 1962), ("🐅", "Bangladesh", 1971),
        ("🏜️", "Namibia", 1990), ("🦒", "South Sudan", 2011),
    ]),
    ("The story of everything", "Longest ago", "Most recent", ago, [
        ("💥", "The Big Bang", -13.8e9), ("🌍", "Earth forms", -4.5e9),
        ("🦠", "First life", -3.5e9, "at least 3.5 billion years ago"), ("🌳", "First trees", -385e6),
        ("🥚", "First dinosaurs", -230e6), ("☄️", "Giant dinosaurs die out", -66e6),
        ("👣", "First modern humans", -300000), ("🌾", "First farms", -12000),
        ("🐫", "Great Pyramid finished", -4600),
    ]),
    ("Prehistoric creatures", "Longest ago", "Most recent", ago, [
        ("🐚", "First trilobites", -520e6), ("🐟", "Dunkleosteus, an armored fish", -360e6),
        ("🦎", "Dimetrodon, with its big sail", -280e6), ("🥚", "First dinosaurs", -230e6),
        ("🦕", "Stegosaurus", -150e6), ("🐊", "Spinosaurus", -95e6), ("🦅", "Velociraptor", -75e6),
        ("🦖", "Tyrannosaurus rex", -67e6), ("🦈", "Megalodon, a giant shark", -10e6),
        ("🐯", "Smilodon, a saber-toothed cat", -1e6),
    ]),

    # ---- people and culture -----------------------------------------------------------
    ("Scientists and inventors by birth", "Earliest", "Latest", year, [
        ("🛁", "Archimedes", -287, "about 287 BC"), ("🎨", "Leonardo da Vinci", 1452), ("🔭", "Galileo Galilei", 1564),
        ("🍎", "Isaac Newton", 1643), ("🪁", "Benjamin Franklin", 1706), ("🐢", "Charles Darwin", 1809),
        ("💡", "Thomas Edison", 1847), ("☢️", "Marie Curie", 1867), ("🕰️", "Albert Einstein", 1879),
        ("💻", "Alan Turing", 1912), ("🌌", "Stephen Hawking", 1942),
    ]),
    ("People in history by birth", "Earliest", "Latest", year, [
        ("⚱️", "Tutankhamun", -1341, "about 1341 BC"), ("🐴", "Alexander the Great", -356), ("🐍", "Cleopatra", -69),
        ("🏹", "Genghis Khan", 1162, "about 1162"), ("⚔️", "Joan of Arc", 1412, "about 1412"),
        ("✒️", "William Shakespeare", 1564), ("🎖️", "Napoleon", 1769), ("👑", "Queen Victoria", 1819),
        ("🕊️", "Mahatma Gandhi", 1869), ("🛩️", "Amelia Earhart", 1897), ("🎤", "Martin Luther King Jr.", 1929),
    ]),
    ("Composers by birth", "Earliest", "Latest", year, [
        ("🎻", "Antonio Vivaldi", 1678), ("⛪", "Johann Sebastian Bach", 1685), ("🎼", "Wolfgang Amadeus Mozart", 1756),
        ("🌩️", "Ludwig van Beethoven", 1770), ("🎹", "Frédéric Chopin", 1810), ("🦢", "Pyotr Tchaikovsky", 1840),
        ("🌙", "Claude Debussy", 1862), ("🔥", "Igor Stravinsky", 1882), ("🎷", "George Gershwin", 1898),
    ]),
    ("Paintings by year", "Oldest", "Newest", year, [
        ("🐚", "The Birth of Venus", 1485, "about 1485"), ("⛪", "Sistine Chapel ceiling", 1512),
        ("🌃", "The Night Watch", 1642), ("👂", "Girl with a Pearl Earring", 1665, "about 1665"),
        ("🌊", "The Great Wave (a print)", 1831, "about 1831"), ("🪑", "Whistler's Mother", 1871),
        ("🌌", "The Starry Night", 1889), ("🌾", "American Gothic", 1930), ("🐂", "Guernica", 1937),
        ("☕", "Nighthawks", 1942),
    ]),
    ("Classic books by year", "Oldest", "Newest", year, [
        ("🐴", "Don Quixote", 1605), ("🏝️", "Robinson Crusoe", 1719), ("💌", "Pride and Prejudice", 1813),
        ("⚡", "Frankenstein", 1818), ("👻", "A Christmas Carol", 1843), ("🐋", "Moby-Dick", 1851),
        ("🐇", "Alice's Adventures in Wonderland", 1865), ("🗺️", "Treasure Island", 1883), ("🦇", "Dracula", 1897),
        ("🥂", "The Great Gatsby", 1925),
    ]),
    ("Children's books by year", "Oldest", "Newest", year, [
        ("👭", "Little Women", 1868), ("🌪️", "The Wonderful Wizard of Oz", 1900), ("🌷", "The Secret Garden", 1911),
        ("🍯", "Winnie-the-Pooh", 1926), ("🌹", "The Little Prince", 1943), ("🕷️", "Charlotte's Web", 1952),
        ("👹", "Where the Wild Things Are", 1963), ("🐛", "The Very Hungry Caterpillar", 1969),
        ("📚", "Matilda", 1988), ("⚡", "The first Harry Potter book", 1997), ("✏️", "Diary of a Wimpy Kid", 2007),
    ]),
    ("Modern novels by year", "Oldest", "Newest", year, [
        ("💍", "The Hobbit", 1937), ("👁️", "Nineteen Eighty-Four", 1949), ("🔥", "Fahrenheit 451", 1953),
        ("🐦", "To Kill a Mockingbird", 1960), ("🏜️", "Dune", 1965), ("🦈", "Jaws", 1974),
        ("🦖", "Jurassic Park", 1990), ("🖼️", "The Da Vinci Code", 2003), ("🏹", "The Hunger Games", 2008),
    ]),
    ("Movies by year", "Oldest", "Newest", year, [
        ("👠", "The Wizard of Oz", 1939), ("☔", "Singin' in the Rain", 1952), ("🚿", "Psycho", 1960),
        ("🎶", "The Sound of Music", 1965), ("🦈", "Jaws", 1975), ("👽", "E.T.", 1982), ("🏠", "Home Alone", 1990),
        ("🚢", "Titanic", 1997), ("💙", "Avatar", 2009),
    ]),
    ("Animated movies by year", "Oldest", "Newest", year, [
        ("🍎", "Snow White and the Seven Dwarfs", 1937), ("🐘", "Dumbo", 1941), ("👠", "Cinderella", 1950),
        ("🐻", "The Jungle Book", 1967), ("🧜", "The Little Mermaid", 1989), ("🧸", "Toy Story", 1995),
        ("🐠", "Finding Nemo", 2003), ("🎈", "Up", 2009), ("❄️", "Frozen", 2013), ("🕯️", "Encanto", 2021),
    ]),

    # ---- animals ------------------------------------------------------------------------
    ("Animals by weight", "Lightest", "Heaviest", weight, [
        ("🐁", "House mouse", 0.02), ("🐿️", "Gray squirrel", 0.5), ("🐈", "House cat", 4.5), ("🐺", "Gray wolf", 40),
        ("🦁", "Lion", 170), ("🐎", "Horse", 500), ("🦛", "Hippo", 1500), ("🐘", "African elephant", 6000),
        ("🐋", "Blue whale", 150000),
    ]),
    ("More animals by weight", "Lightest", "Heaviest", weight, [
        ("🌺", "Hummingbird", 0.003), ("🐹", "Hamster", 0.12), ("🐾", "Guinea pig", 1), ("🦊", "Red fox", 6),
        ("🐒", "Chimpanzee", 45), ("🐼", "Giant panda", 100), ("🐻", "Male polar bear", 450), ("🦒", "Giraffe", 1000),
        ("🦏", "White rhino", 2300), ("🐳", "Humpback whale", 30000),
    ]),
    ("Birds by weight", "Lightest", "Heaviest", weight, [
        ("🌺", "Hummingbird", 0.003), ("🐦", "House sparrow", 0.03), ("🐤", "American robin", 0.077),
        ("🕊️", "Pigeon", 0.35), ("🦆", "Mallard duck", 1.1), ("🦅", "Bald eagle", 4.5), ("🦢", "Mute swan", 11),
        ("🐧", "Emperor penguin", 30), ("🥚", "Ostrich", 120),
    ]),
    ("Animals by top speed", "Slowest", "Fastest", "about {} km/h", [
        ("🐌", "Garden snail", 0.05), ("🦥", "Three-toed sloth", 0.25), ("🐔", "Chicken", 14),
        ("🐘", "Elephant", 25), ("🏃", "The fastest human", 45), ("🥚", "Ostrich", 70),
        ("🐆", "Cheetah", 100, "about 100 km/h"), ("🦅", "Diving peregrine falcon", 320, "over 320 km/h"),
    ]),
    ("Animals by how long they live", "Shortest", "Longest", "about {} years", [
        ("🦟", "Adult mayfly", 0.003, "about a day"), ("🐝", "Worker honeybee in summer", 0.12, "about 6 weeks"),
        ("🐹", "Pet hamster", 2, "2 to 3 years"), ("🐇", "Pet rabbit", 9, "8 to 12 years"),
        ("🐎", "Horse", 27, "25 to 30 years"), ("🐘", "African elephant", 65, "60 to 70 years"),
        ("🐢", "Giant tortoise", 110, "100 years or more"), ("🐋", "Bowhead whale", 200, "200 years or more"),
    ]),
    ("Animals by length of pregnancy", "Shortest", "Longest", "about {} days", [
        ("🐹", "Hamster", 16), ("🐇", "Rabbit", 31), ("🐈", "Cat", 64), ("🐖", "Pig", 114), ("🐑", "Sheep", 148),
        ("🐎", "Horse", 340), ("🦒", "Giraffe", 440), ("🐘", "Elephant", 650),
    ]),
    ("Animals by number of legs", "Fewest", "Most", "{} legs", [
        ("🐍", "Snake", 0), ("🐧", "Penguin", 2), ("🐎", "Horse", 4), ("🐜", "Ant", 6), ("🕷️", "Spider", 8),
        ("🦀", "Crab, claws included", 10), ("🐞", "Pill bug", 14), ("🐛", "House centipede", 30),
    ]),
    ("Grown-up animals by number of teeth", "Fewest", "Most", "{} teeth", [
        ("🐔", "Chicken", 0), ("🐁", "Mouse", 16), ("🐇", "Rabbit", 28), ("🐈", "Cat", 30), ("🧑", "Human", 32),
        ("🐕", "Dog", 42), ("🐀", "Virginia opossum", 50), ("🐬", "Bottlenose dolphin", 90, "80 to 100 teeth"),
        ("🦈", "Great white shark", 300, "about 300 teeth"),
    ]),
    ("Sea animals by length", "Shortest", "Longest", length, [
        ("🦐", "Antarctic krill", 0.06), ("🐠", "Clownfish", 0.11), ("🐢", "Green sea turtle", 1.1),
        ("🐬", "Bottlenose dolphin", 3), ("🦈", "Great white shark", 4.5), ("🖤", "Orca", 7),
        ("🐳", "Humpback whale", 14), ("🐋", "Blue whale", 25),
    ]),
    ("Wingspans, tip to tip", "Smallest", "Biggest", length, [
        ("🦋", "Monarch butterfly", 0.1), ("🐦", "House sparrow", 0.23), ("🕊️", "Pigeon", 0.65),
        ("🌽", "American crow", 0.92), ("🦅", "Bald eagle", 2), ("🌊", "Wandering albatross", 3.1),
        ("🛩️", "The Wright brothers' first plane", 12.3), ("✈️", "Jumbo jet", 64),
    ]),
    ("Eggs by weight", "Lightest", "Heaviest", "about {:,} g", [
        ("🌺", "Hummingbird egg", 0.5), ("🐦", "American robin egg", 6), ("🍱", "Quail egg", 11),
        ("🍳", "Chicken egg", 57), ("🦆", "Goose egg", 145), ("🌿", "Emu egg", 600), ("🥚", "Ostrich egg", 1400),
        ("🦕", "Egg of the extinct elephant bird", 10000),
    ]),

    # ---- places --------------------------------------------------------------------------
    ("Mountains by height", "Lowest", "Highest", "{:,} m", [
        ("🍽️", "Table Mountain", 1085), ("🦘", "Mount Kosciuszko", 2228), ("⚡", "Mount Olympus, Greece", 2918),
        ("🗻", "Mount Fuji", 3776), ("⛷️", "Mont Blanc", 4806, "about 4,806 m"), ("🦁", "Kilimanjaro", 5895),
        ("🦙", "Aconcagua", 6961), ("🏔️", "Mount Everest", 8849),
    ]),
    ("Volcanoes by height", "Lowest", "Highest", "about {:,} m", [
        ("🏝️", "Stromboli", 924), ("🍕", "Vesuvius", 1281), ("🌲", "Mount St. Helens", 2549), ("🗻", "Mount Fuji", 3776),
        ("🌺", "Mauna Loa", 4169), ("🌮", "Popocatépetl", 5400), ("🦁", "Kilimanjaro", 5895),
        ("🦙", "Ojos del Salado", 6890),
    ]),
    ("Landmarks by height", "Shortest", "Tallest", "about {:,} m", [
        ("🍝", "Leaning Tower of Pisa", 56), ("🕌", "Taj Mahal", 73), ("🔔", "Big Ben's tower", 96),
        ("🏛️", "Washington Monument", 169), ("🌈", "Gateway Arch", 192), ("🗼", "Eiffel Tower", 330),
        ("🏙️", "Empire State Building, tip included", 443), ("🍁", "CN Tower", 553), ("🐼", "Shanghai Tower", 632),
        ("🏗️", "Burj Khalifa", 828),
    ]),
    ("Things by height", "Shortest", "Tallest", "about {:,} m", [
        ("🏀", "Basketball hoop", 3), ("🦒", "Giraffe", 5), ("🦁", "Great Sphinx", 20),
        ("🌴", "Christ the Redeemer, without its base", 30), ("🌈", "Niagara's Horseshoe Falls", 57),
        ("🗽", "Statue of Liberty and its base", 93), ("🗼", "Eiffel Tower", 330), ("💦", "Angel Falls", 979),
        ("🏔️", "Mount Everest", 8849),
    ]),
    ("Rivers by length", "Shortest", "Longest", "about {:,} km", [
        ("💂", "Thames", 346), ("🗼", "Seine", 777), ("🏰", "Rhine", 1230), ("🏜️", "Colorado (the one in the Grand Canyon)", 2330),
        ("🎻", "Danube", 2850), ("🎷", "Mississippi", 3770), ("🦍", "Congo", 4700), ("🐊", "Nile", 6650),
    ]),
    ("Small countries by area", "Smallest", "Biggest", "about {:,} km²", [
        ("⛪", "Vatican City", 0.5), ("🎰", "Monaco", 2), ("🌴", "Nauru", 21), ("🏰", "San Marino", 61),
        ("⛷️", "Liechtenstein", 160), ("⛵", "Malta", 316), ("🏦", "Luxembourg", 2590), ("🏝️", "Jamaica", 11000),
        ("🧇", "Belgium", 30700),
    ]),
    ("Countries by area", "Smallest", "Biggest", "about {:,} km²", [
        ("🌋", "Iceland", 103000), ("🍕", "Italy", 301000), ("🦒", "Kenya", 580000), ("🐫", "Egypt", 1000000),
        ("🌮", "Mexico", 1960000), ("🐅", "India", 3290000), ("🦜", "Brazil", 8510000), ("🍁", "Canada", 9980000),
        ("🐻", "Russia", 17100000),
    ]),
    ("US states by area", "Smallest", "Biggest", "about {:,} square miles", [
        ("⛵", "Rhode Island", 1500), ("🥇", "Delaware", 2500), ("🍂", "Connecticut", 5500), ("🎡", "New Jersey", 8700),
        ("⛰️", "West Virginia", 24000), ("🦞", "Maine", 35000), ("🐊", "Florida", 66000), ("🏔️", "Colorado", 104000),
        ("🌉", "California", 164000), ("🤠", "Texas", 269000), ("🐻", "Alaska", 665000),
    ]),
    ("Continents and oceans by area", "Smallest", "Biggest", "about {} million km²", [
        ("🦘", "Australia", 7.7), ("🏰", "Europe", 10), ("🐧", "Antarctica", 14), ("🦙", "South America", 18),
        ("🦅", "North America", 24), ("🦁", "Africa", 30), ("🐼", "Asia", 44), ("🐠", "Indian Ocean", 70),
        ("🐋", "Pacific Ocean", 160),
    ]),
    ("Islands by area", "Smallest", "Biggest", "about {:,} km²", [
        ("🗽", "Manhattan", 59), ("🏖️", "Long Island, New York", 3500), ("🐸", "Puerto Rico's main island", 8800),
        ("🍋", "Sicily", 25500), ("☘️", "Ireland", 84000), ("💂", "Great Britain", 210000), ("🦎", "Madagascar", 590000),
        ("🦜", "New Guinea", 780000), ("🧊", "Greenland", 2100000),
    ]),
    ("Cities from south to north", "Farthest south", "Farthest north", latitude, [
        ("🦘", "Melbourne", -37.8), ("🏖️", "Rio de Janeiro", -22.9), ("🦒", "Nairobi", -1.3), ("🛺", "Bangkok", 13.8),
        ("🌺", "Honolulu", 21.3), ("🐫", "Cairo", 30.0), ("🗽", "New York", 40.7), ("💂", "London", 51.5),
        ("🧊", "Reykjavik", 64.1),
    ]),
    ("US cities from west to east", "Farthest west", "Farthest east", longitude, [
        ("🌺", "Honolulu", -157.9), ("☔", "Seattle", -122.3), ("🎬", "Los Angeles", -118.2), ("🏔️", "Denver", -105.0),
        ("🤠", "Dallas", -96.8), ("🍕", "Chicago", -87.6), ("🍑", "Atlanta", -84.4), ("🏖️", "Miami", -80.2),
        ("🗽", "New York", -74.0), ("🦞", "Boston", -71.1),
    ]),
    ("World cities, left to right on a map", "Farthest west", "Farthest east", longitude, [
        ("🌉", "San Francisco", -122.4), ("🌮", "Mexico City", -99.1), ("🗽", "New York", -74.0),
        ("🏖️", "Rio de Janeiro", -43.2), ("💂", "London", -0.1), ("🏟️", "Rome", 12.5), ("🐫", "Cairo", 31.2),
        ("🏏", "Mumbai", 72.9), ("🛺", "Bangkok", 100.5), ("🗼", "Tokyo", 139.7), ("🦘", "Sydney", 151.2),
        ("🥝", "Auckland", 174.8),
    ]),
    ("Lakes by depth", "Shallowest", "Deepest", "about {:,} m at its deepest", [
        ("🎢", "Lake Erie", 64), ("🦕", "Loch Ness", 230), ("🍕", "Lake Michigan", 281), ("🚢", "Lake Superior", 406),
        ("⛷️", "Lake Tahoe", 501), ("🌋", "Crater Lake", 594), ("🐠", "Lake Tanganyika", 1470),
        ("🧊", "Lake Baikal", 1642),
    ]),
    ("Waterfalls by height", "Shortest", "Tallest", "about {:,} m", [
        ("🧊", "Gullfoss, Iceland", 32), ("🍁", "Niagara's Horseshoe Falls", 57), ("🦜", "Iguazu Falls", 82),
        ("🦛", "Victoria Falls", 108), ("🌲", "Multnomah Falls, Oregon", 189), ("🥝", "Sutherland Falls, New Zealand", 580),
        ("🧗", "Yosemite Falls", 739), ("💦", "Angel Falls", 979),
    ]),

    # ---- sports ------------------------------------------------------------------------------
    ("Places to play by length", "Shortest", "Longest", "{} m", [
        ("🏓", "Table tennis table", 2.74), ("🏸", "Badminton court", 13.4), ("🏐", "Volleyball court", 18),
        ("🎾", "Tennis court", 23.8), ("🏀", "Pro basketball court", 28.7), ("🏒", "Pro hockey rink", 61),
        ("🏈", "Football field and its end zones", 110), ("🐎", "Polo field", 274),
    ]),
    ("Balls by width", "Smallest", "Biggest", "about {} cm across", [
        ("🔮", "Standard marble", 1.6), ("⛳", "Golf ball", 4.3), ("🎱", "Pool ball", 5.7), ("🎾", "Tennis ball", 6.7),
        ("⚾", "Baseball", 7.4), ("🥎", "Softball", 9.7), ("⚽", "Soccer ball", 22), ("🏀", "Men's basketball", 24),
    ]),
    ("Balls by weight", "Lightest", "Heaviest", "about {:,} g", [
        ("🏓", "Table tennis ball", 2.7), ("🎯", "Squash ball", 24), ("⛳", "Golf ball", 46), ("🎾", "Tennis ball", 58),
        ("⚾", "Baseball", 145), ("🥎", "Softball", 190), ("🏐", "Volleyball", 270), ("⚽", "Soccer ball", 430),
        ("🏀", "Men's basketball", 620), ("🏋️", "Men's shot put", 7260),
    ]),
    ("Heights in sports", "Lowest", "Highest", "about {:,} cm", [
        ("🏓", "Table tennis net", 15), ("⚾", "Pitcher's mound", 25), ("🎾", "Tennis net, in the middle", 91),
        ("🏃", "Men's 110 m hurdle", 107), ("🏸", "Badminton net, in the middle", 152),
        ("🏐", "Men's volleyball net", 243), ("🏀", "Basketball hoop", 305), ("🏊", "High diving platform", 1000),
    ]),
    ("Sports by players per side", "Fewest", "Most", "{} at a time", [
        ("🎾", "Singles tennis", 1), ("🏖️", "Beach volleyball", 2), ("🐎", "Polo", 4), ("🏀", "Basketball", 5),
        ("🏒", "Ice hockey", 6), ("🤾", "Handball", 7), ("⚾", "Baseball", 9), ("⚽", "Soccer", 11),
        ("🏉", "Rugby union", 15), ("🦘", "Australian rules football", 18),
    ]),

    # ---- numbers and measuring ------------------------------------------------------------------
    ("Shapes by number of sides", "Fewest", "Most", "{} sides", [
        ("🔺", "Triangle", 3), ("🟦", "Square", 4), ("🏠", "Pentagon", 5), ("🐝", "Hexagon", 6), ("🌈", "Heptagon", 7),
        ("🛑", "Octagon", 8), ("⚾", "Nonagon", 9), ("🎳", "Decagon", 10), ("🕛", "Dodecagon", 12),
    ]),
    ("Instruments by number of strings", "Fewest", "Most", "{} strings", [
        ("🐉", "Erhu, a Chinese fiddle", 2), ("🐻", "Russian balalaika", 3), ("🎻", "Violin", 4),
        ("🪕", "Bluegrass banjo", 5), ("🎸", "Standard guitar", 6), ("🎶", "Mandolin", 8), ("🌸", "Japanese koto", 13),
        ("👼", "Concert harp", 47), ("🎹", "Grand piano", 230, "about 230 strings"),
    ]),
    ("How many are there?", "Fewest", "Most", "{}", [
        ("🪐", "Planets going around the Sun", 8), ("🎳", "Bowling pins", 10), ("🎲", "Dots on one die", 21),
        ("🔤", "Letters in the English alphabet", 26), ("🗽", "US states", 50), ("♟️", "Squares on a chessboard", 64),
        ("🎹", "Keys on a piano", 88), ("🦴", "Bones in a grown-up", 206), ("⭕", "Degrees in a circle", 360),
    ]),
    ("Count them up", "Fewest", "Most", "{}", [
        ("🏅", "Olympic rings", 5), ("❌", "Squares in tic-tac-toe", 9), ("🗽", "Stripes on the US flag", 13),
        ("🎲", "Dominoes in a double-six set", 28), ("♟️", "Chess pieces at the start", 32),
        ("🃏", "Cards in a deck, no jokers", 52), ("⏱️", "Seconds in a minute", 60),
        ("🔢", "Squares in a sudoku", 81), ("🐸", "Days in a leap year", 366), ("📄", "Sheets in a ream of paper", 500),
    ]),
    ("Lengths of time", "Shortest", "Longest", "{}", [
        ("😉", "A blink", 0.3, "less than half a second"), ("🌞", "Sunlight's trip to Earth", 500, "about 8 minutes"),
        ("🏀", "Pro basketball game clock", 2880, "48 minutes"), ("⚽", "Pro soccer match", 5400, "90 minutes"),
        ("🌍", "One spin of Earth", 86164, "about 24 hours"), ("🌿", "A fortnight", 1209600, "14 days"),
        ("🌕", "Full moon to full moon", 2551443, "about 29.5 days"),
        ("🏅", "Between Summer Olympics", 126230400, "4 years"),
        ("☄️", "One loop of Halley's Comet", 2.4e9, "about 76 years"),
        ("🏛️", "A millennium", 3.16e10, "1,000 years"),
    ]),
    ("Units of length", "Shortest", "Longest", "{} m", [
        ("🔬", "Nanometer", 1e-9, "a billionth of a meter"), ("🐜", "Millimeter", 0.001), ("🍬", "Centimeter", 0.01),
        ("📎", "Inch", 0.0254), ("👟", "Foot", 0.3048), ("🧵", "Yard", 0.9144), ("🚪", "Meter", 1),
        ("🚶", "Kilometer", 1000, "1,000 m"), ("🛣️", "Mile", 1609, "about 1,609 m"),
        ("🌟", "Light-year", 9.46e15, "about 9.5 trillion km"),
    ]),
    ("US kitchen measures", "Smallest", "Biggest", "about {:,} ml", [
        ("🥄", "Teaspoon", 5), ("🍯", "Tablespoon", 15), ("🥃", "Fluid ounce", 30), ("☕", "Cup", 237),
        ("🍦", "Pint", 473), ("🧃", "Quart", 946), ("🥤", "Liter", 1000, "1,000 ml"), ("🥛", "Gallon", 3785),
    ]),
    ("Units of weight", "Lightest", "Heaviest", "{:,} g", [
        ("🧂", "Milligram", 0.001), ("💎", "Carat", 0.2), ("📎", "Gram", 1), ("✉️", "Ounce", 28.3), ("🍞", "Pound", 454),
        ("🍍", "Kilogram", 1000), ("🎳", "Stone", 6350), ("🐂", "US ton", 907185), ("🚗", "Metric ton", 1000000),
    ]),
    ("Number words", "Smallest", "Biggest", "{:,}", [
        ("🧦", "Pair", 2), ("🎶", "Trio", 3), ("🥚", "Dozen", 12), ("🍩", "Baker's dozen", 13), ("🎂", "Score", 20),
        ("📦", "Gross", 144), ("💰", "Grand", 1000), ("🏙️", "Million", 1000000), ("🌌", "Billion", 1000000000),
        ("🤯", "Googol", 1e100, "a 1 with 100 zeros"),
    ]),
    ("Roman numerals", "Smallest", "Biggest", "{:,}", [
        ("🏺", "IX", 9), ("🍇", "XIV", 14), ("🐎", "XXIX", 29), ("🛡️", "XL", 40), ("🌿", "LXX", 70), ("⚔️", "XC", 90),
        ("🏛️", "CD", 400), ("🦅", "DC", 600), ("🏟️", "CM", 900), ("👑", "MMX", 2010),
    ]),
    ("Numbers in Spanish", "Smallest", "Biggest", "{:,}", [
        ("🍎", "dos", 2), ("🍋", "cinco", 5), ("🍇", "siete", 7), ("🍊", "nueve", 9), ("🍓", "doce", 12),
        ("🍐", "quince", 15), ("🍒", "veinte", 20), ("🍉", "cincuenta", 50), ("🍍", "cien", 100), ("🥝", "mil", 1000),
    ]),
    ("Numbers in French", "Smallest", "Biggest", "{:,}", [
        ("🍎", "deux", 2), ("🍋", "quatre", 4), ("🍇", "sept", 7), ("🍊", "onze", 11), ("🍓", "quinze", 15),
        ("🍐", "vingt", 20), ("🍒", "quarante", 40), ("🍉", "soixante", 60), ("🍍", "cent", 100), ("🥝", "mille", 1000),
    ]),
    ("Greek letters in alphabet order", "First", "Last", "letter {} of 24", [
        ("Α", "Alpha", 1), ("Γ", "Gamma", 3), ("Δ", "Delta", 4), ("Ε", "Epsilon", 5), ("Θ", "Theta", 8),
        ("Κ", "Kappa", 10), ("Λ", "Lambda", 11), ("Π", "Pi", 16), ("Σ", "Sigma", 18), ("Φ", "Phi", 21),
        ("Ω", "Omega", 24),
    ]),
    ("Chinese zodiac animals in order", "First", "Last", "number {} of 12", [
        ("🐀", "Rat", 1), ("🐂", "Ox", 2), ("🐅", "Tiger", 3), ("🐇", "Rabbit", 4), ("🐉", "Dragon", 5), ("🐍", "Snake", 6),
        ("🐎", "Horse", 7), ("🐐", "Goat", 8), ("🐒", "Monkey", 9), ("🐓", "Rooster", 10), ("🐕", "Dog", 11),
        ("🐖", "Pig", 12),
    ]),
    ("Special days in the year", "Start of the year", "End of the year", day, [
        ("🎆", "New Year's Day", 101), ("💘", "Valentine's Day", 214), ("☘️", "St. Patrick's Day", 317),
        ("🌍", "Earth Day", 422), ("🎺", "Cinco de Mayo", 505), ("✊", "Juneteenth", 619),
        ("🎇", "US Independence Day", 704), ("🎃", "Halloween", 1031), ("🎖️", "Veterans Day", 1111),
        ("🎄", "Christmas Day", 1225),
    ]),
    ("Music notes by length", "Shortest", "Longest", "{} × a quarter note", [
        ("🎵", "Sixteenth note", 0.25), ("🎸", "Eighth note", 0.5), ("🥁", "Dotted eighth note", 0.75),
        ("🎹", "Quarter note", 1), ("🎺", "Dotted quarter note", 1.5), ("🎻", "Half note", 2),
        ("🎷", "Dotted half note", 3), ("🎼", "Whole note", 4),
    ]),
    ("Poker hands", "Weakest", "Strongest", "{}", [
        ("🃏", "High card", 1, "1,302,540 possible hands"), ("👯", "One pair", 2, "1,098,240 possible hands"),
        ("👟", "Two pair", 3, "123,552 possible hands"), ("🍀", "Three of a kind", 4, "54,912 possible hands"),
        ("📏", "Straight", 5, "10,200 possible hands"), ("🌊", "Flush", 6, "5,108 possible hands"),
        ("🏠", "Full house", 7, "3,744 possible hands"), ("🎲", "Four of a kind", 8, "624 possible hands"),
        ("🚀", "Straight flush", 9, "36 possible hands"), ("👑", "Royal flush", 10, "4 possible hands"),
    ]),
    ("Wedding anniversaries by classic gift", "Fewest years", "Most years", "{} years", [
        ("📄", "Paper", 1), ("☁️", "Cotton", 2), ("👜", "Leather", 3), ("🌳", "Wood", 5), ("🥫", "Tin", 10),
        ("🔮", "Crystal", 15), ("🍽️", "China", 20), ("🥈", "Silver", 25), ("🦪", "Pearl", 30), ("❤️", "Ruby", 40),
        ("🥇", "Gold", 50), ("💎", "Diamond", 60),
    ]),
    ("Birthstones by month", "Start of the year", "End of the year", month, [
        ("🍷", "Garnet", 1), ("🟣", "Amethyst", 2), ("🌊", "Aquamarine", 3), ("💎", "Diamond", 4), ("🟢", "Emerald", 5),
        ("🦪", "Pearl", 6), ("❤️", "Ruby", 7), ("🍏", "Peridot", 8), ("🔵", "Sapphire", 9), ("🌈", "Opal", 10),
        ("🟠", "Topaz", 11), ("🏜️", "Turquoise", 12),
    ]),

    # ---- this and that ----------------------------------------------------------------------------
    ("Peppers by how hot they are", "Mildest", "Hottest", "{:,} heat units", [
        ("🥗", "Bell pepper", 0), ("🌮", "Poblano", 1500, "1,000 to 2,500 heat units"),
        ("🌶️", "Jalapeño", 5000, "2,500 to 10,000 heat units"), ("🥑", "Serrano", 16000, "10,000 to 25,000 heat units"),
        ("🧂", "Cayenne", 40000, "25,000 to 50,000 heat units"),
        ("🔥", "Habanero", 200000, "100,000 to 350,000 heat units"),
        ("👻", "Ghost pepper", 1000000, "about 1 million heat units"),
        ("💀", "Carolina Reaper", 1640000, "about 1.6 million heat units"),
    ]),
    ("Fruit by weight", "Lightest", "Heaviest", "about {:,} g each", [
        ("🧁", "Blueberry", 1.5), ("🍇", "Grape", 5), ("🍓", "Strawberry", 15), ("🥝", "Kiwi", 75), ("🍎", "Apple", 180),
        ("🥥", "Brown coconut", 650), ("🍍", "Pineapple", 1500), ("🍉", "Watermelon", 9000),
    ]),
    ("Tiny things by size", "Smallest", "Biggest", "{}", [
        ("⚛️", "Hydrogen atom", 0.1, "about 0.1 nanometers"), ("🧬", "Width of a strand of DNA", 2, "about 2 nanometers"),
        ("🤧", "Flu virus", 100, "about 100 nanometers"), ("🦠", "E. coli germ", 2000, "about 0.002 mm"),
        ("🩸", "Red blood cell", 7500, "about 0.0075 mm"), ("💇", "Width of a human hair", 75000, "about 0.075 mm"),
        ("🧂", "Grain of table salt", 300000, "about 0.3 mm"), ("🐕", "Flea", 2.5e6, "about 2.5 mm"),
        ("🐞", "Ladybug", 7e6, "about 7 mm"),
    ]),
    ("Sounds by loudness", "Quietest", "Loudest", "about {} decibels", [
        ("🌬️", "Breathing", 10), ("🍃", "Rustling leaves", 20), ("🤫", "Whisper", 30), ("🗣️", "Conversation", 60),
        ("🧹", "Vacuum cleaner", 75), ("🌱", "Gas lawn mower", 90), ("🎸", "Rock concert", 110),
        ("✈️", "Jet taking off right next to you", 140),
    ]),
    ("Things by speed", "Slowest", "Fastest", "about {:,} km/h", [
        ("🐌", "Garden snail", 0.05), ("🚶", "Person walking", 5), ("🏃", "The fastest human", 45),
        ("🚗", "Car on the highway", 105), ("🚄", "Bullet train", 300), ("✈️", "Passenger jet", 900),
        ("🔊", "Sound", 1235), ("🛰️", "The Space Station", 28000), ("🌍", "Earth going around the Sun", 107000),
        ("💡", "Light", 1079000000),
    ]),
    ("Things that move by weight", "Lightest", "Heaviest", weight, [
        ("🛹", "Skateboard", 3), ("🚲", "Bicycle", 12), ("🏍️", "Motorcycle", 200), ("🚗", "Family car", 1500),
        ("🚌", "Empty school bus", 11000), ("🚛", "Fully loaded semi truck", 36000),
        ("🚂", "Freight locomotive", 190000), ("✈️", "Fully loaded jumbo jet", 400000),
        ("🚢", "The Titanic", 52000000), ("⚓", "Big aircraft carrier", 100000000),
    ]),
    ("Things that move by length", "Shortest", "Longest", length, [
        ("🛹", "Skateboard", 0.8), ("🚲", "Bicycle", 1.7), ("🚗", "Family car", 4.7), ("🚌", "Full-size school bus", 12),
        ("🚀", "Space Shuttle", 37), ("✈️", "Jumbo jet", 71), ("🌕", "Saturn V Moon rocket", 111),
        ("🚢", "The Titanic", 269), ("⚓", "Big aircraft carrier", 333),
    ]),
    ("Distances", "Shortest", "Longest", length, [
        ("🏊", "Length of an Olympic pool", 50, "50 m"), ("🏈", "Football field, goal line to goal line", 91),
        ("🏃", "One lap of a running track", 400, "400 m"), ("🛣️", "A mile", 1609, "about 1.6 km"),
        ("🥐", "England to France, at the closest", 33000), ("🏅", "A marathon", 42195, "42.2 km"),
        ("🚢", "Length of the Panama Canal", 82000), ("🏜️", "Length of the Grand Canyon", 446000),
        ("✈️", "New York to Los Angeles", 3940000), ("🌍", "Around the equator", 40075000),
        ("🌕", "Earth to the Moon", 384400000),
    ]),
]
