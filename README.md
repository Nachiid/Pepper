# Pepperoni : Pepper, robot guide de musée (ROS 2)

Ce projet décrit le fonctionnement entre **le robot Pepper** et **le système ROS 2** qui le pilote pour guider les visiteurs d'un musée : accueillir, aller vers un tableau ou une zone (toilettes, sortie), vérifier l'œuvre, la décrire, répondre aux questions, puis revenir à l'accueil.

Le système est découpé en **4 grandes parties** : **Robot**, **Vision**, **Navigation**, **Dialogue**. Elles communiquent par des **topics, services et actions ROS 2**. Les modèles et fonctionnalités sont seulement nommés (fichiers vides) : ce dépôt est un gabarit.

## Schéma général

```mermaid
flowchart LR
  Tab[["Tablette de Pepper"]]
  subgraph ROBOT["1. ROBOT (pepper_robot)"]
    Pepper[["Pepper : capteurs et actionneurs"]]
    connexion_robot
    securite_robot
  end
  subgraph VISION["2. VISION (pepper_vision)"]
    detection_visiteur
    reconnaissance_oeuvre
  end
  subgraph NAVIGATION["3. NAVIGATION (pepper_navigation)"]
    cartographie
    localisation
    gestionnaire_navigation
  end
  subgraph DIALOGUE["4. DIALOGUE (pepper_dialogue)"]
    gestionnaire_visite
    comprehension_visiteur
    description_oeuvre
    geste
    serveur_tablette
  end
  ROBOT -->|"/pepper_robot/camera/front/image_raw, /tf"| VISION
  ROBOT -->|"/odom, /laser/srd_front/scan, /tf, /robot/arret_urgence"| NAVIGATION
  ROBOT -->|"/joint_states, /tf, /robot/arret_urgence"| DIALOGUE
  VISION -->|"/vision/visiteur, /vision/oeuvre"| DIALOGUE
  VISION -->|"/vision/oeuvre"| NAVIGATION
  DIALOGUE -->|"action /navigation/naviguer_vers_poi"| NAVIGATION
  NAVIGATION -->|"/navigation/etat"| DIALOGUE
  NAVIGATION -.->|"services /navigation/obtenir_poi, lister_pois"| DIALOGUE
  NAVIGATION -->|"/cmd_vel, /move_base_simple/goal"| ROBOT
  DIALOGUE -->|"/text_to_speech, /pepper_robot/pose/joint_angles, joint_stiffness"| ROBOT
  serveur_tablette <-->|"HTTP + WebSocket"| Tab
```

Traits pleins : topics. Traits pointillés : services. Les noms entre `/…/` sont les vrais topics échangés.

## Les 4 parties

| Partie | Paquet | Rôle | Nœuds ROS 2 | Fonctionnalités | Modèles |
|---|---|---|---|---|---|
| **1. Robot** | `pepper_robot` | Connexion à Pepper et sécurité | `connexion_robot`, `securite_robot` | liaison driver Pepper, arrêt d'urgence | — |
| **2. Vision** | `pepper_vision` | Ce que le robot voit (caméra frontale) | `detection_visiteur`, `reconnaissance_oeuvre` | détection de visiteur, lecture de code-barres | détection de visage, reconnaissance d'œuvre |
| **3. Navigation** | `pepper_navigation` | Où est le robot et comment aller quelque part | `cartographie`, `localisation`, `gestionnaire_navigation` | carte et points d'intérêt, localisation, planification A*, évitement d'obstacles, exploration (ronde d'apprentissage) | — |
| **4. Dialogue** | `pepper_dialogue` | Parler, comprendre, gesticuler, afficher, mener la visite | `gestionnaire_visite`, `comprehension_visiteur`, `description_oeuvre`, `geste`, `serveur_tablette` | machine à états de la visite, mode admin, analyse d'intention, géométrie de pointage, tablette web | compréhension du langage, génération de description d'œuvre |

Support : `pepper_interfaces` (messages, services, actions) et `pepper_lancement` (lancement et noms de topics).

## Liaisons Robot ↔ Système (topics réels de Pepper)

### Pepper → système (capteurs)

| Topic | Type de message | Rôle | Lu par |
|---|---|---|---|
| `/tf` | `tf2_msgs/msg/TFMessage` | Géométrie 3D : position de chaque partie du corps (tête, caméras, mains, base) les unes par rapport aux autres | `detection_visiteur`, `reconnaissance_oeuvre`, `localisation`, `geste` |
| `/tf_static` | `tf2_msgs/msg/TFMessage` | Repères fixes du corps (ne changent pas) | `localisation` |
| `/odom` | `nav_msgs/msg/Odometry` | Localisation relative : de combien le robot a avancé et tourné depuis son départ | `cartographie`, `localisation` |
| `/joint_states` | `sensor_msgs/msg/JointState` | Angle réel de chaque moteur (bras, tête) | `geste` |
| `/laser/srd_front/scan` | `sensor_msgs/msg/LaserScan` | Distances devant le robot : évitement d'obstacles | `securite_robot`, `cartographie`, `localisation`, `gestionnaire_navigation` |
| `/pepper_robot/camera/front/image_raw` | `sensor_msgs/msg/Image` | Flux vidéo de la caméra frontale : visages, objets, codes-barres | `detection_visiteur`, `reconnaissance_oeuvre` |

### Système → Pepper (actionneurs)

| Topic | Type de message | Rôle | Publié par |
|---|---|---|---|
| `/cmd_vel` | `geometry_msgs/msg/Twist` | Déplacer le robot : vitesse linéaire (x, y) et rotation (z) | `securite_robot`, `gestionnaire_navigation` |
| `/text_to_speech` | `std_msgs/msg/String` | Faire parler Pepper | `gestionnaire_visite` |
| `/pepper_robot/pose/joint_angles` | `pepper_driver_ext_msgs2/msg/JointAnglesWithSpeed` | Bouger la tête et les bras avec une vitesse contrôlée | `geste` |
| `/pepper_robot/pose/joint_stiffness` | `sensor_msgs/msg/JointState` | Verrouiller (1.0) ou relâcher (0.0) les moteurs | `geste` |
| `/move_base_simple/goal` | `geometry_msgs/msg/PoseStamped` | Navigation autonome : cible (x, y, θ) sans gérer les vitesses | `gestionnaire_navigation` |

`localisation` publie aussi le repère `map → odom` sur `/tf`. `securite_robot` publie une vitesse nulle sur `/cmd_vel` en cas d'arrêt d'urgence.

## Liaisons entre les parties

| Topic | Type | Contenu | Émetteur → abonnés |
|---|---|---|---|
| `/robot/etat` | `diagnostic_msgs/msg/DiagnosticArray` | État de la liaison avec Pepper | `connexion_robot` → `securite_robot` |
| `/robot/arret_urgence` | `std_msgs/msg/Bool` | Arrêt d'urgence (true = tout s'arrête) | `securite_robot` → `gestionnaire_navigation`, `gestionnaire_visite` |
| `/vision/visiteur` | `pepper_interfaces/msg/Visiteur` | Un visiteur est présent (distance, angle) | `detection_visiteur` → `gestionnaire_visite`, `geste` |
| `/vision/oeuvre` | `pepper_interfaces/msg/OeuvreDetectee` | Œuvre reconnue (code-barres, identifiant, position) | `reconnaissance_oeuvre` → `localisation`, `gestionnaire_visite` |
| `/navigation/carte` | `nav_msgs/msg/OccupancyGrid` | Carte du musée | `cartographie` → `localisation`, `gestionnaire_navigation` |
| `/navigation/pose` | `geometry_msgs/msg/PoseWithCovarianceStamped` | Position du robot dans la carte | `localisation` → `cartographie`, `gestionnaire_navigation` |
| `/navigation/etat` | `pepper_interfaces/msg/EtatNavigation` | Avancement du déplacement (en route, arrivé, bloqué, échec) | `gestionnaire_navigation` → `gestionnaire_visite`, `serveur_tablette` |
| `/tablette/entree_visiteur` | `pepper_interfaces/msg/EntreeVisiteur` | Bouton touché ou texte saisi sur la tablette | `serveur_tablette` → `comprehension_visiteur` |
| `/dialogue/intention` | `pepper_interfaces/msg/IntentionVisiteur` | Ce que veut le visiteur (œuvre, toilettes, question, suivant, fin) | `comprehension_visiteur` → `gestionnaire_visite` |
| `/dialogue/geste` | `pepper_interfaces/msg/CommandeGeste` | Geste demandé (pointer un tableau, regarder le visiteur) | `gestionnaire_visite` → `geste` |
| `/mission/etat` | `pepper_interfaces/msg/EtatMission` | Étape de la visite (accueil, guidage, présentation…) et cible | `gestionnaire_visite` → `comprehension_visiteur`, `serveur_tablette` |

### Services et actions (client → serveur)

| Nom | Type | Genre | Rôle | Client → serveur |
|---|---|---|---|---|
| `/navigation/naviguer_vers_poi` | `pepper_interfaces/action/NaviguerVersPoi` | action | Aller vers une œuvre ou une zone (toilettes, sortie) | `gestionnaire_visite` → `gestionnaire_navigation` |
| `/navigation/obtenir_poi` | `pepper_interfaces/srv/ObtenirPoi` | service | Retrouver un point d'intérêt (œuvre, toilettes, sortie…) | `gestionnaire_navigation`, `gestionnaire_visite`, `description_oeuvre` → `cartographie` |
| `/navigation/lister_pois` | `pepper_interfaces/srv/ListerPois` | service | Lister les points d'intérêt | `gestionnaire_visite`, `serveur_tablette` → `cartographie` |
| `/dialogue/decrire_oeuvre` | `pepper_interfaces/srv/DecrireOeuvre` | service | Obtenir la description d'une œuvre | `gestionnaire_visite` → `description_oeuvre` |
| `/dialogue/repondre_question` | `pepper_interfaces/srv/RepondreQuestion` | service | Répondre à une question sur l'œuvre | `gestionnaire_visite` → `description_oeuvre` |
| `/tablette/afficher` | `pepper_interfaces/srv/AfficherContenu` | service | Afficher une page sur la tablette | `gestionnaire_visite` → `serveur_tablette` |

### Hors ROS 2

`serveur_tablette` ↔ Tablette de Pepper (navigateur) : pages web servies en HTTP + WebSocket ; les touchers du visiteur deviennent `/tablette/entree_visiteur`.

## Nœuds

| Nœud | Partie | Rôle |
|---|---|---|
| `connexion_robot` | 1. Robot | Liaison entre Pepper (driver NAOqi) et ROS 2, état de la connexion |
| `securite_robot` | 1. Robot | Surveille le robot et déclenche l'arrêt d'urgence (vitesse nulle) |
| `detection_visiteur` | 2. Vision | Détecte la présence d'un visiteur dans l'image |
| `reconnaissance_oeuvre` | 2. Vision | Reconnaît l'œuvre en face du robot (code-barres, image) |
| `cartographie` | 3. Navigation | Carte du musée et registre des points d'intérêt |
| `localisation` | 3. Navigation | Position du robot dans la carte, recalée par les œuvres reconnues |
| `gestionnaire_navigation` | 3. Navigation | Planifie, envoie la cible au robot, évite les obstacles, signale l'arrivée |
| `gestionnaire_visite` | 4. Dialogue | Chef d'orchestre de la visite : accueil, guidage, vérification, présentation, retour |
| `comprehension_visiteur` | 4. Dialogue | Comprend ce que veut le visiteur |
| `description_oeuvre` | 4. Dialogue | Décrit les œuvres et répond aux questions |
| `geste` | 4. Dialogue | Pointe vers un tableau, regarde le visiteur, active et relâche les moteurs |
| `serveur_tablette` | 4. Dialogue | Pages web de la tablette et touchers du visiteur |

## Scénario type

1. **Vision** : `detection_visiteur` publie `/vision/visiteur` → **Dialogue** (`gestionnaire_visite`) accueille le visiteur avec `/text_to_speech` et affiche le choix sur la tablette.
2. Le visiteur choisit un tableau ou une zone : `/tablette/entree_visiteur` → `/dialogue/intention`.
3. **Dialogue** appelle l'action `/navigation/naviguer_vers_poi` ; **Navigation** envoie `/move_base_simple/goal` (ou `/cmd_vel`) au **Robot** et publie `/navigation/etat`.
4. À l'arrivée, **Vision** publie `/vision/oeuvre` : **Dialogue** vérifie l'œuvre, appelle `/dialogue/decrire_oeuvre`, parle (`/text_to_speech`) et pointe le tableau (`/dialogue/geste` → `/pepper_robot/pose/joint_angles`).
5. Questions du visiteur : `/tablette/entree_visiteur` → `/dialogue/repondre_question`. Puis tableau suivant ou retour à l'accueil.
6. À tout moment, `/robot/arret_urgence` stoppe la navigation et la visite.

Deux modes de déplacement, réglés dans `navigation.yaml` : **but** (`/move_base_simple/goal`, le robot gère les vitesses) ou **vitesse** (`/cmd_vel` calculé par `gestionnaire_navigation` avec A* et DWA).

## Arborescence

- `src/pepper_robot/` : connexion à Pepper et sécurité
- `src/pepper_vision/` : détection de visiteur, reconnaissance d'œuvre, `modeles/`
- `src/pepper_navigation/` : carte, localisation, navigation, `maps/`, `data/pois.yaml`
- `src/pepper_dialogue/` : visite, compréhension, description, gestes, tablette (`web/`), `modeles/`, `data/`
- `src/pepper_interfaces/` : messages, services, actions
- `src/pepper_lancement/` : lancement et noms de topics
- `docs/`, `tests/integration/`, `scripts/`, `pepperoni.repos` (dépendances externes : driver Pepper, `pepper_driver_ext_msgs2`)
