from lark import Lark, Transformer

# Grammaire Lark pour l'elfique (utilisation de LALR)
elfique_grammar = """
    ?start: phrase

    phrase: verbe objet sujet          -> phrase_complete
          | verbe sujet                -> phrase_simple

    verbe: VERBE_BASE affixe_temps?    -> construire_verbe
    objet: determinant? nom            -> construire_objet
    sujet: pronom | nom                -> construire_sujet

    pronom: PRONOM_SIMPLE | PRONOM_PLURIEL
    nom: NOM_BASE affixe_pluriel?      -> construire_nom

    affixe_temps: PRESENT | PASSE | FUTUR
    affixe_pluriel: PLURIEL_NEUTRE | PLURIEL_AMIS | PLURIEL_INCONNUS
    determinant: DET

    // Verbes de base
    VERBE_BASE: "sil" | "mel" | "thel"  // voir, aimer, savoir

    // Affixes temporels
    PRESENT: "an"
    PASSE: "orn" 
    FUTUR: "iel"

    // Pronoms singuliers
    PRONOM_SIMPLE: "nin" | "taw" | "ion"  // moi, autre inconnu, autre ami

    // Pronoms pluriels complexes
    PRONOM_PLURIEL: "ninen" | "nineth" | "ninedh" | "tawen" | "ioneth"
    // nous(inclusif), nous+amis, nous+autres, autres inconnus, autres amis

    // Noms
    NOM_BASE: "aear" | "gil" | "galadh" | "mithril" | "mallorn"
    // mer, étoile, arbre, mithril, mallorn

    // Pluriels avec nuances relationnelles
    PLURIEL_NEUTRE: "rim"     // pluriel neutre
    PLURIEL_AMIS: "ion"       // pluriel d'affinité 
    PLURIEL_INCONNUS: "oth"   // pluriel de distance

    // Déterminants
    DET: "i" | "in" | "an"   // le/la, les, un/une

    %import common.WS
    %ignore WS
"""


class TraducteurElfique(Transformer):
    # Dictionnaires de traduction
    verbes = {
        "sil": "voir", "mel": "aimer", "thel": "savoir"
    }

    temps = {
        "an": "présent", "orn": "passé", "iel": "futur"
    }

    pronoms_simples = {
        "nin": "je", "taw": "il/elle (inconnu)", "ion": "il/elle (ami)"
    }

    pronoms_pluriels = {
        "ninen": "nous (inclusif)",
        "nineth": "nous et mes amis",
        "ninedh": "nous et les autres",
        "tawen": "ils/elles (inconnus)",
        "ioneth": "ils/elles (amis)"
    }

    noms = {
        "aear": "mer", "gil": "étoile", "galadh": "arbre",
        "mithril": "mithril", "mallorn": "mallorn"
    }

    pluriels = {
        "rim": "neutre",
        "ion": "chers",
        "oth": "lointains"
    }

    determinants = {"i": "la", "in": "les", "an": "une"}

    def phrase_complete(self, items):
        """Structure V-O-S -> traduction française S-V-O"""
        verbe, objet, sujet = items
        return f"{sujet} {verbe} {objet}"

    def phrase_simple(self, items):
        """Structure V-S -> traduction française S-V"""
        verbe, sujet = items
        return f"{sujet} {verbe}"

    def construire_verbe(self, items):
        base = str(items[0])
        temps = str(items[1]) if len(items) > 1 else "an"

        verbe_fr = self.verbes.get(base, base)

        # Conjugaison selon le temps et accord avec les pronoms
        if temps == "orn":  # passé
            conjugaison = {
                "voir": {"je": "ai vu", "nous": "avons vu", "il": "a vu", "ils": "ont vu"},
                "aimer": {"je": "ai aimé", "nous": "avons aimé", "il": "a aimé", "ils": "ont aimé"},
                "savoir": {"je": "ai su", "nous": "avons su", "il": "a su", "ils": "ont su"}
            }
            return conjugaison.get(verbe_fr, {}).get("il", f"a {verbe_fr}")

        elif temps == "iel":  # futur
            return f"va {verbe_fr}"
        else:  # présent
            conjugaison = {
                "voir": {"je": "vois", "nous": "voyons", "il": "voit", "ils": "voient"},
                "aimer": {"je": "aime", "nous": "aimons", "il": "aime", "ils": "aiment"},
                "savoir": {"je": "sais", "nous": "savons", "il": "sait", "ils": "savent"}
            }
            return conjugaison.get(verbe_fr, {}).get("il", verbe_fr)

    def construire_objet(self, items):
        if len(items) == 2:
            det, nom = items
            return f"{det} {nom}"
        else:
            nom = items[0]
            return str(nom)

    def construire_sujet(self, items):
        return str(items[0])

    def construire_nom(self, items):
        base = str(items[0])
        pluriel = str(items[1]) if len(items) > 1 else None

        nom_fr = self.noms.get(base, base)

        if pluriel:
            plur_type = self.pluriels.get(pluriel, "")
            if plur_type == "chers":
                return f"{nom_fr}s bien-aimés"
            elif plur_type == "lointains":
                return f"{nom_fr}s lointains"
            else:
                return f"{nom_fr}s"

        return nom_fr

    # Gestion des pronoms
    def pronom(self, items):
        token = str(items[0])
        return (self.pronoms_simples.get(token) or
                self.pronoms_pluriels.get(token, token))

    # Gestion des tokens
    def VERBE_BASE(self, token):
        return str(token)

    def PRESENT(self, token):
        return "an"

    def PASSE(self, token):
        return "orn"

    def FUTUR(self, token):
        return "iel"

    def PRONOM_SIMPLE(self, token):
        return str(token)

    def PRONOM_PLURIEL(self, token):
        return str(token)

    def NOM_BASE(self, token):
        return str(token)

    def PLURIEL_NEUTRE(self, token):
        return "rim"

    def PLURIEL_AMIS(self, token):
        return "ion"

    def PLURIEL_INCONNUS(self, token):
        return "oth"

    def DET(self, token):
        return str(token)


# Création du parseur avec LALR et application manuelle du transformer
parser = Lark(elfique_grammar, parser='lalr')
transformer = TraducteurElfique()

# Exemples de traductions
exemples = [
    # Structure V-O-S basique
    "sil i aear nin",  # voir la mer moi -> Je vois la mer
    "mel gil ion",  # aimer étoile ami -> Il/elle (ami) aime l'étoile
    "thel mithril taw",  # savoir mithril inconnu -> Il/elle (inconnu) connaît le mithril

    # Avec temps
    "silorn i galadh nin",  # ai-vu l'arbre moi -> J'ai vu l'arbre
    "meliel gilrim ioneth",  # aimerai étoiles amis -> Ils/elles (amis) vont aimer les étoiles

    # Pluriels complexes
    "sil galadhion nineth",  # voir arbres-chers nous-et-amis -> Nous et mes amis voyons les arbres bien-aimés
    "thel aearoth tawen",  # savoir mers-lointaines inconnus -> Ils/elles (inconnus) connaissent les mers lointaines

    # Sans objet
    "melorn ninedh",  # ont-aimé nous-et-autres -> Nous et les autres avons aimé
    "sil ninen",  # voyons nous-inclusif -> Nous voyons
]

print("🧝 === LANGAGE ELFIQUE RAFFINÉ (V-O-S) ===\n")

print("📚 STRUCTURE: Verbe - Objet - Sujet")
print("👥 PRONOMS RELATIONNELS:")
print("   Singulier: nin (je), taw (inconnu), ion (ami)")
print("   Pluriel: ninen (nous tous), nineth (nous+amis), ninedh (nous+autres)")
print("           tawen (inconnus), ioneth (amis)")
print("\n🔢 PLURIELS EXPRESSIFS:")
print("   -rim (neutre): gilrim = étoiles")
print("   -ion (affection): galadh+ion = arbres bien-aimés")
print("   -oth (distance): aear+oth = mers lointaines")
print("\n" + "=" * 60 + "\n")

for exemple in exemples:
    try:
        # Parse puis transform
        arbre = parser.parse(exemple)
        traduction = transformer.transform(arbre)

        print(f"🧝 Elfique:  {exemple}")
        print(f"🇫🇷 Français: {traduction}")
        print()
    except Exception as e:
        print(f"❌ Erreur avec '{exemple}': {e}\n")

print("\n✨ Exemples d'usage poétique:")
print("🧝 meliel in gilion ninen")
print("🇫🇷 Nous tous allons aimer les étoiles bien-aimées")
print("\n🧝 silorn galadh an taw")
print("🇫🇷 Il/elle (inconnu) a vu un arbre")
