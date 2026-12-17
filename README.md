# Pepperoni : Pepper, robot guide de musée (ROS 2)

Pepper accueille le visiteur, le guide vers un tableau ou une zone (toilettes, sortie), vérifie le code-barres de l'œuvre, présente l'œuvre (parole, geste, tablette), répond aux questions, puis retourne à l'accueil.

Le projet tourne sous **ROS 2**. Le robot **Pepper** (NAOqi, ROS 1) est relié à ROS 2 par **ros1_bridge** : seul le paquet `pepper_interface_robot` lit et écrit les topics du pont (`/pont/*`). Tous les autres paquets sont en ROS 2 pur (transférabilité vers un autre robot).

L'architecture est inspirée de celle d'Autoware (couches Sensing, Map, Localization, Perception, Planning, Control, Vehicle Interface, System).

## Architecture en couches

| Couche | Paquet | Équivalent Autoware | Nœuds |
|---|---|---|---|
| Interface robot | `pepper_interface_robot` | Sensing + Vehicle Interface | adaptateur_capteurs, adaptateur_mouvement, adaptateur_memoire, vie_autonome, adaptateur_animation |
| Perception | `pepper_perception` | Perception | detecteur_visiteur, lecteur_code_barres, detecteur_obstacles |
| Carte | `pepper_cartographie` | Map | cartographe_occupation, registre_poi |
| Localisation | `pepper_localisation` | Localization | localisation (+ correcteur_reperes) |
| Navigation | `pepper_navigation` | Planning + Control | gestionnaire_navigation, planificateur_global (A*), suiveur_trajectoire, evitement_obstacles (DWA), exploration |
| Interaction | `pepper_dialogue`, `pepper_gestes`, `pepper_tablette` | HMI / API | gestionnaire_dialogue, geste, serveur_tablette |
| Décision et sûreté | `pepper_superviseur` | System | superviseur_guide, moniteur_sante |
| Contrats | `pepper_interfaces` | Interfaces | msg, srv, action |
| Lancement | `pepper_lancement` | Launch | launch, topics.yaml, pont.yaml |
| Côté robot | `robot_pepper_ros1` | Vehicle | pilote naoqi_driver (ROS 1) |

## Liaison avec le robot Pepper (pont ros1_bridge)

```
Pepper (NAOqi) <-> naoqi_driver (ROS 1) <-> ros1_bridge <-> /pont/* (ROS 2) <-> pepper_interface_robot <-> reste du système
```

Les topics `/pont/*` sont les topics **bruts** du robot, vus côté ROS 2. Les adaptateurs les normalisent (horodatage, repères, QoS) et republient sur `/pepper/*`, `/memoire/*`, etc.

### Topics du pont (robot ↔ ROS 2)

| Topic | Type | Émetteur → abonnés |
|---|---|---|
| `/pont/camera/front/image_raw` | sensor_msgs/Image | Pepper (NAOqi, ROS 1) via ros1_bridge → adaptateur_capteurs |
| `/pont/camera/depth/image_raw` | sensor_msgs/Image | Pepper (NAOqi, ROS 1) via ros1_bridge → adaptateur_capteurs |
| `/pont/laser` | sensor_msgs/LaserScan | Pepper (NAOqi, ROS 1) via ros1_bridge → adaptateur_capteurs |
| `/pont/sonar` | sensor_msgs/Range | Pepper (NAOqi, ROS 1) via ros1_bridge → adaptateur_capteurs |
| `/pont/odom` | nav_msgs/Odometry | Pepper (NAOqi, ROS 1) via ros1_bridge → adaptateur_capteurs |
| `/pont/memoire/evenements` | std_msgs/String (type pilote à vérifier) | Pepper (NAOqi, ROS 1) via ros1_bridge → adaptateur_memoire |
| `/pont/cmd_vel` | geometry_msgs/Twist | adaptateur_mouvement → Pepper (NAOqi, ROS 1) via ros1_bridge |
| `/pont/joint_angles` | naoqi_bridge_msgs/JointAnglesWithSpeed (à vérifier) | adaptateur_animation → Pepper (NAOqi, ROS 1) via ros1_bridge |

### Services du pont (robot ↔ ROS 2)

| Nom | Type | Genre | Client → serveur |
|---|---|---|---|
| `/pont/memoire/get_memory_string` | type pilote (à vérifier) | service | adaptateur_memoire → Pepper (NAOqi, ROS 1) via ros1_bridge |
| `/pont/memoire/set_memory_string` | type pilote (à vérifier) | service | adaptateur_memoire → Pepper (NAOqi, ROS 1) via ros1_bridge |
| `/pont/memoire/manage_data_stream` | type pilote (à vérifier) | service | adaptateur_memoire → Pepper (NAOqi, ROS 1) via ros1_bridge |
| `/pont/set_autonomous_life_level` | type pilote (à vérifier) | service | vie_autonome → Pepper (NAOqi, ROS 1) via ros1_bridge |

Les types marqués « à vérifier » dépendent du pilote NAOqi installé : à confirmer sur le robot avec `ros2 topic list -t` et `ros2 service list -t`.

### Liaison hors ROS 2

- `serveur_tablette` ↔ tablette de Pepper : les pages web de `pepper_tablette/web` sont servies en HTTP/WebSocket ; les choix tactiles remontent par le même canal puis deviennent `/dialogue/intention`.

## Topics internes (émetteur → abonnés)

Les types sans préfixe de paquet viennent de `pepper_interfaces`.

| Topic | Type | Émetteur → abonnés |
|---|---|---|
| `/pepper/camera/front/image_raw` | sensor_msgs/Image | adaptateur_capteurs → detecteur_visiteur, lecteur_code_barres |
| `/pepper/camera/depth/image_raw` | sensor_msgs/Image | adaptateur_capteurs → detecteur_obstacles |
| `/pepper/laser` | sensor_msgs/LaserScan | adaptateur_capteurs → cartographe_occupation, localisation, detecteur_obstacles |
| `/pepper/sonar` | sensor_msgs/Range | adaptateur_capteurs → detecteur_obstacles |
| `/pepper/odom` | nav_msgs/Odometry | adaptateur_capteurs → localisation, cartographe_occupation |
| `/carte` | nav_msgs/OccupancyGrid | cartographe_occupation → localisation, planificateur_global, exploration |
| `/localisation/pose` | geometry_msgs/PoseWithCovarianceStamped | localisation → cartographe_occupation, planificateur_global, suiveur_trajectoire, exploration, geste |
| `/perception/visiteur` | Visiteur | detecteur_visiteur → superviseur_guide |
| `/perception/code_barres` | CodeBarres | lecteur_code_barres → superviseur_guide, localisation, exploration |
| `/perception/obstacles` | TableauObstacles | detecteur_obstacles → evitement_obstacles |
| `/navigation/chemin` | nav_msgs/Path | planificateur_global → suiveur_trajectoire |
| `/navigation/cmd_vel_brut` | geometry_msgs/Twist | suiveur_trajectoire → evitement_obstacles |
| `/cmd_vel` | geometry_msgs/Twist | evitement_obstacles → adaptateur_mouvement |
| `/navigation/etat` | EtatNavigation | gestionnaire_navigation, exploration → superviseur_guide, serveur_tablette |
| `/dialogue/intention` | IntentionVisiteur | gestionnaire_dialogue, serveur_tablette → superviseur_guide |
| `/mission/etat` | EtatMission | superviseur_guide → gestionnaire_dialogue, serveur_tablette |
| `/memoire/evenements` | std_msgs/String | adaptateur_memoire → gestionnaire_dialogue |
| `/animation/commande_articulations` | naoqi_bridge_msgs/JointAnglesWithSpeed (à vérifier) | geste → adaptateur_animation |
| `/diagnostics` | diagnostic_msgs/DiagnosticArray | adaptateur_capteurs, adaptateur_mouvement, adaptateur_memoire, vie_autonome, adaptateur_animation, localisation, gestionnaire_navigation → moniteur_sante |
| `/systeme/arret_urgence` | std_msgs/Bool | moniteur_sante → evitement_obstacles, superviseur_guide |

## Services et actions (client → serveur)

| Nom | Type | Genre | Client → serveur |
|---|---|---|---|
| `/navigation/naviguer_vers_poi` | action NaviguerVersPoi | action | superviseur_guide → gestionnaire_navigation |
| `/navigation/calculer_chemin` | nav_msgs/GetPlan | service | gestionnaire_navigation, exploration → planificateur_global |
| `/navigation/lancer_ronde` | std_srvs/Trigger | service | superviseur_guide → exploration |
| `/gestes/pointer_vers` | action PointerVers | action | superviseur_guide → geste |
| `/cartographie/obtenir_poi` | ObtenirPoi | service | superviseur_guide, gestionnaire_navigation → registre_poi |
| `/cartographie/lister_pois` | ListerPois | service | serveur_tablette, superviseur_guide → registre_poi |
| `/cartographie/sauvegarder_poi` | SauvegarderPoi | service | exploration → registre_poi |
| `/dialogue/dire` | Dire | service | superviseur_guide → gestionnaire_dialogue |
| `/dialogue/definir_sujet` | DefinirSujetDialogue | service | superviseur_guide → gestionnaire_dialogue |
| `/tablette/afficher` | AfficherContenu | service | superviseur_guide → serveur_tablette |
| `/memoire/lire_chaine` | type pilote get_memory_string (à vérifier) | service | gestionnaire_dialogue → adaptateur_memoire |
| `/memoire/ecrire_chaine` | type pilote set_memory_string (à vérifier) | service | gestionnaire_dialogue → adaptateur_memoire |
| `/memoire/gerer_flux` | type pilote manage_data_stream (à vérifier) | service | gestionnaire_dialogue → adaptateur_memoire |
| `/robot/definir_niveau_vie_autonome` | type pilote set_autonomous_life_level (à vérifier) | service | superviseur_guide → vie_autonome |

## Liste complète des liaisons

- `Pepper (NAOqi, ROS 1) via ros1_bridge` **publie** `/pont/camera/front/image_raw` (sensor_msgs/Image) **→** `adaptateur_capteurs`
- `Pepper (NAOqi, ROS 1) via ros1_bridge` **publie** `/pont/camera/depth/image_raw` (sensor_msgs/Image) **→** `adaptateur_capteurs`
- `Pepper (NAOqi, ROS 1) via ros1_bridge` **publie** `/pont/laser` (sensor_msgs/LaserScan) **→** `adaptateur_capteurs`
- `Pepper (NAOqi, ROS 1) via ros1_bridge` **publie** `/pont/sonar` (sensor_msgs/Range) **→** `adaptateur_capteurs`
- `Pepper (NAOqi, ROS 1) via ros1_bridge` **publie** `/pont/odom` (nav_msgs/Odometry) **→** `adaptateur_capteurs`
- `Pepper (NAOqi, ROS 1) via ros1_bridge` **publie** `/pont/memoire/evenements` (std_msgs/String (type pilote à vérifier)) **→** `adaptateur_memoire`
- `adaptateur_mouvement` **publie** `/pont/cmd_vel` (geometry_msgs/Twist) **→** `Pepper (NAOqi, ROS 1) via ros1_bridge`
- `adaptateur_animation` **publie** `/pont/joint_angles` (naoqi_bridge_msgs/JointAnglesWithSpeed (à vérifier)) **→** `Pepper (NAOqi, ROS 1) via ros1_bridge`
- `adaptateur_capteurs` **publie** `/pepper/camera/front/image_raw` (sensor_msgs/Image) **→** `detecteur_visiteur`
- `adaptateur_capteurs` **publie** `/pepper/camera/front/image_raw` (sensor_msgs/Image) **→** `lecteur_code_barres`
- `adaptateur_capteurs` **publie** `/pepper/camera/depth/image_raw` (sensor_msgs/Image) **→** `detecteur_obstacles`
- `adaptateur_capteurs` **publie** `/pepper/laser` (sensor_msgs/LaserScan) **→** `cartographe_occupation`
- `adaptateur_capteurs` **publie** `/pepper/laser` (sensor_msgs/LaserScan) **→** `localisation`
- `adaptateur_capteurs` **publie** `/pepper/laser` (sensor_msgs/LaserScan) **→** `detecteur_obstacles`
- `adaptateur_capteurs` **publie** `/pepper/sonar` (sensor_msgs/Range) **→** `detecteur_obstacles`
- `adaptateur_capteurs` **publie** `/pepper/odom` (nav_msgs/Odometry) **→** `localisation`
- `adaptateur_capteurs` **publie** `/pepper/odom` (nav_msgs/Odometry) **→** `cartographe_occupation`
- `cartographe_occupation` **publie** `/carte` (nav_msgs/OccupancyGrid) **→** `localisation`
- `cartographe_occupation` **publie** `/carte` (nav_msgs/OccupancyGrid) **→** `planificateur_global`
- `cartographe_occupation` **publie** `/carte` (nav_msgs/OccupancyGrid) **→** `exploration`
- `localisation` **publie** `/localisation/pose` (geometry_msgs/PoseWithCovarianceStamped) **→** `cartographe_occupation`
- `localisation` **publie** `/localisation/pose` (geometry_msgs/PoseWithCovarianceStamped) **→** `planificateur_global`
- `localisation` **publie** `/localisation/pose` (geometry_msgs/PoseWithCovarianceStamped) **→** `suiveur_trajectoire`
- `localisation` **publie** `/localisation/pose` (geometry_msgs/PoseWithCovarianceStamped) **→** `exploration`
- `localisation` **publie** `/localisation/pose` (geometry_msgs/PoseWithCovarianceStamped) **→** `geste`
- `detecteur_visiteur` **publie** `/perception/visiteur` (Visiteur) **→** `superviseur_guide`
- `lecteur_code_barres` **publie** `/perception/code_barres` (CodeBarres) **→** `superviseur_guide`
- `lecteur_code_barres` **publie** `/perception/code_barres` (CodeBarres) **→** `localisation`
- `lecteur_code_barres` **publie** `/perception/code_barres` (CodeBarres) **→** `exploration`
- `detecteur_obstacles` **publie** `/perception/obstacles` (TableauObstacles) **→** `evitement_obstacles`
- `planificateur_global` **publie** `/navigation/chemin` (nav_msgs/Path) **→** `suiveur_trajectoire`
- `suiveur_trajectoire` **publie** `/navigation/cmd_vel_brut` (geometry_msgs/Twist) **→** `evitement_obstacles`
- `evitement_obstacles` **publie** `/cmd_vel` (geometry_msgs/Twist) **→** `adaptateur_mouvement`
- `gestionnaire_navigation` **publie** `/navigation/etat` (EtatNavigation) **→** `superviseur_guide`
- `gestionnaire_navigation` **publie** `/navigation/etat` (EtatNavigation) **→** `serveur_tablette`
- `exploration` **publie** `/navigation/etat` (EtatNavigation) **→** `superviseur_guide`
- `exploration` **publie** `/navigation/etat` (EtatNavigation) **→** `serveur_tablette`
- `gestionnaire_dialogue` **publie** `/dialogue/intention` (IntentionVisiteur) **→** `superviseur_guide`
- `serveur_tablette` **publie** `/dialogue/intention` (IntentionVisiteur) **→** `superviseur_guide`
- `superviseur_guide` **publie** `/mission/etat` (EtatMission) **→** `gestionnaire_dialogue`
- `superviseur_guide` **publie** `/mission/etat` (EtatMission) **→** `serveur_tablette`
- `adaptateur_memoire` **publie** `/memoire/evenements` (std_msgs/String) **→** `gestionnaire_dialogue`
- `geste` **publie** `/animation/commande_articulations` (naoqi_bridge_msgs/JointAnglesWithSpeed (à vérifier)) **→** `adaptateur_animation`
- `adaptateur_capteurs` **publie** `/diagnostics` (diagnostic_msgs/DiagnosticArray) **→** `moniteur_sante`
- `adaptateur_mouvement` **publie** `/diagnostics` (diagnostic_msgs/DiagnosticArray) **→** `moniteur_sante`
- `adaptateur_memoire` **publie** `/diagnostics` (diagnostic_msgs/DiagnosticArray) **→** `moniteur_sante`
- `vie_autonome` **publie** `/diagnostics` (diagnostic_msgs/DiagnosticArray) **→** `moniteur_sante`
- `adaptateur_animation` **publie** `/diagnostics` (diagnostic_msgs/DiagnosticArray) **→** `moniteur_sante`
- `localisation` **publie** `/diagnostics` (diagnostic_msgs/DiagnosticArray) **→** `moniteur_sante`
- `gestionnaire_navigation` **publie** `/diagnostics` (diagnostic_msgs/DiagnosticArray) **→** `moniteur_sante`
- `moniteur_sante` **publie** `/systeme/arret_urgence` (std_msgs/Bool) **→** `evitement_obstacles`
- `moniteur_sante` **publie** `/systeme/arret_urgence` (std_msgs/Bool) **→** `superviseur_guide`
- `superviseur_guide` **appelle** le action `/navigation/naviguer_vers_poi` (action NaviguerVersPoi) **→** `gestionnaire_navigation`
- `gestionnaire_navigation` **appelle** le service `/navigation/calculer_chemin` (nav_msgs/GetPlan) **→** `planificateur_global`
- `exploration` **appelle** le service `/navigation/calculer_chemin` (nav_msgs/GetPlan) **→** `planificateur_global`
- `superviseur_guide` **appelle** le service `/navigation/lancer_ronde` (std_srvs/Trigger) **→** `exploration`
- `superviseur_guide` **appelle** le action `/gestes/pointer_vers` (action PointerVers) **→** `geste`
- `superviseur_guide` **appelle** le service `/cartographie/obtenir_poi` (ObtenirPoi) **→** `registre_poi`
- `gestionnaire_navigation` **appelle** le service `/cartographie/obtenir_poi` (ObtenirPoi) **→** `registre_poi`
- `serveur_tablette` **appelle** le service `/cartographie/lister_pois` (ListerPois) **→** `registre_poi`
- `superviseur_guide` **appelle** le service `/cartographie/lister_pois` (ListerPois) **→** `registre_poi`
- `exploration` **appelle** le service `/cartographie/sauvegarder_poi` (SauvegarderPoi) **→** `registre_poi`
- `superviseur_guide` **appelle** le service `/dialogue/dire` (Dire) **→** `gestionnaire_dialogue`
- `superviseur_guide` **appelle** le service `/dialogue/definir_sujet` (DefinirSujetDialogue) **→** `gestionnaire_dialogue`
- `superviseur_guide` **appelle** le service `/tablette/afficher` (AfficherContenu) **→** `serveur_tablette`
- `gestionnaire_dialogue` **appelle** le service `/memoire/lire_chaine` (type pilote get_memory_string (à vérifier)) **→** `adaptateur_memoire`
- `gestionnaire_dialogue` **appelle** le service `/memoire/ecrire_chaine` (type pilote set_memory_string (à vérifier)) **→** `adaptateur_memoire`
- `gestionnaire_dialogue` **appelle** le service `/memoire/gerer_flux` (type pilote manage_data_stream (à vérifier)) **→** `adaptateur_memoire`
- `superviseur_guide` **appelle** le service `/robot/definir_niveau_vie_autonome` (type pilote set_autonomous_life_level (à vérifier)) **→** `vie_autonome`
- `adaptateur_memoire` **appelle** le service `/pont/memoire/get_memory_string` (type pilote (à vérifier)) **→** `Pepper (NAOqi, ROS 1) via ros1_bridge`
- `adaptateur_memoire` **appelle** le service `/pont/memoire/set_memory_string` (type pilote (à vérifier)) **→** `Pepper (NAOqi, ROS 1) via ros1_bridge`
- `adaptateur_memoire` **appelle** le service `/pont/memoire/manage_data_stream` (type pilote (à vérifier)) **→** `Pepper (NAOqi, ROS 1) via ros1_bridge`
- `vie_autonome` **appelle** le service `/pont/set_autonomous_life_level` (type pilote (à vérifier)) **→** `Pepper (NAOqi, ROS 1) via ros1_bridge`
- `serveur_tablette` **↔** `Tablette de Pepper (navigateur)` : HTTP + WebSocket (pages web de pepper_tablette/web, choix tactiles du visiteur) (hors ROS 2)

## Flux principal

```mermaid
flowchart LR
  Robot[["Pepper NAOqi (ROS 1)"]] <-->|"ros1_bridge /pont/*"| RI[pepper_interface_robot]
  RI -->|"/pepper/camera, /pepper/laser, /pepper/sonar, /pepper/odom"| PER[pepper_perception]
  RI -->|"/pepper/laser, /pepper/odom"| MAP[pepper_cartographie]
  RI -->|"/pepper/laser, /pepper/odom"| LOC[pepper_localisation]
  MAP -->|"/carte"| LOC
  MAP -->|"/carte"| NAV[pepper_navigation]
  LOC -->|"/localisation/pose"| NAV
  LOC -->|"/localisation/pose"| MAP
  LOC -->|"/localisation/pose"| GES[pepper_gestes]
  PER -->|"/perception/code_barres"| LOC
  PER -->|"/perception/obstacles"| NAV
  PER -->|"/perception/visiteur, /perception/code_barres"| SUP[pepper_superviseur]
  SUP -->|"action naviguer_vers_poi"| NAV
  NAV -->|"/navigation/etat"| SUP
  SUP -->|"/mission/etat, services dire et definir_sujet"| DIA[pepper_dialogue]
  DIA -->|"/dialogue/intention"| SUP
  SUP -->|"/mission/etat, service afficher"| TAB[pepper_tablette]
  TAB -->|"/dialogue/intention"| SUP
  TAB <-->|"HTTP/WebSocket"| TabletteRobot[["Tablette Pepper"]]
  SUP -->|"action pointer_vers"| GES
  SUP -->|"service niveau vie autonome"| RI
  NAV -->|"/cmd_vel"| RI
  DIA -->|"services /memoire/*"| RI
  RI -->|"/memoire/evenements"| DIA
  GES -->|"/animation/commande_articulations"| RI
  RI -->|"/diagnostics"| SUP
  NAV -->|"/diagnostics"| SUP
  LOC -->|"/diagnostics"| SUP
  SUP -->|"/systeme/arret_urgence"| NAV
  RI -->|"/pont/cmd_vel, /pont/joint_angles"| Robot
```

Le graphe détaillé nœud par nœud est dans `docs/graphe_interaction.md`.

## Machine à états (superviseur_guide)

ATTENTE → ACCUEIL → CHOIX → GUIDAGE → VERIFICATION → PRESENTATION → QUESTIONS → (tableau suivant : GUIDAGE | fin : RETOUR → ATTENTE).

- Zone (toilettes, sortie) : GUIDAGE → CHOIX ou RETOUR, sans vérification.
- Code-barres différent : MISE_A_JOUR (annonce, lancer_ronde, nouveau chemin A*) → GUIDAGE.
- Mode ADMIN : ronde initiale d'apprentissage des œuvres, puis retour à la position initiale.
- Navigation : EN_ATTENTE → PLANIFICATION → EXECUTION ↔ EVITEMENT ; blocage → replanification ; aucun chemin → ECHEC.

## Arborescence

- `src/` : paquets ROS 2 (un par couche, voir tableau)
- `src/pepper_interfaces/` : messages, services et actions
- `src/pepper_lancement/` : fichiers de lancement et configuration des noms de topics
- `robot_pepper_ros1/` : partie côté robot (ROS 1)
- `docs/` : conception, graphe d'interaction, machine à états, scénarios, validation, rapport
- `tests/integration/` : scénarios de bout en bout (visite, toilettes, tableau introuvable)
- `scripts/` : installation, démo, enregistrement de bag
