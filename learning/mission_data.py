"""Mission cards, lab inputs and game rounds shared by the views and tutor."""

PLANETS = {
    'Mercury': [3.7, 4879, 57.9, 167, 88, 4223, 'Almost no atmosphere'],
    'Venus': [8.9, 12104, 108.2, 464, 225, 2802, 'Dense carbon dioxide'],
    'Earth': [9.8, 12756, 149.6, 15, 365, 24, 'Mostly nitrogen and oxygen'],
    'Mars': [3.7, 6792, 228, -65, 687, 24.7, 'Thin carbon dioxide'],
    'Jupiter': [23.1, 142984, 778.5, -110, 4331, 9.9, 'Mostly hydrogen and helium'],
    'Saturn': [9.0, 120536, 1432, -140, 10747, 10.7, 'Mostly hydrogen and helium'],
    'Uranus': [8.7, 51118, 2867, -195, 30589, 17.2, 'Hydrogen, helium and methane'],
    'Neptune': [11.0, 49528, 4515, -200, 59800, 16.1, 'Hydrogen, helium and methane'],
}

PLANET_SOURCE = 'https://nssdc.gsfc.nasa.gov/planetary/factsheet/'

MISSIONS = {
    'signals': {
        'subject': 'Science', 'title': 'Read a Planetary Signal', 'badge': 'Signal Analyst',
        'image': 'learning/photos/earth.jpg', 'topic': 'Comparative planetology',
        'summary': 'Use gravity and atmospheric clues to identify unknown worlds.',
        'cards': [
            ['Mass and weight', 'Mass measures how much matter is in an object. Weight is the force of gravity on that mass. Multiply kilograms by local gravity in m/s² to find weight in newtons.'],
            ['Atmosphere and temperature', 'Mercury has almost no atmosphere. Venus has a dense carbon dioxide atmosphere that traps heat, making its surface hotter than Mercury’s average.'],
            ['Read multiple clues', 'Mercury and Mars have similar gravity. Compare atmosphere and the length of a solar day to tell them apart. A solar day measures the time from one noon to the next.'],
        ],
        'lab': 'gravity',
        'checks': [
            ['What stays constant when a lander travels from Earth to Mars?', ['Its mass', 'Its weight', 'Local gravity'], 0, 'The same material is aboard the lander, so mass stays constant.'],
            ['Why use more than one telemetry reading?', ['Gravity is identical on all planets', 'Different planets can share one reading', 'Temperature never varies'], 1, 'Compare several observations to distinguish similar candidates.'],
        ],
        'game': 'decoder',
    },
    'lineup': {
        'subject': 'Science', 'title': 'Map the Solar System', 'badge': 'Orbit Cartographer',
        'image': 'learning/photos/jupiter.jpg', 'topic': 'Planet size, distance, temperature and orbits',
        'summary': 'Compare the planets, then sort them under a time limit.',
        'cards': [
            ['Diameter and distance', 'Diameter measures across a planet. Distance from the Sun describes its orbit. Earth is wider than Mars even though Mars orbits farther out.'],
            ['Orbital period', 'A year is one complete orbit. The outer planets take much longer to complete an orbit than the inner worlds.'],
            ['Temperature', 'Distance influences how much sunlight arrives, while atmosphere and other factors also affect temperature. Venus is hotter than Mercury on average.'],
        ],
        'lab': 'comparison',
        'checks': [
            ['Which measurement tells you how wide a planet is?', ['Diameter', 'Orbital period', 'Distance from the Sun'], 0, 'Diameter is the distance across a body through its centre.'],
            ['What does an orbital period measure?', ['A complete spin', 'A complete trip around the Sun', 'A change of season'], 1, 'A planet completes one year when it completes one orbit.'],
        ],
        'game': 'lineup',
    },
    'rover': {
        'subject': 'Science', 'title': 'Outfit a Spacecraft', 'badge': 'Flight Engineer',
        'image': 'learning/photos/mars.jpg', 'topic': 'Spacecraft design and environmental hazards',
        'summary': 'Match instruments and landing systems to the conditions at each destination.',
        'cards': [
            ['Atmospheric entry', 'A heat shield protects against heating during high-speed atmospheric entry. Thrusters can slow a spacecraft where there is too little atmosphere for a parachute.'],
            ['Power and sunlight', 'Solar arrays convert sunlight to electricity. Available sunlight falls with distance, and dust or long nights can limit charging.'],
            ['Scientific instruments', 'Atmospheric sensors measure gases and pressure. A camera records visible features, and a magnetometer measures magnetic fields.'],
        ],
        'lab': 'equipment',
        'lab_items': [
            ['Heat shield', 'Protects the craft from high-speed atmospheric entry heating.'],
            ['Solar arrays', 'Provide electrical power when sunlight is available.'],
            ['Thrusters', 'Change velocity or provide braking for a powered descent.'],
            ['Atmospheric sensors', 'Measure properties such as pressure and gas composition.'],
            ['Camera', 'Records surface features and helps operators select targets.'],
            ['Magnetometer', 'Measures magnetic fields around a spacecraft.'],
        ],
        'checks': [
            ['What protects a probe during high-speed atmospheric entry?', ['Camera', 'Heat shield', 'Solar array'], 1, 'A heat shield protects the craft against heating as it enters an atmosphere.'],
            ['Which instrument would measure the gas around a lander?', ['Atmospheric sensors', 'Thrusters', 'Camera'], 0, 'Gas composition and pressure are atmospheric measurements.'],
        ],
        'game': 'equipment',
        'rounds': [
            ['Mars entry probe: protect it during high-speed entry and measure gas composition.', ['Heat shield', 'Atmospheric sensors']],
            ['Moon lander: brake without a parachute and recharge in direct sunlight.', ['Thrusters', 'Solar arrays']],
            ['Moon science rover: photograph rocks and measure the local magnetic field.', ['Camera', 'Magnetometer']],
            ['Venus flyby: photograph cloud patterns and measure magnetic fields without entering the atmosphere.', ['Camera', 'Magnetometer']],
        ],
    },
    'english': {
        'subject': 'English', 'title': 'Decode the Flight Log', 'badge': 'Mission Editor',
        'image': 'learning/photos/saturn.jpg', 'topic': 'Paragraph structure and Shakespearean language',
        'summary': 'Build an analytical paragraph and interpret signals written in Early Modern English.',
        'cards': [
            ['Make a claim', 'An analytical paragraph starts with a point that answers the question. Support it with evidence, explain how the evidence supports the claim, then link it to your argument.'],
            ['Translate before analysing', 'In Shakespeare, thou is a subject, thee is an object and thy shows possession. Preserve meaning first, then consider what a choice of words adds.'],
            ['Read the effect', 'A simile explicitly compares two things. Explain what quality the comparison transfers and how that changes the reader’s impression.'],
        ],
        'lab': 'segments',
        'lab_items': [
            ['Point', 'The log presents the landing as dangerous.'],
            ['Evidence', 'The narrator says the cabin “shook like a paper lantern”.'],
            ['Explanation', 'The comparison makes the cabin seem fragile even though it is built of metal.'],
            ['Link', 'This sense of fragility supports the log’s emphasis on risk.'],
        ],
        'checks': [
            ['What should follow evidence in a PEEL paragraph?', ['A new thesis', 'An explanation', 'An unrelated quotation'], 1, 'Explain how the evidence supports the paragraph’s claim.'],
            ['What does “thee” mean in “I thank thee”?', ['You', 'They', 'Your'], 0, 'Thee is the object form of “you”.'],
        ],
        'game': 'choice',
        'rounds': [
            ['Decode “Wherefore dost thou wait?”', ['Why do you wait?', 'Where are you waiting?', 'How long did you wait?'], 0, 'Wherefore means why.'],
            ['Which sentence offers evidence?', ['The pilot seems uneasy.', 'The pilot “gripped the rail until her hands hurt”.', 'The detail makes the danger feel immediate.'], 1, 'The quotation gives readers a detail they can inspect.'],
            ['“Stars scattered like seeds.” Which technique is used?', ['Simile', 'Dramatic irony', 'Soliloquy'], 0, 'Like marks an explicit comparison.'],
            ['Choose the clearest claim for an analytical paragraph.', ['This character has many lines.', 'The log presents courage as acting despite fear.', 'The story is interesting.'], 1, 'A specific claim can be tested against evidence.'],
        ],
    },
    'mathematics': {
        'subject': 'Mathematics', 'title': 'Calculate the Trajectory', 'badge': 'Orbital Mathematician',
        'image': 'assets/milky-way.jpg', 'topic': 'Algebraic expansion and right-triangle geometry',
        'summary': 'Explore the distributive law and calculate measurements for a spacecraft.',
        'cards': [
            ['Distribute', 'Multiply each term inside a bracket by the factor outside it. For instance, 3(x + 4) = 3x + 12.'],
            ['Combine like terms', 'Terms with the same variables and powers can be added. In (x + 2)(x + 3), the terms 2x and 3x combine to give x² + 5x + 6.'],
            ['Measure a right triangle', 'The hypotenuse is opposite the right angle. Its square equals the sum of the squares of the two legs. Tangent compares the opposite leg with the adjacent leg for a chosen acute angle.'],
        ],
        'lab': 'expansion',
        'checks': [
            ['Which expression equals 2(x − 5)?', ['2x − 5', 'x − 10', '2x − 10'], 2, 'Multiply both terms in the bracket by 2.'],
            ['What is the hypotenuse if the legs are 3 m and 4 m?', ['5 m', '7 m', '25 m'], 0, 'Take the square root of 3² + 4².'],
        ],
        'game': 'choice',
        'rounds': [
            ['Expand (x + 2)(x + 5).', ['x² + 10', 'x² + 7x + 10', 'x² + 3x + 10'], 1, 'Distribute both terms and combine 2x and 5x.'],
            ['A right triangle has opposite leg 3 m and adjacent leg 4 m. What is tan θ?', ['3/4', '4/3', '3/5'], 0, 'Tangent is opposite divided by adjacent.'],
            ['Find the hypotenuse with legs 5 m and 12 m.', ['17 m', '13 m', '169 m'], 1, '5² + 12² = 169, so take the square root.'],
            ['Expand −2(x − 3).', ['−2x − 6', '−2x + 6', 'x + 6'], 1, 'Multiplying two negative numbers gives a positive number.'],
        ],
    },
    'django': {
        'subject': 'Django', 'title': 'Route a Ground Station Request', 'badge': 'Ground Systems Developer',
        'image': 'assets/earth-night.jpg', 'topic': 'Django URLs, views, models and templates',
        'summary': 'Trace a web request and match each Django component to its job.',
        'cards': [
            ['URL patterns', 'The URL dispatcher matches the path and calls the associated view. The request method describes what the browser is asking the server to do.'],
            ['Views and models', 'A view coordinates the response. It can ask a model to read saved data, build a template context or redirect to another page.'],
            ['Templates and responses', 'A template renders values into HTML. The browser receives the final HTTP response, including its status code and content.'],
        ],
        'lab': 'segments',
        'lab_items': [
            ['URL', 'The browser requests /science/ and the dispatcher matches science/.'],
            ['View', 'The matching view assembles a list of space photographs.'],
            ['Template', 'The template renders the photographs and their captions into HTML.'],
            ['Response', 'Django returns the HTML with status 200 and the browser displays it.'],
        ],
        'checks': [
            ['Which component matches a path to a view?', ['Model', 'URL dispatcher', 'Template'], 1, 'The dispatcher finds a matching URL pattern.'],
            ['Where is the HTML for a rendered lesson defined?', ['Template', 'Database driver', 'Cookie'], 0, 'Templates define the response markup.'],
        ],
        'game': 'choice',
        'rounds': [
            ['Which component normally defines the structure of saved application data?', ['Model', 'Template', 'URL pattern'], 0, 'A Django model defines fields and relationships.'],
            ['A browser requests a URL with no matching route. Which status describes it?', ['200 OK', '404 Not Found', '302 Found'], 1, 'A missing route normally produces a 404.'],
            ['Which item passes values from the view to a template?', ['Context', 'Migration', 'Selector'], 0, 'A template context supplies named values.'],
            ['What should a view normally return after a successful form POST to avoid resubmission on refresh?', ['Another POST', 'A redirect', 'A migration'], 1, 'The redirect lets the browser finish with a GET.'],
        ],
    },
}

GAME_NAMES = {
    'decoder': 'Mystery Signal Decoder',
    'lineup': 'Cosmic Lineup',
    'equipment': 'Rover Mission Prep',
    'choice': 'Mission Skills Challenge',
}
