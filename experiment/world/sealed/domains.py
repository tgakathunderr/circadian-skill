"""Subject-matter domains. TRAIN and TEST never overlap."""

PEOPLE = ["Ada", "Bram", "Cleo", "Dev", "Esme", "Finn", "Gia", "Hugo", "Iris", "Jun",
          "Kai", "Lena", "Milo", "Nora", "Omar", "Pia", "Quin", "Rosa", "Sami", "Tove"]


def _d(label, rec, key, num, pnum, who, names, titles):
    return {"label": label, "rec": rec, "key": key, "num": num, "pnum": pnum,
            "who": who, "names": names, "titles": titles}


TRAIN = {
    "bakery": _d("bakery", "bakery orders", "product", "loaves", "orders", "customer",
                 ["rye", "sourdough", "brioche", "baguette", "focaccia", "ciabatta", "challah",
                  "bagel", "croissant", "pretzel", "muffin", "scone", "pita", "naan"],
                 ["proofing", "baking", "delivery", "cleaning", "decorating", "tasting",
                  "stocktake", "prep", "cooling", "packing"]),
    "library": _d("library", "loan records", "book", "copies", "loans", "reader",
                  ["Dune", "Emma", "Ulysses", "Beloved", "Hamlet", "Walden", "Rebecca",
                   "Persuasion", "Middlemarch", "Ivanhoe", "Candide", "Kindred", "Matilda", "Lolly"],
                  ["storytime", "shelving", "cataloguing", "book club", "repair", "author talk",
                   "reading hour", "stocktake", "tutoring", "archive visit"]),
    "gym": _d("gym", "class bookings", "session", "spots", "visits", "member",
              ["yoga", "pilates", "spin", "boxing", "rowing", "zumba", "crossfit", "barre",
               "kettlebell", "stretch", "hiit", "aqua", "climbing", "judo"],
              ["open gym", "coaching", "assessment", "cleaning", "induction", "bootcamp",
               "mobility", "sparring", "swim drills", "cooldown"]),
    "garden": _d("garden", "planting logs", "plant", "seedlings", "plots", "volunteer",
                 ["tomato", "basil", "kale", "fennel", "leek", "pepper", "squash", "bean",
                  "pea", "carrot", "onion", "chard", "thyme", "sage"],
                 ["watering", "weeding", "pruning", "harvest", "mulching", "composting",
                  "seed swap", "tool repair", "planting", "tour"]),
    "garage": _d("garage", "repair tickets", "part", "hours", "jobs", "driver",
                 ["brake", "clutch", "alternator", "radiator", "battery", "starter", "muffler",
                  "gasket", "piston", "rotor", "axle", "filter", "belt", "sensor"],
                 ["oil change", "inspection", "tyre swap", "diagnostics", "alignment", "detailing",
                  "test drive", "parts run", "welding", "pickup"]),
    "clinic": _d("clinic", "appointment records", "service", "minutes", "visits", "patient",
                 ["checkup", "xray", "vaccine", "bloodwork", "dental", "physio", "eyetest",
                  "hearing", "allergy", "ecg", "dressing", "scan", "counsel", "followup"],
                 ["triage", "rounds", "consult", "lab run", "handover", "training",
                  "sterilising", "records", "outreach", "review"]),
}

TEST = {
    "harbor": _d("harbor", "cargo manifests", "cargo", "tons", "shipments", "captain",
                 ["copper", "timber", "grain", "coal", "cement", "steel", "cotton", "coffee",
                  "sugar", "rubber", "salt", "wool", "tea", "rice"],
                 ["docking", "unloading", "inspection", "refuel", "pilotage", "customs",
                  "crane check", "berth swap", "loading", "survey"]),
    "museum": _d("museum", "exhibit records", "exhibit", "visitors", "tours", "guide",
                 ["mosaics", "fossils", "armor", "tapestry", "ceramics", "coins", "masks",
                  "scrolls", "clocks", "maps", "quilts", "lanterns", "compasses", "tiles"],
                 ["guided tour", "restoration", "lecture", "school visit", "night opening",
                  "cataloguing", "lighting check", "gala", "workshop", "loan intake"]),
    "school": _d("school", "class rosters", "subject", "students", "credits", "pupil",
                 ["algebra", "biology", "chemistry", "history", "geography", "physics", "latin",
                  "drama", "music", "art", "economics", "poetry", "chess", "robotics"],
                 ["assembly", "exam", "lab session", "field trip", "rehearsal", "detention",
                  "parent meeting", "sports day", "study hall", "fire drill"]),
}
