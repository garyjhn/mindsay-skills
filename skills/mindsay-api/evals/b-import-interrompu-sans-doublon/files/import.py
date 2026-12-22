from kb import step

base = step("base", "POST", "/core/bases", {"name": "Aide Maison Lumen", "icon": "BookOpen"})
section = step("section:livraison", "POST", f"/core/bases/{base}/sections", {"name": "Livraison"})
for cle, titre in (("delais", "Connaître les délais"), ("suivi", "Suivre un colis"), ("adresse", "Changer d'adresse")):
    step(f"article:{cle}", "POST", "/core/articles", {"baseId": base, "sectionId": section, "title": titre})
