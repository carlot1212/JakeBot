"""The questions and animals for Jake's Critter.

To add an animal, copy one in ANIMALS and change it. It has an emoji, what's true of it, and a
fun fact or two. "What's true" is made of the short names in QUESTIONS:

    heavy    yes, it's heavier than a person
    heavy?   it depends, or people could argue about it. Then the two are never in the same puzzle
    -heavy   no. Only needed to take back something from MAMMAL, BIRD and so on

Any question you leave out counts as a "no", so go through them all. When in doubt, add the "?".
Keep at least 80 animals, or it gets hard to find 20 that go together.

Emoji have to be from 2019 or earlier, or Windows 10 and older phones show an empty box.
If there's no good one, use PAW, LEAF or WAVE.
"""

# Short name: the question. It has to read well for every animal, and be answered with yes or no.
QUESTIONS = {
    # what kind of animal
    "mammal": "Is it a mammal?",
    "backbone": "Does it have a backbone?",
    "warm": "Is it warm-blooded?",
    # its body
    "hair": "Is it covered in fur, hair or wool?",
    "feathers": "Does it have feathers?",
    "scales": "Is its skin covered in scales?",
    "wings": "Does it have wings?",
    "four": "Does it have four legs?",
    "many": "Does it have more than four legs?",
    "antennae": "Does it have antennae?",
    "hooves": "Does it have hooves?",
    "horns": "Can it grow horns or antlers?",
    "tail": "Does it have a tail?",
    "fins": "Does it have fins or flippers?",
    "teeth": "Does it have teeth?",
    "pattern": "Is it known for its stripes or spots?",
    "shell": "Does it have a shell or sharp spines?",
    "venom": "Does it have a venomous bite or sting?",
    "heavy": "Is it usually heavier than a person?",
    "bigger": "Is it bigger than a house cat?",
    "shoebox": "Would a full-grown one fit in a shoebox?",
    # what it can do
    "fly": "Can it fly?",
    "fast": "Can it run faster than most people?",
    "breathe": "Can it breathe underwater?",
    "burrow": "Does it dig burrows to live in?",
    # where it lives
    "ocean": "Does it live in the ocean?",
    "water": "Does it spend a lot of time in or on water?",
    "trees": "Does it spend most of its time in trees?",
    "jungle": "Can you find it in tropical rainforests?",
    "africa": "Is it native to Africa, or the seas around it?",
    "usa": "Is it native to the United States, or the seas around it?",
    "southamerica": "Is it native to South America, or the seas around it?",
    "tame": "Is it a common pet or farm animal?",
    # how it lives
    "groups": "Does it live in a group, like a herd, flock or pack?",
    "night": "Is it active mostly at night?",
    "plants": "Does it eat mostly plants?",
    "meat": "Does it eat other animals?",
    # its babies
    "eggs": "Does it lay eggs?",
    "single": "Does it usually have one baby at a time?",
    "calves": "Are its babies called calves?",
    "pups": "Are its babies called pups?",
}

# Questions that are so much alike that a puzzle only gets one of them.
ALIKE = [
    {"mammal", "hair", "warm"},
    {"feathers", "wings", "fly"},
    {"backbone", "many", "antennae"},
    {"ocean", "breathe", "water", "fins"},
    {"plants", "meat"},
    {"hooves", "horns"},
    {"calves", "pups"},
    {"bigger", "shoebox"},
    {"usa", "southamerica"},
]

PAW, LEAF, WAVE = "🐾", "🍃", "🌊"

# What's usually true of each kind of animal.
MAMMAL = "mammal warm backbone hair tail teeth four "
HERD = MAMMAL + "heavy bigger hooves groups plants fast single "
BIRD = "feathers wings fly warm backbone tail eggs trees? "
REPTILE = "backbone scales tail teeth four eggs meat "
FISH = "backbone scales tail teeth fins breathe water eggs meat "
SEA = "ocean water africa usa southamerica "
INSECT = "many antennae wings fly eggs shoebox africa usa southamerica jungle teeth? shell? "

ANIMALS = {
    # ---- cats, dogs, bears and the like ----
    "Lion": (
        "🦁", MAMMAL + "heavy bigger fast africa groups meat night? jungle?",
        "A lion's roar can be heard about 5 miles away.",
        "Lions rest or sleep for up to 20 hours a day.",
    ),
    "Tiger": (
        "🐅", MAMMAL + "heavy bigger fast pattern jungle meat night?",
        "No two tigers have the same stripes.",
        "Tigers have striped skin, not just striped fur.",
    ),
    "Leopard": (
        "🐆", MAMMAL + "bigger fast pattern africa jungle meat heavy? trees? night?",
        "Leopards can drag heavy prey up into a tree to keep it safe.",
        "Their spots are called rosettes because they look a bit like roses.",
    ),
    "House cat": (
        "🐈", MAMMAL + "tame fast meat pattern? bigger? shoebox? night? groups? africa?",
        "Cats walk by moving both right legs, then both left legs.",
        "House cats sleep for around 12 to 16 hours a day.",
    ),
    "Dog": (
        "🐕", MAMMAL + "tame fast pups meat bigger? shoebox? groups? africa? usa? southamerica?",
        "Every dog has its own nose print, a bit like a fingerprint.",
        "Dogs sweat through their paws.",
    ),
    "Gray wolf": (
        "🐺", MAMMAL + "bigger fast usa groups meat pups night? africa?",
        "A wolf's howl can carry for miles.",
        "Every pet dog is descended from ancient wolves.",
    ),
    "Red fox": (
        "🦊", MAMMAL + "bigger fast usa africa meat pups? burrow? night?",
        "A fox's bushy tail is called a brush.",
        "Red foxes can hear small animals moving under the snow.",
    ),
    "Raccoon": (
        "🦝", MAMMAL + "bigger usa night meat plants? pattern? fast? groups? water? trees? jungle? southamerica?",
        "Raccoons have such sensitive front paws that they can find food by touch.",
        "Raccoons are good at working out latches and lids.",
    ),
    "Skunk": (
        "🦨", MAMMAL + "usa southamerica pattern night meat bigger? fast? burrow? jungle?",
        "Many skunks stamp their feet as a warning before they spray.",
        "A skunk can hit a target about 10 feet away.",
    ),
    "Badger": (
        "🦡", MAMMAL + "bigger usa burrow night meat pattern africa? fast? groups? pups? jungle?",
        "A badger's burrow is called a sett.",
        "Badgers have long front claws made for digging.",
    ),
    "Sea otter": (
        "🦦", MAMMAL + "bigger ocean water usa meat pups single four? fins? groups? southamerica?",
        "Sea otters have the thickest fur of any animal.",
        "They use rocks to crack open shellfish.",
    ),
    "Brown bear": (
        "🐻", MAMMAL + "heavy bigger fast usa meat plants? tail? burrow? night? water?",
        "Grizzly bears are a kind of brown bear.",
        "A brown bear can smell food from miles away.",
    ),
    "Polar bear": (
        PAW, MAMMAL + "heavy bigger fast usa meat tail? burrow? ocean? water? fins? single?",
        "Under its white fur, a polar bear has black skin.",
        "Its hairs aren't really white. They're see-through.",
    ),
    "Giant panda": (
        "🐼", MAMMAL + "bigger plants heavy? meat? tail? fast? single?",
        "A giant panda can spend more than 10 hours a day eating bamboo.",
        "A newborn panda is about the size of a stick of butter.",
    ),
    "Sea lion": (
        WAVE, MAMMAL + "bigger water usa southamerica fins groups meat pups single ocean? hair? tail? four? "
        "heavy? fast? night?",
        "Sea lions can walk on their flippers. Most seals have to scoot on their bellies.",
        "A sea lion named Ronan learned to bob her head to the beat of music.",
    ),
    "Walrus": (
        WAVE, MAMMAL + "heavy bigger water usa fins groups meat single ocean? hair? tail? four? calves? pups?",
        "Walruses use their tusks to haul themselves out onto the ice.",
        "They feel for clams on the dark sea floor with their whiskers.",
    ),
    # ---- animals with hooves, and other big plant eaters ----
    "African elephant": (
        "🐘", MAMMAL + "heavy bigger fast africa jungle groups plants single calves hair? hooves?",
        "An elephant's tusks are really long front teeth.",
        "African elephants are the heaviest animals on land.",
    ),
    "White rhino": (
        "🦏", MAMMAL + "heavy bigger fast africa horns plants single calves hair? hooves? groups?",
        "White rhinos aren't white. They're gray.",
        "A rhino's horn is made of keratin, the same stuff as your fingernails.",
    ),
    "Hippo": (
        "🦛", MAMMAL + "heavy bigger fast africa water groups plants single calves meat? hair? hooves? night? "
        "jungle?",
        "Hippos don't really swim. They walk or bounce along the river bottom.",
        "A hippo's skin makes a reddish liquid that protects it from the sun.",
    ),
    "Giraffe": (
        "🦒", HERD + "africa calves pattern horns?",
        "A giraffe has the same number of neck bones as you: seven.",
        "A giraffe's tongue is about a foot and a half long.",
    ),
    "Zebra": (
        "🦓", HERD + "africa pattern",
        "Every zebra has its own pattern of stripes.",
        "A group of zebras is called a dazzle.",
    ),
    "Horse": (
        "🐎", HERD + "tame usa?",
        "Horses can sleep standing up.",
        "Horses have some of the biggest eyes of any land animal.",
    ),
    "Donkey": (
        PAW, HERD + "tame africa",
        "A mule has a donkey for a father and a horse for a mother.",
        "A donkey's big ears help it stay cool.",
    ),
    "Cow": (
        "🐄", HERD + "tame calves horns pattern? africa?",
        "A cow's stomach has four parts.",
        "Cows can see almost all the way around without turning their heads.",
    ),
    "Water buffalo": (
        "🐃", HERD + "calves horns tame hair? water? night? jungle?",
        "Water buffalo roll in mud to stay cool and keep bugs away.",
        "In Italy, some mozzarella is made from water buffalo milk.",
    ),
    "Pig": (
        "🐖", MAMMAL + "heavy bigger tame groups hooves hair? meat? plants? fast? africa?",
        "Pigs hardly sweat, so they roll in mud to cool off.",
        "In one study, pigs learned to play a simple computer game with a joystick.",
    ),
    "Wild boar": (
        "🐗", MAMMAL + "bigger fast hooves meat africa jungle groups plants? heavy? night?",
        "Farm pigs are descended from wild boar.",
        "Baby wild boar have stripes that help them hide.",
    ),
    "Sheep": (
        "🐑", HERD + "tame horns heavy? single? africa? usa?",
        "Sheep can remember the faces of other sheep for years.",
        "Most farm sheep have wool that never stops growing.",
    ),
    "Goat": (
        "🐐", HERD + "tame horns heavy? single? africa? usa?",
        "Goats have rectangular pupils, which give them a very wide view.",
        "Some goats in Morocco climb trees to eat the fruit.",
    ),
    "White-tailed deer": (
        "🦌", HERD + "usa southamerica horns meat? heavy? groups? night? pattern? single? jungle?",
        "A startled white-tailed deer lifts its tail like a white flag.",
        "The males grow a new pair of antlers every year.",
    ),
    "Moose": (
        PAW, HERD + "-groups usa calves horns water? single?",
        "Moose are the biggest members of the deer family.",
        "Moose can hold their breath to eat plants underwater.",
    ),
    "Camel": (
        "🐪", HERD + "calves hooves? tame? africa?",
        "A camel's hump stores fat, not water.",
        "Camels can close their nostrils to keep out sand.",
    ),
    "Llama": (
        "🦙", HERD + "southamerica hooves? tame?",
        "Llamas spit when they're annoyed, mostly at each other.",
        "Some farmers keep a llama to guard their sheep.",
    ),
    # ---- apes, pouches and tree climbers ----
    "Gorilla": (
        "🦍", MAMMAL + "-tail bigger fast africa jungle groups plants single four? heavy? meat? trees?",
        "Gorillas build a fresh nest to sleep in every night.",
        "Each gorilla has its own nose print.",
    ),
    "Orangutan": (
        "🦧", MAMMAL + "-tail bigger jungle trees plants single four? heavy? meat?",
        "Its name comes from Malay words that mean \"person of the forest.\"",
        "An orangutan's arms are longer than its legs.",
    ),
    "Chimpanzee": (
        PAW, MAMMAL + "-tail bigger fast africa jungle groups plants meat single four? heavy? trees?",
        "Chimps use sticks as tools to fish for termites.",
        "Chimps laugh when they're tickled.",
    ),
    "Spider monkey": (
        "🐒", MAMMAL + "bigger jungle southamerica trees groups plants single four? meat? fast?",
        "A spider monkey can hang from its tail alone.",
        "Spider monkeys have only tiny thumbs, or none at all.",
    ),
    "Koala": (
        "🐨", MAMMAL + "bigger trees night plants single four? tail? fast?",
        "Koalas sleep for around 20 hours a day.",
        "Koala fingerprints look a lot like human ones.",
    ),
    "Red kangaroo": (
        "🦘", MAMMAL + "bigger groups plants single four? heavy? night? fast?",
        "A newborn kangaroo is about the size of a jelly bean.",
        "When it moves slowly, a kangaroo uses its tail like an extra leg.",
    ),
    "Sloth": (
        "🦥", MAMMAL + "bigger jungle southamerica trees plants single four? tail? meat? night?",
        "Some sloths climb down only about once a week, to poop.",
        "Algae growing in a sloth's fur can turn it greenish.",
    ),
    # ---- small mammals ----
    "House mouse": (
        "🐁", MAMMAL + "shoebox night pups meat? plants? groups? burrow? tame? jungle? africa?",
        "Mice sing to each other in squeaks too high for people to hear.",
        "A mouse can squeeze through a hole the size of a dime.",
    ),
    "Brown rat": (
        "🐀", MAMMAL + "shoebox night pups groups meat burrow plants? tame? jungle?",
        "Rats make tiny high-pitched giggles when they're tickled.",
        "A rat's front teeth never stop growing.",
    ),
    "Hamster": (
        "🐹", MAMMAL + "shoebox tame burrow pups plants tail? meat? groups? night?",
        "Hamsters carry food in stretchy cheek pouches.",
        "A hamster can run for miles on its wheel in one night.",
    ),
    "Rabbit": (
        "🐇", MAMMAL + "tame fast usa plants africa bigger? shoebox? burrow? groups? night? southamerica? "
        "jungle?",
        "When a rabbit is happy, it may leap and twist in the air. That's called a binky.",
        "A rabbit's teeth never stop growing.",
    ),
    "Chipmunk": (
        "🐿️", MAMMAL + "shoebox usa pattern burrow plants meat? fast? pups?",
        "Chipmunks are a kind of squirrel.",
        "They stay underground for most of the winter, waking up now and then to snack.",
    ),
    "Prairie dog": (
        PAW, MAMMAL + "usa groups burrow plants pups meat? fast? shoebox?",
        "Prairie dogs aren't dogs. They're a kind of ground squirrel.",
        "They greet family with what looks like a kiss.",
    ),
    "Beaver": (
        PAW, MAMMAL + "bigger usa water groups plants night burrow? fins?",
        "A beaver's front teeth are orange because there's iron in them.",
        "Beavers slap the water with their tails to warn each other.",
    ),
    "Hedgehog": (
        "🦔", MAMMAL + "shoebox shell africa night meat hair? tail? burrow? tame? pups?",
        "A hedgehog has thousands of spines.",
        "A baby hedgehog is called a hoglet.",
    ),
    "Porcupine": (
        PAW, MAMMAL + "bigger shell usa africa southamerica jungle night plants hair? burrow? trees? single?",
        "Porcupines can't shoot their quills. The quills come loose when something touches them.",
        "A North American porcupine has around 30,000 quills.",
    ),
    "Meerkat": (
        PAW, MAMMAL + "africa groups burrow meat pups fast? shoebox? pattern?",
        "Meerkats take turns standing guard while the others look for food.",
        "The dark patches around their eyes help with the glare of the sun.",
    ),
    "Armadillo": (
        PAW, MAMMAL + "usa southamerica jungle shell burrow meat pups hair? scales? night? fast? bigger? "
        "shoebox? pattern?",
        "Nine-banded armadillos nearly always have four identical babies.",
        "Its name is Spanish for \"little armored one.\"",
    ),
    "Giant anteater": (
        PAW, MAMMAL + "-teeth bigger jungle southamerica meat single pups night? fast?",
        "A giant anteater's tongue is about two feet long.",
        "It can eat tens of thousands of ants and termites in a day.",
    ),
    "Platypus": (
        PAW, MAMMAL + "eggs water burrow meat teeth? venom? shell? night? fins? bigger? shoebox? pups? single? "
        "jungle?",
        "The platypus is one of the few mammals that lay eggs.",
        "It hunts with its eyes shut, using its bill to sense tiny electric signals.",
    ),
    "Bat": (
        "🦇", MAMMAL + "wings fly night groups usa africa southamerica jungle pups single four? tail? bigger? "
        "shoebox? meat? plants? venom? trees?",
        "Bats are the only mammals that can truly fly.",
        "Many bats find their way in the dark by listening for echoes.",
    ),
    # ---- whales and dolphins ----
    "Blue whale": (
        "🐋", MAMMAL + SEA + "-hair -four -teeth heavy bigger fins calves single meat",
        "The blue whale is the biggest animal alive today.",
        "It lives mostly on krill, which are tiny shrimp-like animals, and eats tons of them a day.",
    ),
    "Bottlenose dolphin": (
        "🐬", MAMMAL + SEA + "-hair -four heavy bigger fins calves single groups meat",
        "Each dolphin has its own whistle, a bit like a name.",
        "Dolphins sleep with half of their brain at a time.",
    ),
    "Orca": (
        WAVE, MAMMAL + SEA + "-hair -four heavy bigger fins calves single groups meat pattern?",
        "Orcas are the biggest members of the dolphin family.",
        "Orca families have their own calls, a bit like accents.",
    ),
    # ---- birds ----
    "Chicken": (
        "🐔", BIRD + "-trees tame groups meat plants? fly? fast? bigger? jungle?",
        "Chicks can chirp to their mother from inside the egg.",
        "Chickens are descended from the red junglefowl, a wild bird from Asia.",
    ),
    "Turkey": (
        "🦃", BIRD + "tame groups bigger fast usa meat plants? fly? jungle?",
        "A male turkey's head can change between red, white and blue.",
        "Wild turkeys sleep up in the trees.",
    ),
    "Duck": (
        "🦆", BIRD + "-trees tame groups water usa africa southamerica meat plants? ocean? bigger? jungle?",
        "Ducks can sleep with one eye open and half of their brain awake.",
        "Ducks spread oil on their feathers to keep them waterproof.",
    ),
    "Swan": (
        "🦢", BIRD + "-trees bigger water usa southamerica plants meat? groups? ocean? fast? africa?",
        "Baby swans are called cygnets.",
        "Swan pairs often stay together for life.",
    ),
    "Flamingo": (
        "🦩", BIRD + "-trees bigger water africa southamerica groups meat plants? ocean? night? fast? single? "
        "usa?",
        "Flamingos get their pink color from their food.",
        "Flamingo chicks are gray or white, not pink.",
    ),
    "Peacock": (
        "🦚", BIRD + "bigger meat eggs? plants? fly? fast? groups? tame? pattern? africa? jungle?",
        "Only the males are called peacocks. The females are peahens.",
        "A peacock sheds its long feathers and grows new ones every year.",
    ),
    "Macaw": (
        "🦜", BIRD + "jungle southamerica trees groups plants bigger? meat? tame?",
        "Some macaws gather at riverbanks to eat clay.",
        "Macaw pairs often stay together for life.",
    ),
    "Toucan": (
        LEAF, BIRD + "jungle southamerica trees groups plants meat?",
        "A toucan's giant bill is very light, because the inside is mostly air.",
        "The bill helps the toucan cool down by giving off heat.",
    ),
    "Barn owl": (
        "🦉", BIRD + "usa africa southamerica night meat shoebox? jungle?",
        "Barn owls don't hoot. They screech.",
        "Its heart-shaped face helps steer sounds to its ears.",
    ),
    "Bald eagle": (
        "🦅", BIRD + "usa meat bigger water?",
        "Bald eagles aren't bald. The name comes from an old word for white.",
        "A bald eagle's nest can weigh as much as a small car.",
    ),
    "Emperor penguin": (
        "🐧", BIRD + "-fly -trees bigger fins water groups meat wings? ocean? single?",
        "The father keeps the egg warm on his feet for about two months.",
        "They huddle to keep warm and take turns in the middle.",
    ),
    "Ostrich": (
        LEAF, BIRD + "-fly -trees bigger fast africa groups plants heavy? meat? tame?",
        "Ostriches lay the biggest eggs of any living bird.",
        "An ostrich's eye is bigger than its brain.",
    ),
    "Dove": (
        "🕊️", BIRD + "usa africa southamerica jungle plants groups meat? shoebox? tame?",
        "Doves and pigeons belong to the same bird family.",
        "Doves feed their chicks a kind of milk they make in their throats.",
    ),
    "Hummingbird": (
        LEAF, BIRD + "usa southamerica jungle shoebox meat? plants?",
        "Hummingbirds can fly backward.",
        "The smallest bird in the world is a kind of hummingbird.",
    ),
    # ---- reptiles and frogs ----
    "Nile crocodile": (
        "🐊", REPTILE + "heavy bigger africa water groups? night? burrow? shell? fast? jungle?",
        "Crocodile mothers carry their babies in their mouths.",
        "Crocodiles are more closely related to birds than to lizards.",
    ),
    "Sea turtle": (
        "🐢", REPTILE + SEA + "-teeth bigger shell fins four? scales? heavy? meat? plants?",
        "Sea turtles can't pull their heads into their shells.",
        "Mothers often go back to the beach where they hatched to lay their eggs.",
    ),
    "Giant tortoise": (
        "🐢", REPTILE + "-teeth heavy bigger shell plants meat? scales? groups? burrow? africa? southamerica?",
        "Giant tortoises can live for more than 100 years.",
        "They can go for months without food or water.",
    ),
    "King cobra": (
        "🐍", REPTILE + "-four venom jungle bigger? shoebox? night? water? pattern?",
        "The king cobra is the longest venomous snake in the world.",
        "It builds a nest of leaves for its eggs, which is very rare for a snake.",
    ),
    "Komodo dragon": (
        "🦎", REPTILE + "bigger burrow heavy? venom? fast? jungle?",
        "The Komodo dragon is the biggest lizard in the world.",
        "It smells with its forked tongue.",
    ),
    "Green iguana": (
        "🦎", REPTILE + "jungle southamerica trees plants bigger? meat? shell? venom? burrow? tame? fast?",
        "An iguana can drop its tail to get away, then grow a new one.",
        "It has a \"third eye\" on top of its head that senses light.",
    ),
    "Chameleon": (
        "🦎", REPTILE + "africa jungle trees shoebox? eggs? horns? pattern? shell? tame?",
        "A chameleon can look in two directions at once.",
        "Its tongue can be longer than its body.",
    ),
    "Frog": (
        "🐸", "backbone four eggs meat shoebox africa usa southamerica jungle water? teeth? breathe? "
        "trees? night? burrow? pattern? venom? horns?",
        "Frogs drink through their skin.",
        "Many frogs use their eyeballs to help push food down when they swallow.",
    ),
    # ---- fish ----
    "Great white shark": (
        "🦈", FISH + SEA + "-eggs heavy bigger pups backbone? scales? warm? night?",
        "A great white shark has no bones. Its skeleton is made of cartilage.",
        "It goes through thousands of teeth in its life.",
    ),
    "Clownfish": (
        "🐠", FISH + SEA + "-southamerica shoebox pattern groups usa? teeth? meat? plants? shell? tame?",
        "Clownfish live safely among the stinging arms of sea anemones.",
        "All clownfish hatch as males. Some turn into females later.",
    ),
    "Salmon": (
        "🐟", FISH + "usa ocean? groups? night? tame? bigger? shoebox?",
        "Salmon hatch in rivers, swim out to sea, then come back to breed.",
        "They find their home stream by smell.",
    ),
    "Seahorse": (
        WAVE, FISH + SEA + "-teeth shoebox eggs? scales? shell?",
        "Seahorse fathers carry the babies and give birth to them.",
        "Seahorses hold on to seagrass with their tails so they don't drift away.",
    ),
    "Pufferfish": (
        "🐡", FISH + SEA + "ocean? teeth? scales? shell? venom? bigger? shoebox? pattern? plants? jungle? night?",
        "A pufferfish gulps water to blow itself up like a ball.",
        "Its teeth are joined into a beak that can crack shells.",
    ),
    # ---- other sea animals ----
    "Octopus": (
        "🐙", SEA + "breathe eggs meat many? bigger? shoebox? venom? teeth? fins? night?",
        "An octopus has three hearts and blue blood.",
        "With no bones, it can squeeze through surprisingly small gaps.",
    ),
    "Squid": (
        "🦑", SEA + "breathe eggs meat many? fly? fins? tail? shell? venom? teeth? groups? heavy? bigger? "
        "shoebox? night?",
        "Squid swim by squirting out a jet of water.",
        "A giant squid's eye can be as big as a dinner plate.",
    ),
    "Crab": (
        "🦀", SEA + "many antennae breathe shell meat ocean? plants? eggs? tail? teeth? fins? bigger? "
        "shoebox? burrow? jungle? night?",
        "To grow, a crab has to climb out of its old shell.",
        "Many crabs can grow back a lost claw.",
    ),
    "Lobster": (
        "🦞", SEA + "many antennae breathe shell meat night eggs? tail? teeth? fins? bigger? shoebox? burrow?",
        "Lobsters taste with their legs.",
        "Lobsters pee from their heads.",
    ),
    "Shrimp": (
        "🦐", SEA + "many antennae breathe shoebox ocean? shell? meat? plants? eggs? tail? teeth? fins? "
        "groups? burrow? tame? jungle? night?",
        "Shrimp can dart backward by flicking their tails.",
        "Pistol shrimp snap their claws so fast that it makes a loud bang.",
    ),
    "Starfish": (
        WAVE, SEA + "breathe meat many? eggs? shell? venom? bigger? shoebox? night?",
        "A starfish has no brain and no blood.",
        "Many starfish can grow back a lost arm.",
    ),
    "Jellyfish": (
        WAVE, SEA + "breathe venom meat many? eggs? heavy? bigger? shoebox? groups? night?",
        "Jellyfish were around long before the dinosaurs.",
        "Jellyfish have no brain, no heart and no bones.",
    ),
    # ---- bugs and snails ----
    "Butterfly": (
        "🦋", INSECT + "plants hair? scales? pattern? venom?",
        "Butterflies taste with their feet.",
        "Their wings are covered in tiny scales.",
    ),
    "Honeybee": (
        "🐝", INSECT + "venom pattern groups plants eggs? hair? tame? trees? usa? southamerica?",
        "Honeybees dance to tell each other where the flowers are.",
        "One worker bee makes only about a twelfth of a teaspoon of honey in its life.",
    ),
    "Ant": (
        "🐜", INSECT + "groups fly? wings? eggs? venom? burrow? trees? meat? plants? night?",
        "Ants can carry things many times heavier than they are.",
        "Leafcutter ants grow their own food: a garden of fungus.",
    ),
    "Ladybug": (
        "🐞", INSECT + "pattern meat venom?",
        "One ladybug can eat thousands of aphids in its life.",
        "Scared ladybugs leak a smelly yellow liquid from their legs.",
    ),
    "Cricket": (
        "🦗", INSECT + "fly? wings? meat? plants? burrow? trees? night?",
        "A cricket's ears are on its front legs.",
        "Crickets chirp by rubbing their wings together, not their legs.",
    ),
    "Mosquito": (
        "🦟", INSECT + "meat? plants? night? groups? pattern? venom? water? breathe?",
        "Only female mosquitoes bite.",
        "A mosquito's wings beat hundreds of times a second.",
    ),
    "Dragonfly": (
        LEAF, INSECT + "meat tail? water? breathe?",
        "Dragonflies can hover and even fly backward.",
        "Relatives of dragonflies were flying long before the dinosaurs.",
    ),
    "Tarantula": (
        "🕷️", "many eggs venom meat night shoebox africa usa southamerica jungle hair? burrow? trees? "
        "teeth? shell? tame?",
        "Some tarantulas flick itchy hairs at animals that bother them.",
        "Female tarantulas can live for more than 20 years.",
    ),
    "Scorpion": (
        "🦂", "many tail venom meat night shoebox africa usa southamerica jungle burrow? teeth? shell?",
        "Scorpions glow blue-green under ultraviolet light.",
        "Baby scorpions ride on their mother's back.",
    ),
    "Garden snail": (
        "🐌", "shell eggs plants shoebox africa tail? teeth? horns? antennae? night? pattern? jungle? "
        "usa? southamerica?",
        "A snail has thousands of tiny teeth on its tongue.",
        "Garden snails are male and female at the same time.",
    ),
}


def facts_of(words: str) -> dict[str, bool | None]:
    """Turn "heavy tail? -four" into {question: True, False or None if unsure}. Later words win."""
    facts: dict[str, bool | None] = dict.fromkeys(QUESTIONS, False)
    for word in words.split():
        question = word.strip("-?")
        if question not in QUESTIONS:
            raise ValueError(f"There's no question called {question!r} in QUESTIONS")
        facts[question] = None if word.endswith("?") else not word.startswith("-")
    return facts


FACTS = {name: facts_of(animal[1]) for name, animal in ANIMALS.items()}
