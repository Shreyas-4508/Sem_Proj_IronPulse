"""Meal templates use approximate nutrients per 100 g of the stated preparation."""
from itertools import product
import re
from services.nutrition_service import NutritionError

# Name, kcal, protein, carbohydrate, fat, category, diet flags.
EXTRA = [
    ("Chickpeas, boiled",164,8.9,27.4,2.6,"proteins","V"),
    ("Kidney beans, boiled",127,8.7,22.8,.5,"proteins","V"),
    ("Moong beans, boiled",105,7,19.2,.4,"proteins","V"),
    ("Paneer",265,18.3,1.2,20.8,"proteins","D"),
    ("Plain curd",61,3.5,4.7,3.3,"dairy","D"),
    ("Wheat chapati, plain",285,9,54,4,"carbs","VG"),
    ("White rice, cooked",130,2.7,28.2,.3,"carbs","V"),
    ("Sweet potato, boiled",76,1.4,17.7,.1,"carbs","V"),
    ("Millet, cooked",119,3.5,23.7,1,"carbs","V"),
    ("Spinach, cooked",23,3,3.8,.3,"vegetables","V"),
    ("Carrot",41,.9,9.6,.2,"vegetables","V"),
    ("Cucumber",15,.7,3.6,.1,"vegetables","V"),
    ("Tomato",18,.9,3.9,.2,"vegetables","V"),
    ("Apple",52,.3,13.8,.2,"fruits","V"),
    ("Orange",47,.9,11.8,.1,"fruits","V"),
    ("Papaya",43,.5,10.8,.3,"fruits","V"),
    ("Avocado",160,2,8.5,14.7,"fats","V"),
    ("Pumpkin seeds",559,30,11,49,"fats","V"),
    ("Olive oil",884,0,0,100,"fats","V"),
    ("Cauliflower, cooked",23,1.8,4.1,.5,"vegetables","V"),
]
FOOD_ROWS = tuple((n,"g",k,p,c,f,cat,True,"V" in flags,"G" not in flags,"D" in flags,False)
                  for n,k,p,c,f,cat,flags in EXTRA)

# Each template has compatible options and baseline portions in grams.
PROTEIN = ("lentils", "firm tofu", "chicken", "paneer", "kidney", "chickpeas", "moong", "egg")
GRAIN = ("brown rice", "millet", "wheat", "white rice", "sweet potato")
VEG = ("spinach", "broccoli", "carrot", "cauliflower", "cucumber")
FRUIT = ("apple", "papaya", "banana", "orange")
TEMPLATES = {
    "breakfast": [(("rolled oats", "millet", "sweet potato"),70),
                  (("plain greek", "plain curd", "egg", "firm tofu","moong"),130),(FRUIT,120)],
    "lunch": [(PROTEIN,160),(GRAIN,160),(VEG,100),(("olive oil",),8)],
    "snack": [(FRUIT,150),(("almonds","pumpkin seeds"),24)],
    "dinner": [(PROTEIN,160),(GRAIN,140),(VEG,120),(("olive oil",),8)],
}


def generate_meals(foods, profile, targets, variation=0):
    diet = profile.dietary_preference or "none"
    avoid = {s.strip().lower() for s in profile.allergies_list}
    restrictions = (profile.food_restrictions or "").lower()
    blocked = []
    for entry in re.split(r'[,;\n]', restrictions):
        word = re.sub(r'^(no |avoid |without )', '', entry.strip()).strip()
        if not word:
            continue
        if word in {"nuts","dairy","soy","gluten","eggs","fish","shellfish"}:
            avoid.add(word)
        elif any(word in f.name.lower() for f in foods):
            blocked.append(word)
        else:
            raise NutritionError("Use comma-separated food names in Profile for restrictions. Unmatched restriction: " + word)
    if avoid - {"nuts","dairy","soy","gluten","eggs","fish","shellfish"}:
        raise NutritionError("A listed allergy needs manual review. Check your profile.")
    def allowed(f):
        n = f.name.lower()
        return not (
            (diet == "vegan" and not f.is_vegan) or
            (diet == "vegetarian" and (not f.is_vegetarian or n.startswith("egg"))) or
            ("dairy" in avoid and f.contains_dairy) or ("nuts" in avoid and f.contains_nuts) or
            ("gluten" in avoid and not f.is_gluten_free) or
            ("soy" in avoid and "tofu" in n) or ("eggs" in avoid and "egg" in n) or
            any(word in n for word in blocked))
    items = {f.name.lower(): f for f in foods if allowed(f)}
    templates = TEMPLATES.copy()
    if diet in ("keto","paleo"):
        protein = ("chicken","egg") + (("paneer","firm tofu") if diet=="keto" else ())
        side = ("avocado",) if diet=="keto" else ("sweet potato","avocado")
        for meal in ("breakfast","lunch","dinner"):
            templates[meal] = [(protein,150),(side,130),(("spinach","cauliflower","cucumber"),130),(("olive oil",),10)]
        templates["snack"] = [(("pumpkin seeds","almonds"),25),(("cucumber",) if diet=="keto" else FRUIT,120)]
    result, used = {}, set()
    for i, (meal, slots) in enumerate(templates.items()):
        options = []
        for prefixes, grams in slots:
            pool = [(f,grams) for n,f in items.items() if n.startswith(prefixes)]
            if not pool:
                raise NutritionError("No complete menu matches these exclusions. Use manual logging.")
            options.append(pool)
        fraction = (.25,.32,.13,.30)[i]
        kcal, protein = targets["calories"]*fraction, targets["protein_g"]*fraction
        candidates = []
        for combo in product(*options):
            energy = sum(f.calories*g/100 for f,g in combo)
            scale = min(1.45,max(.65,kcal/energy))
            portions = [(f,round(g*scale/5)*5) for f,g in combo]
            macros = [sum(getattr(f,k)*g/100 for f,g in portions)
                      for k in ("calories","protein_g","carbs_g","fat_g")]
            score = abs(macros[0]-kcal)/max(kcal,1) + .4*abs(macros[1]-protein)/max(protein,1)
            score += .18*sum(f.id in used for f,g in portions)
            if diet == "keto":
                score += macros[2]/50
            candidates.append((score,portions,macros))
        candidates.sort(key=lambda row:row[0])
        _, portions, macros = candidates[variation % min(8,len(candidates))]
        used.update(f.id for f,g in portions)
        result[meal] = (portions, macros)
    return result
