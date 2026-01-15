# Documentation du module `toolkit.py`

Ce fichier fournit des outils avancés pour manipuler des modèles DOCX avec des variables dynamiques, valider les schémas de données, et convertir des fichiers bureautiques grâce à LibreOffice. Il utilise des librairies telles que `docxtpl`, `jinja2`, et `subprocess` pour l'automatisation documentaire.

---

## Fonctions principales du module

- **Conversion de documents** (DOCX, PDF, etc.) via LibreOffice en ligne de commande.
- **Extraction et validation des tags** de modèles DOCX pour garantir l'intégrité des schémas de données.
- **Remplissage automatique** des modèles DOCX avec des données structurées.
- **Utilitaires pour construire et aplatir des arbres de données** à partir des tags de modèles.
- **Gestion des erreurs** spécifiques à la conversion ou la structure des modèles.

---

## Constantes principales

| Nom                       | Description                                                           |
|---------------------------|-----------------------------------------------------------------------|
| `TAGS_TYPE_MAP`           | Association type court (int, str...) à leur nom complet.              |
| `TAGS_TYPE_SUFFIX`        | Suffixe à ajouter aux variables selon leur type.                      |
| `ALLOWED_CONVERSIONS_FORMAT` | Formats de conversion supportés par LibreOffice.                    |
| `ALLOWED_TEMPLATES_FORMAT`   | Formats de modèles autorisés lors du remplissage.                   |
| `SYSTEM_OBJECT`           | Référence à la classe système pour l'injection de variables systèmes. |
| `SYSTEM_TAG_NAME`         | Nom réservé pour la variable système dans les modèles (`sys`).        |

---

## Gestion des erreurs personnalisées

Deux exceptions sont définies pour une gestion fine :

```python
class LibreOfficeError(Exception):
    pass

class DDTError(Exception):
    pass
```

---

## Conversion de fichiers avec LibreOffice

Cette fonction permet de convertir un document bureautique en un autre format, en mode "headless" (sans interface graphique).

```python
def convert_with_libreoffice(input_file, output_dir, output_format, timeout=30):
    # Conversion sécurisée avec gestion des erreurs et des formats autorisés
```

### Schéma du processus de conversion

```mermaid
flowchart TD
    A[Validation des chemins et formats] --> B[Génération de la commande]
    B --> C[Exécution via subprocess]
    C -->|Succès| D[Retour du fichier converti]
    C -->|Erreur/Timeout| E[Exception LibreOfficeError]
```

---

## Extraction et validation des tags de modèles DOCX

### Analyse des tags

- **`list_template_tags`** : Extrait les tags non-déclarés d’un modèle DOCX.
- **`create_tags_scheme`** : Crée un schéma arborescent à partir des tags trouvés.
- **`check_schema`** : Vérifie la cohérence d’un schéma fourni avec celui du modèle.
- **`check_template` / `check_template_format`** : Vérifient respectivement l’existence et le format du modèle.

### Génération de l’arbre de schéma

```python
def create_tree(tags):
    # Construit un arbre imbriqué à partir des tags (ex: adresse_personne_nom)
```

### Exemple d'arbre généré

Pour des tags comme `personne_nom_str` et `personne_age_int`, l’arbre créé sera :

```json
{
  "personne": {
    "nom": {"type": "string"},
    "age": {"type": "int"}
  }
}
```

---

## Aplatissement du schéma pour le rendu

La fonction `flatten_schema_values` transforme un arbre de schéma en dictionnaire à clé unique pour le rendu Jinja2.

```python
def flatten_schema_values(schema, prefix=[]):
    # Transforme l'arbre en dictionnaire à clé unique
```

---

## Remplissage de modèles DOCX

La fonction principale pour générer un document complété :

```python
def fill_template(template_path, schema, output_dir, output_name):
    # Remplit le modèle DOCX avec les données validées et le sauvegarde
```

### Processus de génération d’un document

```mermaid
flowchart TD
    A[Chemin modèle et format vérifiés] --> B[Validation du schéma]
    B --> C[Aplatissement des valeurs]
    C --> D[Injection des variables système]
    D --> E[Rendu avec DocxTemplate]
    E --> F[Sauvegarde du fichier généré]
```

---

### Exemple d’utilisation

```python
fill_template(
    template_path="template.docx",
    schema={"personne": {"nom": {"type": "string", "value": "Marie"}, "age": {"type": "int", "value": 28}}},
    output_dir="resultats",
    output_name="fiche_marie"
)
```

---

## Résumé des exceptions gérées

- **`FileNotFoundError`** : Fichier source absent lors de la conversion.
- **`LibreOfficeError`** : Problème lors de la conversion LibreOffice (format, timeout, etc.).
- **`DDTError`** : Problème de structure de modèle ou de schéma.

---

# Documentation du module `system.py`

Ce fichier définit une classe utilitaire pour injecter des valeurs systèmes dynamiques dans les modèles DOCX tels que la date ou l’heure.

---

## Classe SYSTEM

```python
class SYSTEM:
    def __init__(self, template: DocxTemplate):
        self.template = template

    def date(self, format: str = None) -> str:
        # Retourne la date du jour dans le format demandé

    def time(self, format: str = None) -> str:
        # Retourne l'heure courante dans le format demandé
```

- **Usage** : Permet à l’utilisateur d’insérer la date ou l’heure courante lors du rendu d’un document.
- **Injection Jinja2** : Cette classe est accessible dans le template sous le nom `sys`.

---

## Exemple d’utilisation dans un modèle DOCX

Dans le modèle, on peut écrire :

```
{{ sys.date() }}
{{ sys.time("%Hh%M") }}
```

Le moteur remplira ces variables dynamiquement lors du rendu.

---

## Diagramme classe/usage

```mermaid
classDiagram
    class SYSTEM {
        +DocxTemplate template
        +date(format) str
        +time(format) str
    }
    DocxTemplate <.. SYSTEM : dépendance
    toolkit.py ..> SYSTEM : utilise
```

---

# Remarques importantes

- **Sécurité & Validation** : Les fonctions vérifient soigneusement l’existence des fichiers et la cohérence des schémas, évitant ainsi les erreurs de génération.
- **Flexibilité** : Grâce à des arborescences pour les données et une gestion de types avancée, le système s’adapte à des modèles complexes.
- **Interopérabilité** : La conversion via LibreOffice permet de supporter plusieurs formats de documents.

---

```card
{
    "title": "Meilleures pratiques",
    "content": "Utilisez toujours la validation de schéma avant de remplir un modèle pour éviter des erreurs inattendues lors du rendu."
}
```

---

# Absence d’API HTTP

Aucune route HTTP, API REST ou contrôleur web n’a été détecté dans ces fichiers. Les fonctions sont uniquement prévues pour être utilisées en tant que librairie Python, sans exposition d’API.

---

# Conclusion

Ces modules facilitent l’automatisation documentaire avancée avec validation stricte des schémas, conversion multi-format, et l’injection de variables système. Ils conviennent parfaitement pour générer des documents personnalisés à partir de modèles structurés dans un contexte professionnel ou administratif.