"""Curated destination knowledge base used for Featured Destinations and Demo Mode fallback.

Note: All entries explicitly avoid claiming live flight/hotel availability or real-time prices.
Coordinates are real city/landmark coordinates for interactive Folium map rendering.
"""

from __future__ import annotations

FEATURED_DESTINATIONS: list[dict] = [
    {
        "name": "Kyoto, Japan",
        "region": "East Asia",
        "tagline": "Moss gardens, cedar alleys & slow temple mornings",
        "best_season": "Mar–May & Oct–Nov",
        "eco_score": 88,
        "typical_daily_usd": 135,
        "default_interests": ["Culture", "Local Food", "Nature", "Photography"],
        "lat": 35.0116,
        "lon": 135.7681,
        "badge": "Cultural Icon",
        "accent": "#D4A853",
    },
    {
        "name": "Lisbon, Portugal",
        "region": "Southern Europe",
        "tagline": "Sunlit azulejo hills, Atlantic breezes & neighborhood tascas",
        "best_season": "Apr–Jun & Sep–Oct",
        "eco_score": 84,
        "typical_daily_usd": 115,
        "default_interests": ["Local Food", "Architecture", "Nightlife", "History"],
        "lat": 38.7223,
        "lon": -9.1393,
        "badge": "Walkable Gem",
        "accent": "#64B6AC",
    },
    {
        "name": "Ubud & Bali, Indonesia",
        "region": "Southeast Asia",
        "tagline": "Emerald rice terraces, wellness retreats & artisan villages",
        "best_season": "May–Sep",
        "eco_score": 80,
        "typical_daily_usd": 78,
        "default_interests": ["Nature", "Wellness", "Local Food", "Adventure"],
        "lat": -8.5069,
        "lon": 115.2625,
        "badge": "Eco Escape",
        "accent": "#81C784",
    },
    {
        "name": "Jaipur, India",
        "region": "South Asia",
        "tagline": "Pink sandstone palaces, block-print crafts & spice markets",
        "best_season": "Oct–Mar",
        "eco_score": 76,
        "typical_daily_usd": 62,
        "default_interests": ["History", "Culture", "Local Food", "Shopping"],
        "lat": 26.9124,
        "lon": 75.7873,
        "badge": "Value Pick",
        "accent": "#E07A5F",
    },
    {
        "name": "Oaxaca, Mexico",
        "region": "North America",
        "tagline": "Mole traditions, Zapotec ruins & vibrant artisan plazas",
        "best_season": "Oct–Apr",
        "eco_score": 82,
        "typical_daily_usd": 85,
        "default_interests": ["Local Food", "Culture", "History", "Art"],
        "lat": 17.0732,
        "lon": -96.7266,
        "badge": "Culinary Star",
        "accent": "#F2CC8F",
    },
    {
        "name": "Reykjavik, Iceland",
        "region": "Northern Europe",
        "tagline": "Geothermal lagoons, volcanic shores & renewable-powered city life",
        "best_season": "Jun–Aug & Feb–Mar",
        "eco_score": 92,
        "typical_daily_usd": 195,
        "default_interests": ["Nature", "Adventure", "Photography", "Wellness"],
        "lat": 64.1466,
        "lon": -21.9426,
        "badge": "Green Leader",
        "accent": "#7FA6C9",
    },
]

# Authoritative Indian passport/visa reference links (no fabricated approvals or live fee guarantees)
INDIA_VISA_GUIDANCE: dict[str, dict[str, str]] = {
    "japan": {
        "summary": "Indian passport holders typically require a tourist visa or eligible e-Visa prior to travel. Confirm current document requirements and processing times directly with VFS / Embassy of Japan.",
        "official_url": "https://www.in.emb-japan.go.jp/itpr_en/Visa.html",
        "label": "Embassy of Japan in India — Visa Info",
    },
    "portugal": {
        "summary": "Indian passport holders require a Schengen short-stay (Type C) visa before departure. Apply early via the official Portuguese consulate / VFS Global channel.",
        "official_url": "https://vistos.mne.gov.pt/en/",
        "label": "Portugal Ministry of Foreign Affairs — Visas",
    },
    "indonesia": {
        "summary": "Indian passport holders are commonly eligible for Visa on Arrival / e-VOA for short tourist stays. Verify current entry rules, passport validity, and fees on the official Indonesian Immigration portal.",
        "official_url": "https://evisa.imigrasi.go.id/",
        "label": "Official Indonesia e-VOA Portal",
    },
    "iceland": {
        "summary": "Indian passport holders require a Schengen short-stay visa to enter Iceland. Review current requirements and biometric appointments via official channels.",
        "official_url": "https://island.is/en/do-you-need-a-visa",
        "label": "Official Iceland Visa Portal",
    },
    "mexico": {
        "summary": "Indian passport holders typically require a tourist visa unless holding valid qualifying visas/residency (e.g., US, UK, Schengen, Japan). Confirm directly with the Embassy of Mexico.",
        "official_url": "https://embamex.sre.gob.mx/india/index.php/en/",
        "label": "Embassy of Mexico in India",
    },
    "default_international": {
        "summary": "Ensure your Indian passport has at least 6 months validity from return date, carry travel insurance, and check official embassy advisories before booking non-refundable tickets.",
        "official_url": "https://www.mea.gov.in/",
        "label": "Ministry of External Affairs, India",
    },
}


def get_visa_guidance_for_india(destination: str) -> dict[str, str]:
    """Return authoritative official visa-reference guidance for Indian passport holders."""
    dl = (destination or "").lower()
    if any(k in dl for k in ("kyoto", "tokyo", "osaka", "japan")):
        return INDIA_VISA_GUIDANCE["japan"]
    if any(k in dl for k in ("lisbon", "porto", "portugal")):
        return INDIA_VISA_GUIDANCE["portugal"]
    if any(k in dl for k in ("bali", "ubud", "jakarta", "indonesia")):
        return INDIA_VISA_GUIDANCE["indonesia"]
    if any(k in dl for k in ("reykjavik", "iceland")):
        return INDIA_VISA_GUIDANCE["iceland"]
    if any(k in dl for k in ("oaxaca", "mexico")):
        return INDIA_VISA_GUIDANCE["mexico"]
    return INDIA_VISA_GUIDANCE["default_international"]

# Deep curated profiles for rich offline Demo Mode generation & map centering
CURATED_PROFILES: dict[str, dict] = {
    "kyoto": {
        "display": "Kyoto, Japan",
        "center": (35.0116, 135.7681),
        "summary": (
            "Kyoto blends thousand-year-old Zen temples, wooden machiya townhouses, seasonal kaiseki dining, "
            "and serene hillside trails. Exploring early mornings and stepping one neighborhood away from "
            "major corridors reveals a calmer, deeply authentic side of the former imperial capital."
        ),
        "season_note": "Spring (cherry blossoms) and autumn (maple foliage) are peak and pricier; early summer and late winter offer quieter temples and lower crowd pressure.",
        "highlights": [
            "Fushimi Inari Taisha upper mountain trail at sunrise",
            "Higashiyama & Ninenzaka historic lanes",
            "Arashiyama bamboo edge & Okochi Sanso Garden",
            "Nishiki Market & Pontocho Alley evening walk",
            "Philosopher's Path canal walk connecting Ginkaku-ji and Nanzen-ji",
        ],
        "hidden_gems": [
            {"name": "Daitoku-ji Sub-Temples", "why_visit": "Tranquil rock gardens and tatami corridors far quieter than Golden Pavilion.", "best_time": "Morning (09:00)", "crowd_level": "Low"},
            {"name": "Kamo River Delta Stepping Stones", "why_visit": "Beloved local hangout where families and students relax along clear mountain waters.", "best_time": "Late Afternoon", "crowd_level": "Low"},
            {"name": "Ohara Village & Sanzen-in", "why_visit": "Rural cedar valley 45 minutes north by bus with moss gardens and farm-to-table pickles.", "best_time": "Weekday Morning", "crowd_level": "Low"},
        ],
        "neighborhoods": ["Higashiyama", "Nakagyo (Downtown)", "Arashiyama", "Kamigyo", "Fushimi"],
        "advisories": [
            "Respect photography restrictions inside temple halls and private geisha alleys (Gion).",
            "Carry a small coin pouch and refillable bottle; Kyoto has plentiful clean tap water.",
            "IC transit cards (ICOCA/Suica) streamline buses, subway, and JR local trains.",
        ],
        "activities": [
            {"name": "Fushimi Inari Summit Trail", "category": "Culture", "cost_tier": "Free", "estimated_cost_per_person_usd": 0, "duration_hours": 2.5, "best_slot": "Morning", "description": "Climb past thousands of vermilion torii gates to quieter forest shrines above the main loop."},
            {"name": "Nanzen-ji & Philosopher's Path Walk", "category": "Nature", "cost_tier": "Free", "estimated_cost_per_person_usd": 5, "duration_hours": 2.5, "best_slot": "Morning", "description": "Stroll the stone-lined canal beside cherry trees, aqueduct arches, and small craft cafes."},
            {"name": "Matcha Tea Ceremony in a Machiya", "category": "Culture", "cost_tier": "Moderate", "estimated_cost_per_person_usd": 38, "duration_hours": 1.5, "best_slot": "Afternoon", "description": "Hands-on introduction to Uji matcha preparation and seasonal wagashi sweets."},
            {"name": "Nishiki Market Guided Tasting Walk", "category": "Local Food", "cost_tier": "Low", "estimated_cost_per_person_usd": 24, "duration_hours": 2.0, "best_slot": "Afternoon", "description": "Sample Kyoto pickles, yuba tofu skin, roasted sesame treats, and fresh tamagoyaki."},
            {"name": "Kamo River & Pontocho Lantern Stroll", "category": "Nightlife", "cost_tier": "Free", "estimated_cost_per_person_usd": 0, "duration_hours": 1.5, "best_slot": "Evening", "description": "Atmospheric riverside walk overlooking traditional cedar teahouses glowing after dusk."},
            {"name": "Arashiyama Cycle & Tenryu-ji Garden", "category": "Adventure", "cost_tier": "Low", "estimated_cost_per_person_usd": 22, "duration_hours": 3.0, "best_slot": "Morning", "description": "Pedal quiet rice-paddy lanes north of Togetsukyo Bridge toward Saga Toriimoto preserved street."},
            {"name": "Daitoku-ji Zen Garden Complex", "category": "History", "cost_tier": "Low", "estimated_cost_per_person_usd": 12, "duration_hours": 2.0, "best_slot": "Afternoon", "description": "Contemplative dry-landscape gardens linked to historic tea masters."},
            {"name": "Fushimi Sake District Museum", "category": "Local Food", "cost_tier": "Low", "estimated_cost_per_person_usd": 10, "duration_hours": 1.5, "best_slot": "Afternoon", "description": "Canal-side historic breweries drawing famously soft groundwater."},
        ],
        "dining": [
            {"name": "Mumokuteki Cafe", "cuisine": "Plant-forward Japanese", "meal_type": "Lunch", "price_tier": "$$", "estimated_cost_per_person_usd": 16, "signature_dish": "Seasonal miso-glazed tofu bowl", "dietary_note": "Vegan/Vegetarian friendly"},
            {"name": "Omen Kodai-ji", "cuisine": "Kyoto Udon", "meal_type": "Dinner", "price_tier": "$$", "estimated_cost_per_person_usd": 22, "signature_dish": "Chilled hand-cut udon with seasonal vegetables", "dietary_note": "Vegetarian broth available"},
            {"name": "Inoda Coffee (Main Branch)", "cuisine": "Kissaten Cafe", "meal_type": "Breakfast", "price_tier": "$", "estimated_cost_per_person_usd": 11, "signature_dish": "Arabian Pearl coffee & toast set", "dietary_note": "Classic retro Kyoto breakfast"},
            {"name": "Honke Owariya", "cuisine": "Historic Soba", "meal_type": "Lunch", "price_tier": "$$", "estimated_cost_per_person_usd": 19, "signature_dish": "Five-tier Horai soba", "dietary_note": "Ask for mushroom-kelp dashi if vegetarian"},
            {"name": "Pontocho Robata & Izakaya Lane", "cuisine": "Japanese Izakaya", "meal_type": "Dinner", "price_tier": "$$$", "estimated_cost_per_person_usd": 36, "signature_dish": "Grilled Kyoto vegetables & yakitori", "dietary_note": "Mixed options"},
        ],
        "dishes": ["Obanzai home-style plates", "Yudofu (simmered tofu)", "Uji matcha parfait", "Kyo-zuke pickled vegetables", "Saba-zushi"],
        "transit": [
            "Kyoto Subway Karasuma & Tozai lines plus JR Sagano/Nara lines bypass street traffic.",
            "Rent a bicycle in flat central Nakagyo and along the Kamo River bike path.",
            "Use the City Bus + Subway 1-Day Pass on multi-ward sightseeing days.",
        ],
        "walkable_zones": ["Higashiyama to Gion corridor", "Philosopher's Path canal", "Downtown Teramachi–Shinkyogoku arcade", "Kamo Riverbank"],
        "less_crowded": [
            "Swap midday Kinkaku-ji for Daitoku-ji sub-temples.",
            "Replace peak Kiyomizu-dera afternoons with dawn visits or Shoren-in Temple.",
            "Visit Uji or Ohara instead of crowded central bus loops on weekends.",
        ],
        "eco_tips": [
            "Pack a compact cloth bag and reusable cup to cut convenience-store plastic.",
            "Stay in family-run machiya guesthouses or certified green hotels near subway hubs.",
            "Carry your own small trash pouch — public bins are scarce in Japan.",
        ],
        "pins": [
            ("Fushimi Inari Taisha", "Attraction", 34.9671, 135.7727, "Iconic hillside torii trail"),
            ("Kiyomizu & Higashiyama", "Attraction", 34.9949, 135.7850, "Historic wooden slope district"),
            ("Nishiki Market", "Dining", 35.0050, 135.7649, "Kyoto's kitchen arcade"),
            ("Philosopher's Path", "Hidden Gem", 35.0268, 135.7955, "Quiet canal walk"),
            ("Arashiyama Bamboo Edge", "Attraction", 35.0170, 135.6713, "Riverside cedar & garden zone"),
            ("Daitoku-ji Complex", "Hidden Gem", 35.0439, 135.7458, "Low-crowd Zen gardens"),
            ("Kyoto Station Hub", "Transit", 34.9858, 135.7588, "Rail & bus interchange"),
            ("Pontocho Alley", "Dining", 35.0076, 135.7711, "Evening riverside dining lane"),
        ],
    },
    "lisbon": {
        "display": "Lisbon, Portugal",
        "center": (38.7223, -9.1393),
        "summary": (
            "Perched on seven hills overlooking the Tagus River, Lisbon pairs sunlit pastel facades, "
            "historic yellow trams, tiled staircases, and soulful neighborhood tascas. "
            "Ferry rides across the river and hillside miradouros reward slow, low-carbon exploration."
        ),
        "season_note": "Spring and early autumn bring mild temperatures and golden evenings without peak summer heat.",
        "highlights": [
            "Alfama labyrinth lanes & Miradouro de Santa Luzia",
            "Belém riverfront promenade & Jerónimos Cloisters",
            "LX Factory creative market & Alcântara street art",
            "Príncipe Real botanical garden & sunset terraces",
            "Ferry crossing to Cacilhas for skyline views",
        ],
        "hidden_gems": [
            {"name": "Jardim da Estrela & Basilica Dome", "why_visit": "Lush neighborhood park loved by locals for morning espresso.", "best_time": "Morning", "crowd_level": "Low"},
            {"name": "Cacilhas Riverfront (via ferry)", "why_visit": "10-minute public ferry reveals panoramic views of Lisbon and fresh seafood grills.", "best_time": "Sunset", "crowd_level": "Low"},
            {"name": "National Tile Museum (Azulejo)", "why_visit": "Stunning 16th-century convent housing panoramic ceramic murals.", "best_time": "Early Afternoon", "crowd_level": "Low"},
        ],
        "neighborhoods": ["Alfama", "Baixa / Chiado", "Príncipe Real", "Belém", "Graça"],
        "advisories": [
            "Bring supportive walking shoes — cobblestone sidewalks (calçada) can be slick when damp.",
            "Skip overcrowded Tram 28 at peak midday; walk downhill from Graça or ride early.",
            "Keep valuables secure in busy transit lines and viewpoints.",
        ],
        "activities": [
            {"name": "Alfama & Graça Viewpoint Walk", "category": "Culture", "cost_tier": "Free", "estimated_cost_per_person_usd": 0, "duration_hours": 2.5, "best_slot": "Morning", "description": "Wander tiled alleys from Portas do Sol down to the waterfront."},
            {"name": "National Tile Museum (Azulejo)", "category": "History", "cost_tier": "Low", "estimated_cost_per_person_usd": 10, "duration_hours": 2.0, "best_slot": "Afternoon", "description": "Explore centuries of Portuguese ceramic art inside Madre de Deus Convent."},
            {"name": "Belém Riverfront & Jerónimos Exterior", "category": "Architecture", "cost_tier": "Low", "estimated_cost_per_person_usd": 18, "duration_hours": 3.0, "best_slot": "Morning", "description": "Maritime heritage walk with warm custard tarts at a century-old bakery."},
            {"name": "Tagus Ferry to Cacilhas & Riverside Walk", "category": "Nature", "cost_tier": "Low", "estimated_cost_per_person_usd": 6, "duration_hours": 2.0, "best_slot": "Evening", "description": "Low-carbon boat ride with unobstructed golden-hour views back toward Lisbon."},
            {"name": "LX Factory & Independent Bookshops", "category": "Art", "cost_tier": "Free", "estimated_cost_per_person_usd": 0, "duration_hours": 2.0, "best_slot": "Afternoon", "description": "Adaptive-reuse textile complex filled with murals, designers, and cafes."},
            {"name": "Sintra Train Day Trip (Palaces & Forest)", "category": "Adventure", "cost_tier": "Moderate", "estimated_cost_per_person_usd": 32, "duration_hours": 5.0, "best_slot": "Morning", "description": "40-minute electric commuter rail from Rossio Station into misty pine hills."},
            {"name": "Intimate Fado Listening Session", "category": "Culture", "cost_tier": "Moderate", "estimated_cost_per_person_usd": 28, "duration_hours": 1.5, "best_slot": "Evening", "description": "Authentic acoustic guitar and vocal performance in a small Mouraria venue."},
        ],
        "dining": [
            {"name": "Pastéis de Belém / Manteigaria", "cuisine": "Portuguese Bakery", "meal_type": "Breakfast", "price_tier": "$", "estimated_cost_per_person_usd": 7, "signature_dish": "Warm pastel de nata & bica espresso", "dietary_note": "Vegetarian"},
            {"name": "Mercado da Ribeira (Outer Stalls)", "cuisine": "Market & Petiscos", "meal_type": "Lunch", "price_tier": "$$", "estimated_cost_per_person_usd": 18, "signature_dish": "Seasonal tomato salad & grilled dishes", "dietary_note": "Many options"},
            {"name": "Prado Mercearia", "cuisine": "Farm-to-Table", "meal_type": "Dinner", "price_tier": "$$$", "estimated_cost_per_person_usd": 34, "signature_dish": "Portuguese seasonal small plates", "dietary_note": "Strong vegetarian choices"},
            {"name": "Ao 26 Vegan Food Project", "cuisine": "Plant-Based Portuguese", "meal_type": "Dinner", "price_tier": "$$", "estimated_cost_per_person_usd": 20, "signature_dish": "Mushroom bifana & walnut cheesecake", "dietary_note": "100% Vegan"},
            {"name": "Neighborhood Tasca in Graça", "cuisine": "Traditional Tasca", "meal_type": "Lunch", "price_tier": "$", "estimated_cost_per_person_usd": 13, "signature_dish": "Caldo verde soup & daily prato do dia", "dietary_note": "Budget friendly"},
        ],
        "dishes": ["Pastel de nata", "Caldo verde soup", "Grilled sardines (seasonal)", "Pica-pau / mushroom petiscos", "Bifana"],
        "transit": [
            "Reloadable Navegante card covers metro, trams, buses, ferries, and Sintra trains.",
            "Public elevators (Elevador da Glória/Bica) and downhill walks minimize hill strain.",
            "Electric regional rail connects Lisbon directly to Sintra and Cascais.",
        ],
        "walkable_zones": ["Baixa to Chiado", "Alfama slope", "Príncipe Real garden quarter", "Belém river esplanade"],
        "less_crowded": [
            "Visit Cabo da Roca or Cascais coastal trail by train instead of tour buses.",
            "Swap crowded Time Out Market tables for independent Graça and Mouraria tascas.",
            "See tile murals at the Azulejo Museum instead of long central queues.",
        ],
        "eco_tips": [
            "Stay in renovated historic apartments with solar/heat-pump amenities near metro stops.",
            "Choose local Portuguese wines and seasonal produce at neighborhood mercados.",
            "Carry a reusable bottle for Lisbon's historic public drinking fountains.",
        ],
        "pins": [
            ("Alfama & Santa Luzia", "Attraction", 38.7117, -9.1303, "Sunlit viewpoint & medieval alleys"),
            ("Belém Waterfront", "Attraction", 38.6979, -9.2067, "Cloisters & river promenade"),
            ("LX Factory", "Attraction", 38.7037, -9.1788, "Creative arts & dining district"),
            ("National Tile Museum", "Hidden Gem", 38.7249, -9.1135, "Historic convent & ceramics"),
            ("Cacilhas Ferry Pier", "Hidden Gem", 38.6858, -9.1483, "Panoramic Tagus views"),
            ("Príncipe Real", "Dining", 38.7161, -9.1492, "Cafes, trees & local boutiques"),
            ("Rossio Rail Station", "Transit", 38.7145, -9.1407, "Electric rail link to Sintra"),
        ],
    },
    "jaipur": {
        "display": "Jaipur, India",
        "center": (26.9124, 75.7873),
        "summary": (
            "Rajasthan's Pink City dazzles with sandstone ramparts, geometric astronomical observatories, "
            "block-print workshops, and bustling bazaars. Pairing iconic forts early in the morning with "
            "artisan neighborhoods creates a vibrant, budget-friendly cultural journey."
        ),
        "season_note": "October to March offers crisp sunny days ideal for hilltop forts; summer afternoons (Apr–Jun) are hot.",
        "highlights": [
            "Amber Fort courtyard & Panna Meena ka Kund stepwell",
            "Hawa Mahal sunrise facade & Jantar Mantar",
            "Old City heritage bazaar walking loop",
            "Nahargarh Fort sunset overlook",
            "Sanganer hand-block printing & blue pottery studios",
        ],
        "hidden_gems": [
            {"name": "Panna Meena ka Kund", "why_visit": "Symmetrical 16th-century stepwell tucked quietly below Amber Fort.", "best_time": "Morning (08:00)", "crowd_level": "Low"},
            {"name": "Galtaji (Monkey Temple Valley)", "why_visit": "Sacred canyon pools tucked into the Aravalli hills east of the walled city.", "best_time": "Late Afternoon", "crowd_level": "Moderate"},
            {"name": "Anokhi Museum of Hand Printing", "why_visit": "Restored haveli showcasing sustainable natural-dye textile heritage.", "best_time": "Midday", "crowd_level": "Low"},
        ],
        "neighborhoods": ["Pink City (Walled City)", "C-Scheme", "Bani Park", "Amer", "Sanganer"],
        "advisories": [
            "Use the Jaipur Metro and prepaid/app-based e-rickshaws for transparent fares.",
            "Dress modestly at temples and carry sun protection and electrolytes.",
            "Agree on rickshaw fares upfront or use metered/app rides.",
        ],
        "activities": [
            {"name": "Amber Fort & Stepwell Morning", "category": "History", "cost_tier": "Low", "estimated_cost_per_person_usd": 8, "duration_hours": 3.0, "best_slot": "Morning", "description": "Explore mirror-mosaic halls and descend to the geometric Panna Meena stepwell."},
            {"name": "Old City Heritage Bazaar Walk", "category": "Culture", "cost_tier": "Free", "estimated_cost_per_person_usd": 0, "duration_hours": 2.5, "best_slot": "Afternoon", "description": "Stroll Johari and Bapu Bazaars admiring brassware, bangles, and textiles."},
            {"name": "Jantar Mantar & City Palace Courtyard", "category": "History", "cost_tier": "Low", "estimated_cost_per_person_usd": 12, "duration_hours": 2.5, "best_slot": "Morning", "description": "UNESCO masonry astronomical instruments and royal Rajasthani architecture."},
            {"name": "Block-Print Textile Workshop", "category": "Art", "cost_tier": "Low", "estimated_cost_per_person_usd": 16, "duration_hours": 2.0, "best_slot": "Afternoon", "description": "Learn natural indigo and turmeric woodblock printing directly from local artisans."},
            {"name": "Nahargarh Ridge Sunset", "category": "Nature", "cost_tier": "Low", "estimated_cost_per_person_usd": 5, "duration_hours": 2.0, "best_slot": "Evening", "description": "Golden-hour sweep over the entire illuminated Pink City basin."},
        ],
        "dining": [
            {"name": "Laxmi Mishtan Bhandar (LMB)", "cuisine": "Rajasthani Vegetarian", "meal_type": "Lunch", "price_tier": "$", "estimated_cost_per_person_usd": 9, "signature_dish": "Paneer ghewar & dal baati churma", "dietary_note": "100% Vegetarian"},
            {"name": "Tapri Central", "cuisine": "Modern Indian Cafe", "meal_type": "Breakfast", "price_tier": "$", "estimated_cost_per_person_usd": 6, "signature_dish": "Masala chai flights & poha", "dietary_note": "Vegetarian friendly"},
            {"name": "Anokhi Cafe", "cuisine": "Organic Farm-to-Table", "meal_type": "Lunch", "price_tier": "$$", "estimated_cost_per_person_usd": 12, "signature_dish": "Seasonal salads & fresh pita platters", "dietary_note": "Organic local produce"},
            {"name": "Rawat Mishtan Bhandar", "cuisine": "Street Classics", "meal_type": "Breakfast", "price_tier": "$", "estimated_cost_per_person_usd": 4, "signature_dish": "Pyaaz kachori", "dietary_note": "Iconic local snack"},
        ],
        "dishes": ["Dal baati churma", "Pyaaz kachori", "Ghewar", "Gatte ki sabzi", "Masala chai in kulhad cups"],
        "transit": [
            "Jaipur Metro links key western/central corridors cleanly.",
            "Shared e-rickshaws are low-emission and ideal for walled-city lanes.",
            "Regional trains connect Jaipur to Delhi and Ajmer efficiently.",
        ],
        "walkable_zones": ["Hawa Mahal to City Palace spine", "Johari Bazaar lanes", "C-Scheme cafe district"],
        "less_crowded": [
            "Choose Panna Meena stepwell and Anokhi Museum over midday main palace crowds.",
            "Enjoy sunset from Jaigarh or Nahargarh trail rather than congested city rooftops.",
        ],
        "eco_tips": [
            "Buy directly from artisan cooperatives rather than commission shops.",
            "Use clay kulhad cups and refill filtered water bottles at heritage havelis.",
            "Choose family-run heritage guesthouses conserving rainwater.",
        ],
        "pins": [
            ("Amber Fort", "Attraction", 26.9855, 75.8513, "Hilltop sandstone fortress"),
            ("Panna Meena Stepwell", "Hidden Gem", 26.9866, 75.8505, "Geometric historic stepwell"),
            ("Hawa Mahal", "Attraction", 26.9239, 75.8267, "Palace of Winds facade"),
            ("Jantar Mantar", "Attraction", 26.9248, 75.8246, "UNESCO astronomical park"),
            ("Nahargarh Fort", "Attraction", 26.9373, 75.8155, "Panoramic Aravalli ridge"),
            ("C-Scheme Dining Hub", "Dining", 26.9070, 75.7980, "Cafes & farm-to-table eateries"),
            ("Badi Chaupar Metro", "Transit", 26.9219, 75.8265, "Central Pink City metro station"),
        ],
    },
    "bali": {
        "display": "Ubud & Bali, Indonesia",
        "center": (-8.5069, 115.2625),
        "summary": (
            "Bali's cultural heart around Ubud blends jungle river valleys, community-run subak rice terraces, "
            "balinese dance courtyards, and farm-to-table warungs. Stepping into quieter northern ridges "
            "supports local ecosystems and avoids traffic bottlenecks."
        ),
        "season_note": "Dry season (May–Sep) is ideal for trekking and cycling; shoulder months (Apr, Oct) offer lush green terraces and fewer visitors.",
        "highlights": [
            "Campuhan Ridge Walk at first light",
            "Jatiluwih UNESCO rice terraces (quieter alternative)",
            "Tirta Empul water temple cultural visit",
            "Balinese home-style cooking class",
            "Sidemen Valley artisan weaving lanes",
        ],
        "hidden_gems": [
            {"name": "Jatiluwih Rice Terraces", "why_visit": "Expansive UNESCO subak irrigation landscape with far fewer crowds than Tegalalang.", "best_time": "Morning", "crowd_level": "Low"},
            {"name": "Sidemen Valley", "why_visit": "Peaceful eastern foothills framed by Mount Agung and family weaving looms.", "best_time": "Full Day", "crowd_level": "Low"},
            {"name": "Sweet Orange Walk Trail", "why_visit": "Gentle rice-field footpath right behind central Ubud with fresh juice stalls.", "best_time": "Late Afternoon", "crowd_level": "Low"},
        ],
        "neighborhoods": ["Penestanan", "Sayan Ridge", "Central Ubud", "Sidemen", "Sanur"],
        "advisories": [
            "Wear a sarong and sash when entering sacred temple courtyards.",
            "Choose reef-safe sunscreen and avoid single-use plastic water bottles.",
            "Cluster sightseeing by valley to cut down on Bali road congestion.",
        ],
        "activities": [
            {"name": "Campuhan Ridge Sunrise Walk", "category": "Nature", "cost_tier": "Free", "estimated_cost_per_person_usd": 0, "duration_hours": 1.5, "best_slot": "Morning", "description": "Easy paved ridge trail above twin jungle rivers in cool morning air."},
            {"name": "Balinese Organic Cooking Class", "category": "Local Food", "cost_tier": "Moderate", "estimated_cost_per_person_usd": 32, "duration_hours": 3.5, "best_slot": "Morning", "description": "Visit a morning market and cook spice pastes from garden-grown ingredients."},
            {"name": "Jatiluwih Terrace Bike & Hike", "category": "Adventure", "cost_tier": "Low", "estimated_cost_per_person_usd": 18, "duration_hours": 3.0, "best_slot": "Morning", "description": "Scenic loop through traditional cooperative irrigation canals."},
            {"name": "Traditional Legong Dance Courtyard", "category": "Culture", "cost_tier": "Low", "estimated_cost_per_person_usd": 8, "duration_hours": 1.5, "best_slot": "Evening", "description": "Live gamelan orchestra and storytelling dance at Ubud Palace."},
            {"name": "Natural Dye Batik Workshop", "category": "Art", "cost_tier": "Low", "estimated_cost_per_person_usd": 20, "duration_hours": 2.5, "best_slot": "Afternoon", "description": "Hands-on textile craft led by local artists in Penestanan."},
        ],
        "dining": [
            {"name": "Sun Sun Warung", "cuisine": "Balinese Home-Style", "meal_type": "Lunch", "price_tier": "$", "estimated_cost_per_person_usd": 7, "signature_dish": "Nasi campur & tempeh manis", "dietary_note": "Strong vegan/veg options"},
            {"name": "Moksa Plant-Based Permaculture", "cuisine": "Farm-to-Table Vegan", "meal_type": "Dinner", "price_tier": "$$", "estimated_cost_per_person_usd": 15, "signature_dish": "Jackfruit rendang & garden bowls", "dietary_note": "100% Vegan"},
            {"name": "Local Morning Market Warung", "cuisine": "Street Classics", "meal_type": "Breakfast", "price_tier": "$", "estimated_cost_per_person_usd": 4, "signature_dish": "Bubur injin black rice pudding & Bali coffee", "dietary_note": "Vegetarian"},
        ],
        "dishes": ["Nasi campur", "Gado-gado", "Tempeh manis", "Bubur injin", "Lawar (veg/meat varieties)"],
        "transit": [
            "Stay in walkable Penestanan or central Ubud and rent e-bikes for short hops.",
            "Pool shared transfers between valleys to cut fuel use and congestion.",
        ],
        "walkable_zones": ["Campuhan Ridge", "Sweet Orange Walk", "Penestanan art lanes", "Jl. Goutama pedestrian cafe street"],
        "less_crowded": [
            "Swap congested Tegalalang midday visits for Jatiluwih or Sidemen Valley.",
            "Explore Sanur's coastal sunrise path instead of peak south-coast traffic zones.",
        ],
        "eco_tips": [
            "Bring a filtered water bottle — most eco-lodges offer free refill stations.",
            "Book community-owned homestays supporting the local subak farmers' collective.",
            "Respect temple dress norms and never touch ceremonial offerings on walkways.",
        ],
        "pins": [
            ("Campuhan Ridge Walk", "Attraction", -8.5041, 115.2547, "Scenic morning ridge trail"),
            ("Ubud Palace Courtyard", "Attraction", -8.5069, 115.2625, "Cultural heart & evening dance"),
            ("Sweet Orange Walk", "Hidden Gem", -8.5008, 115.2611, "Quiet rice-field lane"),
            ("Jatiluwih Terraces", "Hidden Gem", -8.3688, 115.1319, "UNESCO subak valley"),
            ("Penestanan Art Village", "Dining", -8.5029, 115.2499, "Walkable eco-cafes & studios"),
            ("Tirta Empul", "Attraction", -8.4157, 115.3154, "Historic mountain spring temple"),
        ],
    },
}


def find_curated_profile(destination: str) -> dict | None:
    """Match a user destination string to a rich curated profile if available."""
    dest_l = destination.lower()
    for key, profile in CURATED_PROFILES.items():
        if key in dest_l or profile["display"].lower() in dest_l:
            return profile
    if "ubud" in dest_l or "indonesia" in dest_l:
        return CURATED_PROFILES["bali"]
    if "portugal" in dest_l:
        return CURATED_PROFILES["lisbon"]
    if "japan" in dest_l:
        return CURATED_PROFILES["kyoto"]
    if "india" in dest_l or "rajasthan" in dest_l:
        return CURATED_PROFILES["jaipur"]
    return None


def get_featured_destination_coords(destination: str) -> tuple[float, float]:
    """Return representative coordinates for mapping."""
    profile = find_curated_profile(destination)
    if profile:
        return profile["center"]

    dest_l = destination.lower()
    for item in FEATURED_DESTINATIONS:
        token = item["name"].split(",")[0].lower()
        if token in dest_l:
            return (item["lat"], item["lon"])

    extra = {
        "paris": (48.8566, 2.3522),
        "london": (51.5072, -0.1276),
        "tokyo": (35.6762, 139.6503),
        "rome": (41.9028, 12.4964),
        "barcelona": (41.3874, 2.1686),
        "amsterdam": (52.3676, 4.9041),
        "prague": (50.0755, 14.4378),
        "bangkok": (13.7563, 100.5018),
        "singapore": (1.3521, 103.8198),
        "new york": (40.7128, -74.0060),
        "san francisco": (37.7749, -122.4194),
        "seoul": (37.5665, 126.9780),
        "sydney": (-33.8688, 151.2093),
        "cape town": (-33.9249, 18.4241),
        "marrakech": (31.6295, -7.9811),
        "florence": (43.7696, 11.2558),
        "goa": (15.2993, 74.1240),
        "kerala": (9.9312, 76.2673),
        "hanoi": (21.0278, 105.8342),
    }
    for key, coords in extra.items():
        if key in dest_l:
            return coords
    return (20.0, 0.0)
