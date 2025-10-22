# backend/utils/dictionary_mapping.py

# ------------------ Expanded Allergen Dictionary (Comprehensive) ------------------ #
ALLERGEN_DICT = {
    "milk": ["milk", "casein", "whey", "butter", "cheese", "cream", "ghee", "yogurt", "lactose",
             "condensed milk", "evaporated milk", "milk powder", "kefir", "buttermilk"],
    "egg": ["egg", "albumin", "egg white", "egg yolk", "ovalbumin", "mayonnaise", "meringue", "custard"],
    "peanut": ["peanut", "groundnut", "arachis", "peanut butter", "boiled peanut", "peanut oil"],
    "tree nut": ["almond", "cashew", "walnut", "hazelnut", "pecan", "brazil nut", "macadamia", "pine nut",
                 "pistachio", "nut meal", "nut oil"],
    "soy": ["soy", "soya", "soybean", "tofu", "soy protein", "edamame", "soy lecithin", "miso", "tempeh"],
    "wheat": ["wheat", "gluten", "flour", "semolina", "spelt", "durum", "farro", "bulgur", "bran", "wheat germ",
              "crackers", "bread", "pasta", "noodles", "couscous"],
    "fish": ["fish", "salmon", "tuna", "cod", "haddock", "mackerel", "anchovy", "sardine", "trout", "fish oil",
             "caviar"],
    "shellfish": ["shrimp", "prawn", "crab", "lobster", "crayfish", "scallop", "mollusk", "clam", "oyster", "mussel",
                  "octopus", "squid", "cockle"],
    "sesame": ["sesame", "tahini", "sesame seeds", "sesame oil", "hulled sesame", "unhulled sesame"],
    "mustard": ["mustard", "mustard seeds", "mustard powder", "mustard oil", "yellow mustard", "brown mustard"],
    "sulfite": ["sulfite", "sulfur dioxide", "sodium bisulfite", "potassium metabisulfite", "sodium sulfite",
                "sodium metabisulfite", "potassium bisulfite"],
    "celery": ["celery", "celeriac", "celery seed", "celery salt", "celery root"],
    "mollusk": ["clam", "oyster", "mussel", "scallop", "octopus", "squid", "cuttlefish"],
    "gluten": ["wheat", "barley", "rye", "malt", "triticale", "brewer's yeast", "seitan", "farina"],
    "corn": ["corn", "maize", "corn syrup", "corn starch", "corn flour", "corn oil", "high fructose corn syrup"],
    "coffee": ["coffee", "caffeine", "espresso", "coffee bean", "instant coffee"],
    "chocolate": ["chocolate", "cocoa", "cocoa butter", "dark chocolate", "milk chocolate", "white chocolate"],
    "spices": ["cinnamon", "nutmeg", "clove", "turmeric", "ginger", "paprika", "cayenne", "black pepper", "vanilla"],
    "yeast": ["yeast", "baker's yeast", "brewer's yeast"],
    "sesame_nuts": ["sesame", "tahini", "sesame seeds", "sesame oil"],
    "legumes": ["lentils", "chickpeas", "beans", "peas", "soybeans", "fava beans", "kidney beans", "black beans"],
    "citrus": ["orange", "lemon", "lime", "grapefruit", "tangerine", "citron", "clementine"],
}

# ------------------ Synonyms Mapping ------------------ #
SYNONYMS_DICT = {
    "milk": ["casein", "whey", "butter", "cheese", "cream", "ghee", "yogurt", "lactose",
             "condensed milk", "evaporated milk", "milk powder", "kefir", "buttermilk"],
    "egg": ["albumin", "egg white", "egg yolk", "ovalbumin", "mayonnaise", "meringue", "custard"],
    "peanut": ["groundnut", "arachis", "peanut butter", "boiled peanut", "peanut oil"],
    "tree nut": ["almond", "cashew", "walnut", "hazelnut", "pecan", "brazil nut", "macadamia", "pine nut",
                 "pistachio", "nut meal", "nut oil"],
    "soy": ["soya", "soybean", "tofu", "soy protein", "edamame", "soy lecithin", "miso", "tempeh"],
    "wheat": ["gluten", "flour", "semolina", "spelt", "durum", "farro", "bulgur", "bran", "wheat germ",
              "crackers", "bread", "pasta", "noodles", "couscous"],
    "fish": ["salmon", "tuna", "cod", "haddock", "mackerel", "anchovy", "sardine", "trout", "fish oil",
             "caviar"],
    "shellfish": ["shrimp", "prawn", "crab", "lobster", "crayfish", "scallop", "mollusk", "clam", "oyster", "mussel",
                  "octopus", "squid", "cockle"],
    "sesame": ["tahini", "sesame seeds", "sesame oil", "hulled sesame", "unhulled sesame"],
    "mustard": ["mustard seeds", "mustard powder", "mustard oil", "yellow mustard", "brown mustard"],
    "sulfite": ["sulfur dioxide", "sodium bisulfite", "potassium metabisulfite", "sodium sulfite",
                "sodium metabisulfite", "potassium bisulfite"],
    "celery": ["celeriac", "celery seed", "celery salt", "celery root"],
    "mollusk": ["clam", "oyster", "mussel", "scallop", "octopus", "squid", "cuttlefish"],
    "gluten": ["wheat", "barley", "rye", "malt", "triticale", "brewer's yeast", "seitan", "farina"],
    "corn": ["maize", "corn syrup", "corn starch", "corn flour", "corn oil", "high fructose corn syrup"],
    "coffee": ["caffeine", "espresso", "coffee bean", "instant coffee"],
    "chocolate": ["cocoa", "cocoa butter", "dark chocolate", "milk chocolate", "white chocolate"],
    "spices": ["cinnamon", "nutmeg", "clove", "turmeric", "ginger", "paprika", "cayenne", "black pepper", "vanilla"],
    "yeast": ["baker's yeast", "brewer's yeast"],
    "legumes": ["lentils", "chickpeas", "beans", "peas", "soybeans", "fava beans", "kidney beans", "black beans"],
    "citrus": ["orange", "lemon", "lime", "grapefruit", "tangerine", "citron", "clementine"],
}

# ------------------ Dictionary Detection Function ------------------ #
def dictionary_detect_bidirectional(text, user_allergies):
    """
    Detect allergens in text using bidirectional dictionary mapping
    and synonyms mapping.
    """
    detected = set()
    lower_text = text.lower()

    for allergy in user_allergies:
        allergy_lower = allergy.lower().strip()

        # ---------- Check ALLERGEN_DICT ----------
        if allergy_lower in ALLERGEN_DICT:
            keywords = ALLERGEN_DICT[allergy_lower]
            for keyword in keywords:
                if keyword.lower() in lower_text:
                    detected.add(allergy)
                    break

        # ---------- Check SYNONYMS_DICT ----------
        if allergy_lower in SYNONYMS_DICT:
            synonyms = SYNONYMS_DICT[allergy_lower]
            for syn in synonyms:
                if syn.lower() in lower_text:
                    detected.add(allergy)
                    break

        # ---------- Reverse mapping ----------
        for dict_allergy, keywords in ALLERGEN_DICT.items():
            if dict_allergy.lower() in [a.lower() for a in user_allergies]:
                for keyword in keywords:
                    if keyword.lower() in lower_text:
                        detected.add(dict_allergy)
                        break

    return list(detected)
