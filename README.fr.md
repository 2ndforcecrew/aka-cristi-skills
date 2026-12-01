# AKA.CRISTI Skills — Présentation en français

🌐 **Language / Langue :** [English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Français](README.fr.md)

**FROM EXPERIENCE TO CAPABILITY｜Transformer l'expérience de collaboration en capacité réutilisable**

## Positionnement｜Système de collaboration et de capacités pour agents IA

AKA.CRISTI n'est pas seulement une collection de Skills. C'est un système de collaboration et de capacités pour agents IA, organisé autour de **CHEF Orchestrator**. Il réunit des règles de travail partagées, des rôles d'agents spécialisés, des Skills réutilisables, les workflows Factory × Studio, des outils CLI / MCP et des adaptateurs multi-hôtes. Il relie compréhension de la demande, planification, exécution coordonnée, vérification indépendante, reprise après erreur et capitalisation de l'expérience.

**FROM EXPERIENCE TO CAPABILITY.** Transformer les expériences de collaboration humain-IA vérifiées en capacités installables, traçables, réutilisables et perfectibles.

### Aperçu des capacités de la branche Main

- 22 règles de formation partagées + 12 chapitres de règles globales
- 34 Skills (8 natives + 26 intégrées) : 33 installables et 1 de référence
- 4 rôles d'agents spécialisés
- 7 sous-commandes CLI + 7 outils MCP
- CHEF Orchestrator, Factory × Studio, création et validation de Skills, installateur, adaptateurs d'hôtes et modules Runtime en développement

### Release publiée et branche Main

La version stable publiée est **v1.0.0**. La branche Main contient des évolutions intégrées après cette Release ; les capacités les plus récentes de Main ne sont donc pas nécessairement présentes dans l'archive v1.0.0. Consultez les [GitHub Releases](https://github.com/2ndforcecrew/aka-cristi-skills/releases) avant de choisir une version.

**Limites à connaître :** une Skill ou une règle guide le travail d'un Agent ; ce n'est pas une IA autonome et cela ne fournit pas automatiquement des identifiants tiers. Une installation réussie ne prouve pas le démarrage réel d'un Agent. Les tests CI, Mock et hors ligne ne remplacent pas une validation E2E sur un hôte externe. Voir le [catalogue des fonctionnalités](docs/FEATURE_CATALOG.md) et les dossiers de validation associés.

Ce dépôt est la distribution publique ; il n'a pas vocation à contenir des règles privées, des identifiants ou des données clients.

## 1. Fonctionnalités principales

### 1. CHEF Orchestrator : chef d'orchestre des tâches IA

Fichier : [chef-orchestrator/SKILL.md](skills/chef-orchestrator/SKILL.md)

- **Objectif et acceptation :** transformer la demande de l'utilisateur en conditions d'achèvement observables, limites d'autorisation et conditions d'arrêt.
- **Inspect :** lire d'abord les règles du projet, la configuration existante, l'état Git et les outils disponibles, afin d'éviter d'écraser le travail existant.
- **Répartition des tâches :** planifier selon les besoins les responsabilités Research, Creative, Coding, QA, Automation, Knowledge.
- **Transfert traçable :** préciser l'ID de la tâche, les outils réellement utilisés, la portée des fichiers, les entrées et sorties, les délais, le nombre de tentatives et les critères d'acceptation.
- **Exécution réelle :** n'appeler un autre Agent que lorsqu'une vraie connexion existe. Dans le cas contraire, consigner clairement `BLOCKED` ou `NOT_RUN`, sans inventer de résultat de délégation.
- **Vérification indépendante :** examiner le code, les tests, les journaux et le parcours utilisateur réel, et distinguer « terminé » de « vérifié ».
- **Méthode de reprise automatique :** face à un échec, diagnostiquer dans des limites définies, appliquer une correction minimale et retester. Les opérations irréversibles exigent toujours une autorisation.
- **Capitalisation de l'expérience :** seuls les processus répétés réellement vérifiés sont extraits en Skills à examiner, sans publication ni installation automatique.

### 2. Verified Change Loop : boucle de diagnostic et de correction

Fichier : [verified-change-loop/SKILL.md](skills/verified-change-loop/SKILL.md)

Reproduire le problème → examiner les preuves → correction minimale et réversible → réexécuter le même scénario → comparer les résultats → tests de régression → livraison avec acceptation. Convient aux bugs de code, aux pannes CI, aux anomalies de fonctionnalités web et aux corrections complexes.

### 3. Feature Journey Map : parcours utilisateur réel

Fichier : [feature-journey-map/SKILL.md](skills/feature-journey-map/SKILL.md)

Consigner le parcours complet de l'utilisateur, de l'entrée et de l'initialisation jusqu'au résultat visible, en couvrant les états vides, les permissions insuffisantes, les entrées erronées et les réseaux lents. Éviter de déclarer un produit utilisable sur la seule foi des tests unitaires.

### 4. Skill Evaluation Gate : contrôle qualité des Skills

Fichier : [skill-evaluation-gate/SKILL.md](skills/skill-evaluation-gate/SKILL.md)

Déterminer, à partir de scénarios réels, de preuves de tests, d'une relecture indépendante et d'une autorisation de publication, si une Skill peut passer à l'étape suivante. Distinguer Candidate, Tested, Reviewed, Approved / Released, sans assimiler le succès de l'installation à celui de l'exécution.

### 5. CHEF Global Rules : règles de travail multi-projets

- Écrire les règles CHEF **rendues publiques après désensibilisation** dans `~/.codex/AGENTS.md` ou `$CODEX_HOME/AGENTS.md`.
- La commande `preview` est disponible avant l'installation ; l'écriture réelle exige `--apply`.
- Les règles sont ajoutées sous forme de bloc balisé géré, en préservant autant que possible le contenu existant ; les fichiers existants sont sauvegardés.
- La vérification et la désinstallation du bloc géré sont prises en charge ; cela n'équivaut pas à une synchronisation automatique des règles privées sur tous les ordinateurs.

Explication technique : [CHEF Global Rules + Multi-Agent Starter](docs/CHEF_GLOBAL_AND_MULTIAGENT.md).

### 6. Codex Native Subagents : quatre rôles

| Rôle | Nom | Responsabilité principale |
| --- | --- | --- |
| Research | `aka_research` | Rechercher des faits, organiser sources et preuves |
| Coding | `aka_coding` | Programmer, corriger et tester dans le périmètre autorisé |
| QA | `aka_qa` | Examen et vérification indépendants de la version finale |
| Automation | `aka_automation` | Concevoir des flux d'automatisation sûrs et bornés |

Le dépôt fournit les configurations TOML des quatre Agents Codex natifs personnalisés ainsi que les scripts d'installation et de vérification. **Installer la configuration ne signifie pas que les quatre Agents ont réellement démarré**, et encore moins qu'ils peuvent appeler les comptes d'autres fournisseurs. Une décision formelle exige de vrais sous-threads Codex et des journaux d'exécution.

Détails : [Codex Native Subagents V0.2](docs/CODEX_NATIVE_SUBAGENTS_V02.md).

### 7. Installateur local et sûr de Skills

- Prise en charge de l'aperçu local, de l'installation, de la vérification d'intégrité des fichiers, de la mise à niveau, du retour en arrière et de la désinstallation.
- Refuse d'écraser une Skill non gérée par l'installateur ou modifiée de l'extérieur.
- Ne télécharge pas de code depuis le réseau, n'exécute pas de script interne aux Skills, ne téléverse pas de secrets.
- La désinstallation conserve une archive ; le retour en arrière exige une sauvegarde antérieure réellement existante.
- Ce n'est ni un antivirus ni une vérification de signature numérique ; la CLI actuelle n'équivaut pas à une interface graphique en un clic. L'interface graphique candidate exige encore une acceptation en environnement réel.

## 2. Installation pour un ami (Windows 11 / macOS / Linux)

Prérequis : installer [Git](https://git-scm.com/downloads) et Python 3.11 ou plus, et utiliser un terminal local disposant des droits nécessaires. Lisez d'abord le contenu du dépôt par vous-même ; l'installation modifie les fichiers Codex locaux de l'utilisateur courant.

### Étape 1 : télécharger le dépôt public

```powershell
git clone https://github.com/2ndforcecrew/aka-cristi-skills.git
cd aka-cristi-skills
```

### Étape 2 : prévisualiser les règles globales CHEF et la Skill principale

```powershell
python -m tools.chef_global_rules preview
python -m tools.skill_installer preview skills/chef-orchestrator --target codex
```

### Étape 3 : autoriser explicitement l'installation locale

```powershell
python -m tools.chef_global_rules install --apply
python -m tools.skill_installer install skills/chef-orchestrator --target codex --apply
python -m tools.skill_installer install skills/verified-change-loop --target codex --apply
python -m tools.skill_installer install skills/feature-journey-map --target codex --apply
python -m tools.skill_installer install skills/skill-evaluation-gate --target codex --apply
```

### Étape 4 : installer les quatre rôles Codex natifs (facultatif)

```powershell
python -m tools.codex_subagents preview
python -m tools.codex_subagents install --apply
python -m tools.codex_subagents verify
```

### Étape 5 : vérifier les fichiers installés

```powershell
python -m tools.chef_global_rules verify
python -m tools.skill_installer verify chef-orchestrator --target codex
python -m tools.skill_installer verify verified-change-loop --target codex
```

Ces commandes vérifient la **configuration et les fichiers**, sans prouver que Codex a appelé une Skill ou démarré les quatre Agents. Rouvrez une session Codex, testez une vraie délégation et conservez la preuve d'exécution réelle.

Si Codex CLI est installé et connecté sur votre machine, vous pouvez exécuter l'acceptation stricte d'exécution des quatre rôles (cela peut consommer du quota Codex) :

```powershell
codex login status
python -m tools.verify_four_agents --timeout 600 --out four-agent-report.json
```

Les résultats d'acceptation doivent être distingués en `PASS`, `FAIL`, `INCONCLUSIVE`, `NOT_RUN`. Sans preuve de thread réel, il est impossible de prétendre à une réussite. Voir : [acceptation d'exécution réelle des quatre Agents](docs/FOUR_AGENT_RUNTIME_ACCEPTANCE.md).

## 3. Capacités réelles et limites

| Élément | Limite actuelle |
| --- | --- |
| Fichiers Skill publics et installateur CLI | Déjà fournis dans le dépôt ; lisibles, téléchargeables et exécutables localement |
| Installation des règles globales CHEF | Aperçu sûr, installation par bloc géré et vérification fournis |
| Configuration des quatre rôles Codex natifs | TOML et outils d'installation / vérification fournis |
| Détection et correction automatiques de toutes les erreurs réelles de projet | **Non garanti** ; dépend des outils, des droits, du projet et des tests réels |
| Connexion automatique à Hermes, Claude ou d'autres Agents de marque | **Connexion générique non implémentée** ; une adaptation API / MCP / CLI distincte est nécessaire |
| Réussite d'exécution des quatre Agents dans l'environnement Codex réel de l'utilisateur | **À vérifier séparément sur un appareil Codex réel et connecté** |
| Publication automatique de l'expérience réussie en Skill | Un processus d'évaluation existe, mais **ce n'est pas un système de publication automatique sans examen** |
| Synchronisation automatique multi-appareils et installation graphique en un clic | Pas encore une fonctionnalité vérifiée de cette version de distribution publique |

## 4. Principes de sécurité

- Ne pas écraser les règles privées existantes ni les Skills non gérées ; d'abord prévisualiser, puis exécuter explicitement.
- Ne pas téléverser de mots de passe, de clés API, de conversations privées ni de données clients.
- Ne pas confondre les tests locaux, les sorties simulées ou les déclarations d'un Agent avec des résultats d'exécution réels.
- Ne pas effectuer automatiquement d'opérations à haut risque : paiements, changements de droits, publication de production, suppression de données.
- Toute connexion d'Agent multi-plateforme exige une autorisation indépendante et une acceptation réelle.

## 5. Direction du projet

Avec **DESIGN × CODE × AI × AUTOMATION × BUSINESS** comme cap, améliorer progressivement une expérience d'installation plus conviviale, l'adaptation multi-Agents, des journaux de tâches auditables, l'évaluation des Skills et la maintenance continue. Les capacités inachevées sont listées comme planifiées uniquement, jamais déclarées livrées.

---

**AKA.CRISTI · CREATE BEAUTIFULLY. BUILD INTELLIGENTLY. AUTOMATE EVERYTHING REASONABLE.**
