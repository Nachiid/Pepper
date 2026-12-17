# Pepperoni : Pepper, robot guide de musée (ROS 2)

Pepper accueille le visiteur, le guide vers un tableau ou une zone (toilettes, sortie), vérifie le code-barres de l'œuvre, décrit l'œuvre (parole, geste, tablette), répond aux questions, puis retourne à l'accueil.

Le projet tourne sous **ROS 2**. Ce dépôt est un **gabarit** : tous les fichiers sont vides, ce README décrit l'architecture et **toutes les liaisons ROS 2** (nœud → topic → nœud). L'architecture s'inspire d'[Autoware](https://docs.autoware.org/main/design/autoware-architecture-v1/#high-level-architecture-design) (Sensing, Map, Localization, Perception, Planning, Control, Vehicle Interface, System).

## Vue d'ensemble

```mermaid
flowchart LR
  Pepper[["Robot Pepper (topics réels)"]]
  TabletteWeb[["Tablette de Pepper (navigateur)"]]
  IR["pepper_interface_robot<br/>Interface robot"]
  PER["pepper_perception<br/>Perception"]
  MAP["pepper_cartographie<br/>Carte"]
  LOC["pepper_localisation<br/>Localisation"]
  NAV["pepper_navigation<br/>Navigation"]
  DIA["pepper_dialogue<br/>Dialogue"]
  GES["pepper_gestes<br/>Gestes"]
  TAB["pepper_tablette<br/>Tablette"]
  SUP["pepper_superviseur<br/>Superviseur + santé"]
  Pepper -->|"/odom, /joint_states, /laser/srd_front/scan, /pepper_robot/camera/front/image_raw"| IR
  Pepper -->|"/tf, /tf_static"| LOC
  Pepper -->|"/tf, /tf_static"| PER
  Pepper -->|"/tf, /tf_static"| GES
  IR -->|"/cmd_vel, /move_base_simple/goal"| Pepper
  IR -->|"/text_to_speech"| Pepper
  IR -->|"/pepper_robot/pose/joint_angles, /pepper_robot/pose/joint_stiffness"| Pepper
  IR -->|"/capteurs/camera_frontale, /capteurs/laser"| PER
  IR -->|"/capteurs/laser, /capteurs/odometrie"| LOC
  IR -->|"/capteurs/laser, /capteurs/odometrie"| MAP
  IR -->|"/capteurs/etat_articulations"| GES
  IR -->|"/diagnostics"| SUP
  LOC -->|"/diagnostics"| SUP
  NAV -->|"/diagnostics"| SUP
  MAP -->|"/carte"| LOC
  MAP -->|"/carte"| NAV
  LOC -->|"/localisation/pose"| MAP
  LOC -->|"/localisation/pose"| NAV
  LOC -->|"/localisation/pose"| GES
  PER -->|"/perception/code_barres"| LOC
  PER -->|"/perception/obstacles"| NAV
  PER -->|"/perception/visiteur, /perception/code_barres"| SUP
  PER -->|"/perception/visiteur"| GES
  NAV -->|"/navigation/but, /navigation/cmd_vel_securise"| IR
  NAV -->|"/navigation/etat"| SUP
  NAV -->|"/navigation/etat"| TAB
  SUP -->|"action /navigation/naviguer_vers_poi"| NAV
  SUP -->|"action /gestes/pointer_vers"| GES
  SUP -->|"/mission/etat, services /dialogue/dire et /dialogue/decrire_oeuvre"| DIA
  SUP -->|"/mission/etat, service /tablette/afficher"| TAB
  SUP -->|"/systeme/arret_urgence"| NAV
  SUP -->|"/systeme/arret_urgence"| IR
  DIA -->|"/dialogue/parole"| IR
  DIA -->|"/dialogue/intention"| SUP
  TAB -->|"/tablette/entree_visiteur"| DIA
  GES -->|"/animation/commande_articulations, /animation/raideur"| IR
  MAP -.->|"services /cartographie/obtenir_poi, lister_pois, sauvegarder_poi"| NAV
  MAP -.->|"services /cartographie/obtenir_poi, lister_pois"| SUP
  MAP -.->|"services /cartographie/obtenir_poi, lister_pois"| DIA
  MAP -.->|"service /cartographie/lister_pois"| TAB
  TAB <-->|"HTTP + WebSocket"| TabletteWeb
```

Traits pleins : topics. Traits pointillés : services et actions.

## Architecture en couches

| Couche | Paquet | Nœuds | Équivalent Autoware |
|---|---|---|---|
| Interface robot | `pepper_interface_robot` | `adaptateur_capteurs`, `adaptateur_mouvement`, `adaptateur_parole`, `adaptateur_animation` | Sensing + Vehicle Interface |
| Perception | `pepper_perception` | `detecteur_visiteur`, `lecteur_code_barres`, `detecteur_obstacles` | Perception |
| Carte | `pepper_cartographie` | `cartographe_occupation`, `registre_poi` | Map |
| Localisation | `pepper_localisation` | `localisation` | Localization |
| Navigation | `pepper_navigation` | `gestionnaire_navigation`, `planificateur_global`, `suiveur_trajectoire`, `evitement_obstacles`, `exploration` | Planning + Control |
| Interaction | `pepper_dialogue` | `gestionnaire_dialogue`, `descripteur_oeuvre` | HMI / API |
| Interaction | `pepper_gestes` | `geste` | HMI / API |
| Interaction | `pepper_tablette` | `serveur_tablette` | HMI / API |
| Décision et sûreté | `pepper_superviseur` | `superviseur_guide`, `moniteur_sante` | System |
| Contrats | `pepper_interfaces` | messages, services, actions | Interfaces |
| Lancement | `pepper_lancement` | launch, topics.yaml, robot.yaml | Launch |
| Côté robot | `robot_pepper` | driver Pepper (NAOqi) | Vehicle |

## Liaison avec le robot Pepper (topics réels)

Seul `pepper_interface_robot` lit et écrit les topics du robot, **sauf `/tf` et `/tf_static`** (repères partagés, lus avec tf2 ; `localisation` y publie aussi le repère `map → odom`). Tous les autres paquets sont en ROS 2 pur : changer de robot ne change que cet interface.

### Capteurs : Pepper → ROS 2

| Topic | Type de message | Rôle | Lu par |
|---|---|---|---|
| `/tf` | `tf2_msgs/msg/TFMessage` | Géométrie 3D : position de chaque partie du corps (tête, caméras, mains, base) les unes par rapport aux autres | `detecteur_visiteur`, `lecteur_code_barres`, `localisation`, `geste` |
| `/tf_static` | `tf2_msgs/msg/TFMessage` | Même chose pour les repères fixes du corps (ne change pas dans le temps) | `localisation` |
| `/odom` | `nav_msgs/msg/Odometry` | Localisation relative : de combien le robot a avancé et tourné depuis son départ | `adaptateur_capteurs` |
| `/joint_states` | `sensor_msgs/msg/JointState` | Angle réel de chaque moteur : position exacte des bras et de la tête | `adaptateur_capteurs` |
| `/laser/srd_front/scan` | `sensor_msgs/msg/LaserScan` | Distances devant le robot : évitement d'obstacles | `adaptateur_capteurs` |
| `/pepper_robot/camera/front/image_raw` | `sensor_msgs/msg/Image` | Flux vidéo de la caméra frontale : visages, objets, codes-barres | `adaptateur_capteurs` |

### Actionneurs : ROS 2 → Pepper

| Topic | Type de message | Rôle | Publié par |
|---|---|---|---|
| `/cmd_vel` | `geometry_msgs/msg/Twist` | Déplacer le robot : vitesse linéaire (x, y) et rotation (z) | `adaptateur_mouvement` |
| `/text_to_speech` | `std_msgs/msg/String` | Faire parler Pepper : phrase prononcée immédiatement | `adaptateur_parole` |
| `/pepper_robot/pose/joint_angles` | `pepper_driver_ext_msgs2/msg/JointAnglesWithSpeed` | Bouger la tête (HeadYaw, HeadPitch) et les bras, vitesse contrôlée | `adaptateur_animation` |
| `/pepper_robot/pose/joint_stiffness` | `sensor_msgs/msg/JointState` | Verrouiller (1.0) ou relâcher (0.0) les moteurs | `adaptateur_animation` |
| `/move_base_simple/goal` | `geometry_msgs/msg/PoseStamped` | Navigation autonome : cible (x, y, θ) à atteindre sans gérer les vitesses | `adaptateur_mouvement` |

## Topics internes (émetteur → abonnés)

Les types `pepper_interfaces/...` sont définis dans `src/pepper_interfaces`.

### Capteurs normalisés

| Topic | Type | Contenu | Émetteur → abonnés |
|---|---|---|---|
| `/capteurs/odometrie` | `nav_msgs/msg/Odometry` | Odométrie normalisée (horodatage, repères) | `adaptateur_capteurs` → `cartographe_occupation`, `localisation` |
| `/capteurs/etat_articulations` | `sensor_msgs/msg/JointState` | Angles des moteurs normalisés | `adaptateur_capteurs` → `geste` |
| `/capteurs/laser` | `sensor_msgs/msg/LaserScan` | Scan laser normalisé | `adaptateur_capteurs` → `detecteur_obstacles`, `cartographe_occupation`, `localisation` |
| `/capteurs/camera_frontale` | `sensor_msgs/msg/Image` | Image de la caméra frontale normalisée | `adaptateur_capteurs` → `detecteur_visiteur`, `lecteur_code_barres` |

### Carte et localisation

| Topic | Type | Contenu | Émetteur → abonnés |
|---|---|---|---|
| `/carte` | `nav_msgs/msg/OccupancyGrid` | Grille d'occupation du musée | `cartographe_occupation` → `localisation`, `planificateur_global`, `exploration` |
| `/localisation/pose` | `geometry_msgs/msg/PoseWithCovarianceStamped` | Position du robot dans la carte | `localisation` → `cartographe_occupation`, `gestionnaire_navigation`, `planificateur_global`, `suiveur_trajectoire`, `exploration`, `geste` |

### Perception

| Topic | Type | Contenu | Émetteur → abonnés |
|---|---|---|---|
| `/perception/visiteur` | `pepper_interfaces/msg/Visiteur` | Un visiteur est présent (distance, angle) | `detecteur_visiteur` → `geste`, `superviseur_guide` |
| `/perception/code_barres` | `pepper_interfaces/msg/CodeBarres` | Code-barres d'une œuvre lu (code, pose) | `lecteur_code_barres` → `localisation`, `exploration`, `superviseur_guide` |
| `/perception/obstacles` | `pepper_interfaces/msg/TableauObstacles` | Obstacles proches (position, rayon) | `detecteur_obstacles` → `gestionnaire_navigation`, `evitement_obstacles` |

### Navigation

| Topic | Type | Contenu | Émetteur → abonnés |
|---|---|---|---|
| `/navigation/but` | `geometry_msgs/msg/PoseStamped` | Cible (x, y, θ) à atteindre (mode but) | `gestionnaire_navigation`, `exploration` → `adaptateur_mouvement` |
| `/navigation/chemin` | `nav_msgs/msg/Path` | Chemin calculé par A* (mode vitesse) | `planificateur_global` → `suiveur_trajectoire` |
| `/navigation/cmd_vel_brut` | `geometry_msgs/msg/Twist` | Vitesse demandée pour suivre le chemin | `suiveur_trajectoire` → `evitement_obstacles` |
| `/navigation/cmd_vel_securise` | `geometry_msgs/msg/Twist` | Vitesse après évitement d'obstacles (DWA) | `evitement_obstacles` → `adaptateur_mouvement` |
| `/navigation/etat` | `pepper_interfaces/msg/EtatNavigation` | État de la navigation (PLANIFICATION, EXECUTION, EVITEMENT, ECHEC…) | `gestionnaire_navigation`, `exploration` → `serveur_tablette`, `superviseur_guide` |

### Dialogue, tablette, mission

| Topic | Type | Contenu | Émetteur → abonnés |
|---|---|---|---|
| `/tablette/entree_visiteur` | `pepper_interfaces/msg/EntreeVisiteur` | Bouton touché ou texte saisi par le visiteur sur la tablette | `serveur_tablette` → `gestionnaire_dialogue` |
| `/dialogue/intention` | `pepper_interfaces/msg/IntentionVisiteur` | Intention comprise (choisir œuvre, toilettes, question, suivant, fin) | `gestionnaire_dialogue` → `superviseur_guide` |
| `/dialogue/parole` | `std_msgs/msg/String` | Phrase à faire prononcer par Pepper | `gestionnaire_dialogue` → `adaptateur_parole` |
| `/mission/etat` | `pepper_interfaces/msg/EtatMission` | État de la mission (ACCUEIL, GUIDAGE…) et cible en cours | `superviseur_guide` → `gestionnaire_dialogue`, `serveur_tablette` |

### Animation

| Topic | Type | Contenu | Émetteur → abonnés |
|---|---|---|---|
| `/animation/commande_articulations` | `pepper_interfaces/msg/CommandeArticulations` | Angles cibles et vitesse pour la tête et les bras | `geste` → `adaptateur_animation` |
| `/animation/raideur` | `sensor_msgs/msg/JointState` | Raideur des moteurs (0.0 mou, 1.0 rigide) | `geste` → `adaptateur_animation` |

### Système et sûreté

| Topic | Type | Contenu | Émetteur → abonnés |
|---|---|---|---|
| `/diagnostics` | `diagnostic_msgs/msg/DiagnosticArray` | État de santé de chaque nœud | `adaptateur_capteurs`, `adaptateur_mouvement`, `adaptateur_parole`, `adaptateur_animation`, `localisation`, `gestionnaire_navigation` → `moniteur_sante` |
| `/systeme/arret_urgence` | `std_msgs/msg/Bool` | Arrêt d'urgence (true = tout s'arrête) | `moniteur_sante` → `adaptateur_mouvement`, `evitement_obstacles`, `superviseur_guide` |

## Services et actions (client → serveur)

| Nom | Type | Genre | Rôle | Client → serveur |
|---|---|---|---|---|
| `/navigation/naviguer_vers_poi` | `pepper_interfaces/action/NaviguerVersPoi` | action | Aller vers une œuvre ou une zone (toilettes, sortie) | `superviseur_guide` → `gestionnaire_navigation` |
| `/navigation/calculer_chemin` | `nav_msgs/srv/GetPlan` | service | Calculer un chemin A* entre deux poses | `gestionnaire_navigation`, `exploration` → `planificateur_global` |
| `/navigation/lancer_ronde` | `std_srvs/srv/Trigger` | service | Démarrer la ronde d'apprentissage des œuvres | `superviseur_guide` → `exploration` |
| `/gestes/pointer_vers` | `pepper_interfaces/action/PointerVers` | action | Pointer du bras vers un tableau | `superviseur_guide` → `geste` |
| `/cartographie/obtenir_poi` | `pepper_interfaces/srv/ObtenirPoi` | service | Retrouver un point d'intérêt par son id | `gestionnaire_navigation`, `descripteur_oeuvre`, `superviseur_guide` → `registre_poi` |
| `/cartographie/lister_pois` | `pepper_interfaces/srv/ListerPois` | service | Lister les points d'intérêt (par type) | `serveur_tablette`, `superviseur_guide` → `registre_poi` |
| `/cartographie/sauvegarder_poi` | `pepper_interfaces/srv/SauvegarderPoi` | service | Enregistrer un nouveau point d'intérêt | `exploration` → `registre_poi` |
| `/dialogue/dire` | `pepper_interfaces/srv/Dire` | service | Faire dire une phrase à Pepper | `superviseur_guide` → `gestionnaire_dialogue` |
| `/dialogue/decrire_oeuvre` | `pepper_interfaces/srv/DecrireOeuvre` | service | Obtenir le texte de description d'une œuvre | `superviseur_guide` → `descripteur_oeuvre` |
| `/dialogue/repondre_question` | `pepper_interfaces/srv/RepondreQuestion` | service | Répondre à une question sur l'œuvre en cours | `gestionnaire_dialogue` → `descripteur_oeuvre` |
| `/tablette/afficher` | `pepper_interfaces/srv/AfficherContenu` | service | Afficher une page sur la tablette | `superviseur_guide` → `serveur_tablette` |

## Liaison hors ROS 2

- `serveur_tablette` ↔ Tablette Pepper (navigateur) : pages web de `pepper_tablette/web` servies en HTTP + WebSocket ; les touchers du visiteur remontent par ce canal et deviennent `/tablette/entree_visiteur`.

## Nœuds

| Nœud | Paquet | Rôle |
|---|---|---|
| `adaptateur_capteurs` | `pepper_interface_robot` | Lit les capteurs réels du robot, normalise horodatage et repères, republie en /capteurs/* |
| `adaptateur_mouvement` | `pepper_interface_robot` | Seul nœud qui fait rouler Pepper : /cmd_vel (mode vitesse) ou /move_base_simple/goal (mode but), vitesse nulle si arrêt d'urgence |
| `adaptateur_parole` | `pepper_interface_robot` | Transmet les phrases à prononcer au robot |
| `adaptateur_animation` | `pepper_interface_robot` | Traduit les commandes d'articulations en messages du robot (angles + raideur) |
| `detecteur_visiteur` | `pepper_perception` | Détecte la présence, la distance et l'angle d'un visiteur dans l'image |
| `lecteur_code_barres` | `pepper_perception` | Lit le code-barres d'une œuvre dans l'image et estime sa pose |
| `detecteur_obstacles` | `pepper_perception` | Transforme le scan laser en liste d'obstacles proches |
| `cartographe_occupation` | `pepper_cartographie` | Construit la grille d'occupation du musée |
| `registre_poi` | `pepper_cartographie` | Registre des points d'intérêt (œuvres, toilettes, sortie, accueil) et des descriptions d'œuvres |
| `localisation` | `pepper_localisation` | Estime la pose dans la carte (laser + odométrie), recalée par les codes-barres ; publie map → odom |
| `gestionnaire_navigation` | `pepper_navigation` | Serveur d'action NaviguerVersPoi : planifie, envoie la cible, surveille l'arrivée, replanifie, échoue proprement |
| `planificateur_global` | `pepper_navigation` | Planificateur global A* sur la grille d'occupation |
| `suiveur_trajectoire` | `pepper_navigation` | Suit le chemin et produit une vitesse brute (mode vitesse) |
| `evitement_obstacles` | `pepper_navigation` | Évitement local DWA : filtre la vitesse selon les obstacles et l'arrêt d'urgence |
| `exploration` | `pepper_navigation` | Ronde d'apprentissage (mode ADMIN, mise à jour) : parcourt le musée, découvre les œuvres, enregistre les POI |
| `gestionnaire_dialogue` | `pepper_dialogue` | Comprend l'intention du visiteur, répond aux questions, fait parler Pepper |
| `descripteur_oeuvre` | `pepper_dialogue` | Décrit une œuvre et répond aux questions du visiteur à partir de la base des œuvres |
| `geste` | `pepper_gestes` | Pointe vers un tableau, regarde le visiteur, active et relâche les moteurs |
| `serveur_tablette` | `pepper_tablette` | Sert les pages web de la tablette et remonte les choix tactiles du visiteur |
| `superviseur_guide` | `pepper_superviseur` | Cerveau de la mission : machine à états ATTENTE → ACCUEIL → … → RETOUR |
| `moniteur_sante` | `pepper_superviseur` | Agrège les diagnostics et déclenche l'arrêt d'urgence |

Modules internes (pas des nœuds) : `correcteur_reperes` (localisation), `astar` et `dwa` (navigation), `analyseur_intention` (dialogue), `geometrie_pointage` (gestes), `machine_etats_mission` et `mode_admin` (superviseur).

## Deux modes de navigation (paramètre `mode_navigation` de `navigation.yaml`)

- **but** : `gestionnaire_navigation` publie `/navigation/but` ; `adaptateur_mouvement` le transmet à `/move_base_simple/goal` et le robot gère les vitesses. `planificateur_global` (`/navigation/calculer_chemin`) sert à vérifier que la cible est atteignable.
- **vitesse** : `planificateur_global` publie `/navigation/chemin` → `suiveur_trajectoire` publie `/navigation/cmd_vel_brut` → `evitement_obstacles` publie `/navigation/cmd_vel_securise` → `adaptateur_mouvement` publie `/cmd_vel`.

Un seul mode est actif à la fois. Dans les deux modes, `/systeme/arret_urgence` force une vitesse nulle sur `/cmd_vel` dans `adaptateur_mouvement`.

## Scénario type : visite d'un tableau

1. `detecteur_visiteur` publie `/perception/visiteur` → `superviseur_guide` (ATTENTE → ACCUEIL).
2. `superviseur_guide` appelle `/dialogue/dire` ; `gestionnaire_dialogue` publie `/dialogue/parole` ; `adaptateur_parole` publie `/text_to_speech`.
3. `superviseur_guide` appelle `/tablette/afficher` ; le visiteur touche un tableau ; `serveur_tablette` publie `/tablette/entree_visiteur` ; `gestionnaire_dialogue` publie `/dialogue/intention`.
4. `superviseur_guide` appelle `/cartographie/obtenir_poi` puis l'action `/navigation/naviguer_vers_poi` ; `gestionnaire_navigation` envoie la cible (`/navigation/but` ou chemin + vitesses) ; `adaptateur_mouvement` publie `/move_base_simple/goal` ou `/cmd_vel`.
5. `lecteur_code_barres` publie `/perception/code_barres` ; `superviseur_guide` compare au tableau attendu (VERIFICATION). Si différent : `/navigation/lancer_ronde` puis nouveau chemin (MISE_A_JOUR).
6. `superviseur_guide` appelle `/dialogue/decrire_oeuvre` puis `/dialogue/dire` (PRESENTATION) et l'action `/gestes/pointer_vers` ; `geste` publie `/animation/raideur` et `/animation/commande_articulations` ; `adaptateur_animation` publie `/pepper_robot/pose/joint_stiffness` et `/pepper_robot/pose/joint_angles`.
7. Questions du visiteur : `/tablette/entree_visiteur` → `gestionnaire_dialogue` → `/dialogue/repondre_question` (`descripteur_oeuvre`) → `/dialogue/parole`.
8. Tableau suivant (GUIDAGE) ou fin : retour à l'accueil (RETOUR → ATTENTE).

Zone (toilettes, sortie) : GUIDAGE → CHOIX ou RETOUR, sans vérification ni présentation.

## Machine à états

- **Mission** (`superviseur_guide`) : ATTENTE → ACCUEIL → CHOIX → GUIDAGE → VERIFICATION → PRESENTATION → QUESTIONS → (GUIDAGE suivant | RETOUR → ATTENTE). Code-barres différent : MISE_A_JOUR → GUIDAGE. Mode ADMIN : ronde d'apprentissage des œuvres puis retour à la position initiale.
- **Navigation** (`gestionnaire_navigation`) : EN_ATTENTE → PLANIFICATION → EXECUTION ↔ EVITEMENT ; blocage → replanification ; aucun chemin → ECHEC.

## Arborescence

- `src/` : paquets ROS 2, un par couche (tableau ci-dessus)
- `src/pepper_interfaces/` : messages, services et actions
- `src/pepper_lancement/` : fichiers de lancement, `topics.yaml` (noms de topics), `robot.yaml` (connexion au robot)
- `robot_pepper/` : configuration et lancement du driver Pepper
- `pepperoni.repos` : dépendances externes (driver Pepper, `pepper_driver_ext_msgs2`)
- `docs/` : architecture, liaisons, machine à états, scénarios
- `tests/integration/` : scénarios de bout en bout (visite, toilettes, tableau introuvable)
- `scripts/` : installation, démo, enregistrement de bag
