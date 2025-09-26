from lark import Lark, Transformer

# Grammaire Lark pour Grokish (utilisation de LALR)
grokish_grammar = """
    ?start: phrase

    phrase: sujet objet verbe          -> phrase_complete
          | sujet verbe                -> phrase_simple

    sujet: PRONOM
    objet: adjectif? nom               -> construire_objet
    verbe: VERBE

    nom: NOM_BASE affixe_pluriel?      -> construire_nom
    adjectif: ADJECTIF

    affixe_pluriel: PLURIEL

    // Pronoms
    PRONOM: "mek" | "grok"  // je, il/elle

    // Verbes
    VERBE: "gho" | "mak" | "fo" | "pa"  // manger, donner, prendre, aller

    // Noms de base
    NOM_BASE: "goub" | "wata" | "rok"  // viande, eau, pierre

    // Adjectifs
    ADJECTIF: "wo" | "pok" | "mich"  // bon, mauvais, grand

    // Pluriel
    PLURIEL: "ta"  // suffixe pluriel

    %import common.WS
    %ignore WS
"""


class TraducteurGrokish(Transformer):
    # Dictionnaires de traduction
    pronoms = {
        "mek": "je",
        "grok": "il/elle"
    }

    verbes = {
        "gho": "mange",
        "mak": "donne",
        "fo": "prend",
        "pa": "va/part"
    }

    noms = {
        "goub": "viande",
        "wata": "eau",
        "rok": "pierre"
    }

    adjectifs_singulier = {
        "wo": "bonne",
        "pok": "mauvaise",
        "mich": "grosse"
    }

    adjectifs_pluriel = {
        "wo": "bonnes",
        "pok": "mauvaises",
        "mich": "beaucoup de"
    }

    def __init__(self):
        self.est_pluriel = False

    def phrase_complete(self, items):
        """Structure S-O-V -> traduction française S-V-O"""
        sujet, objet, verbe = items
        return f"{sujet} {verbe} {objet}"

    def phrase_simple(self, items):
        """Structure S-V -> traduction française S-V"""
        sujet, verbe = items
        return f"{sujet} {verbe}"

    def construire_objet(self, items):
        if len(items) == 2:  # adjectif + nom
            adj, nom = items
            if self.est_pluriel:
                if adj == "beaucoup de":
                    return f"{adj} {nom}"
                else:
                    return f"les {adj} {nom}"
            else:
                return f"la {adj} {nom}"
        else:  # juste nom
            nom = items[0]
            if self.est_pluriel:
                return f"les {nom}"
            else:
                return f"la {nom}"

    def construire_nom(self, items):
        base = str(items[0])
        pluriel = str(items[1]) if len(items) > 1 else None

        nom_fr = self.noms.get(base, base)

        if pluriel:  # pluriel
            self.est_pluriel = True
            return f"{nom_fr}s"
        else:  # singulier
            self.est_pluriel = False
            return nom_fr

    # Gestion des tokens
    def PRONOM(self, token):
        return self.pronoms.get(str(token), str(token))

    def VERBE(self, token):
        return self.verbes.get(str(token), str(token))

    def NOM_BASE(self, token):
        return str(token)

    def ADJECTIF(self, token):
        mot = str(token)
        if self.est_pluriel:
            return self.adjectifs_pluriel.get(mot, mot)
        else:
            return self.adjectifs_singulier.get(mot, mot)

    def PLURIEL(self, token):
        return "ta"


# Création du parseur avec LALR et application manuelle du transformer
parser = Lark(grokish_grammar, parser='lalr')


def traduire_grokish(phrase_grokish):
    try:
        transformer = TraducteurGrokish()
        # Parse puis transform
        arbre = parser.parse(phrase_grokish)
        traduction = transformer.transform(arbre)
        return traduction
    except Exception as e:
        return f"Erreur: {e}"


# Tests et exemples
if __name__ == "__main__":
    exemples = [
        # Singulier
        "mek goub gho",  # je viande mange -> je mange la viande
        "grok wo wata fo",  # il/elle bonne eau prend -> il/elle prend la bonne eau
        "mek pok rok mak",  # je mauvaise pierre donne -> je donne la mauvaise pierre

        # Pluriel
        "mek goubta gho",  # je viandes mange -> je mange les viandes
        "grok wo watata fo",  # il/elle bonnes eaux prend -> il/elle prend les bonnes eaux
        "mek pok rokta mak",  # je mauvaises pierres donne -> je donne les mauvaises pierres
        "grok mich goubta fo",  # il/elle beaucoup-de viandes prend -> il/elle prend beaucoup de viandes

        # Sans objet
        "mek pa",  # je va -> je va/part
        "grok pa"  # il/elle va -> il/elle va/part
    ]

    print("🗿 === TRADUCTEUR GROKISH → FRANÇAIS ===\n")
    print("📚 STRUCTURE: Sujet - Objet - Verbe")
    print("👥 PRONOMS: mek (je), grok (il/elle)")
    print("🔢 PLURIEL: ajouter -ta au nom")
    print("   goub → goubta, wata → watata, rok → rokta")
    print("\n" + "=" * 50 + "\n")

    for phrase in exemples:
        traduction = traduire_grokish(phrase)
        print(f"🗿 Grokish:  {phrase}")
        print(f"🇫🇷 Français: {traduction}")
        print()

    # Mode interactif
    print("\n=== MODE INTERACTIF ===")
    print("Vocabulaire:")
    print("- Sujets: mek (je), grok (il/elle)")
    print("- Noms: goub/goubta, wata/watata, rok/rokta")
    print("- Adjectifs: wo, pok, mich")
    print("- Verbes: gho, mak, fo, pa")
    print("- Pluriel: ajouter -ta")
    print("\nTapez vos phrases en Grokish (ou 'quit' pour quitter):")

    while True:
        phrase = input("\nGrokish: ").strip()
        if phrase.lower() == 'quit':
            break
        if phrase:
            traduction = traduire_grokish(phrase)
            print(f"Français: {traduction}")
