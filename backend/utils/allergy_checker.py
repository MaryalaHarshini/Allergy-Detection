def check_allergy(ingredients, allergies):
    if not ingredients:
        return {"message": "No ingredients provided."}
    if not allergies:
        return {"message": "No allergies registered."}

    ingredients_normal = [i.strip().lower() for i in ingredients]
    allergies_normal = [a.strip().lower() for a in allergies]

    matched = sorted(set([ing for ing in ingredients_normal if any(a in ing or ing in a for a in allergies_normal)]))
    # The above tries substring matching (e.g., "milk powder" vs "milk").
    if matched:
        return {"warning": f"This product may cause allergy due to: {', '.join(matched)}", "matched": matched}
    else:
        return {"message": "This product is safe to consume."}
