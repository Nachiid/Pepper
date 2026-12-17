# Liaisons ROS 2

## Topics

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

## Services et actions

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

## Services du pont

| Nom | Type | Genre | Client → serveur |
|---|---|---|---|
| `/pont/memoire/get_memory_string` | type pilote (à vérifier) | service | adaptateur_memoire → Pepper (NAOqi, ROS 1) via ros1_bridge |
| `/pont/memoire/set_memory_string` | type pilote (à vérifier) | service | adaptateur_memoire → Pepper (NAOqi, ROS 1) via ros1_bridge |
| `/pont/memoire/manage_data_stream` | type pilote (à vérifier) | service | adaptateur_memoire → Pepper (NAOqi, ROS 1) via ros1_bridge |
| `/pont/set_autonomous_life_level` | type pilote (à vérifier) | service | vie_autonome → Pepper (NAOqi, ROS 1) via ros1_bridge |

## Fiche par nœud

### `adaptateur_capteurs` (pepper_interface_robot)
Reçoit les capteurs bruts du pont (caméras, laser, sonar, odométrie), normalise horodatage/repères/QoS et les republie.

**Publie**
- `/pepper/camera/front/image_raw` (sensor_msgs/Image) → detecteur_visiteur, lecteur_code_barres
- `/pepper/camera/depth/image_raw` (sensor_msgs/Image) → detecteur_obstacles
- `/pepper/laser` (sensor_msgs/LaserScan) → cartographe_occupation, localisation, detecteur_obstacles
- `/pepper/sonar` (sensor_msgs/Range) → detecteur_obstacles
- `/pepper/odom` (nav_msgs/Odometry) → localisation, cartographe_occupation
- `/diagnostics` (diagnostic_msgs/DiagnosticArray) → moniteur_sante

**S'abonne**
- `/pont/camera/front/image_raw` (sensor_msgs/Image) ← Pepper (NAOqi, ROS 1) via ros1_bridge
- `/pont/camera/depth/image_raw` (sensor_msgs/Image) ← Pepper (NAOqi, ROS 1) via ros1_bridge
- `/pont/laser` (sensor_msgs/LaserScan) ← Pepper (NAOqi, ROS 1) via ros1_bridge
- `/pont/sonar` (sensor_msgs/Range) ← Pepper (NAOqi, ROS 1) via ros1_bridge
- `/pont/odom` (nav_msgs/Odometry) ← Pepper (NAOqi, ROS 1) via ros1_bridge

### `adaptateur_mouvement` (pepper_interface_robot)
Convertit /cmd_vel en commande de déplacement du robot et l'envoie au pont (seul nœud qui fait rouler Pepper).

**Publie**
- `/pont/cmd_vel` (geometry_msgs/Twist) → Pepper (NAOqi, ROS 1) via ros1_bridge
- `/diagnostics` (diagnostic_msgs/DiagnosticArray) → moniteur_sante

**S'abonne**
- `/cmd_vel` (geometry_msgs/Twist) ← evitement_obstacles

### `adaptateur_memoire` (pepper_interface_robot)
Passerelle vers ALMemory/ALDialog : lecture/écriture de variables, flux d'événements (reconnaissance vocale, topics .top).

**Publie**
- `/memoire/evenements` (std_msgs/String) → gestionnaire_dialogue
- `/diagnostics` (diagnostic_msgs/DiagnosticArray) → moniteur_sante

**S'abonne**
- `/pont/memoire/evenements` (std_msgs/String (type pilote à vérifier)) ← Pepper (NAOqi, ROS 1) via ros1_bridge

**Sert**
- `/memoire/lire_chaine` (type pilote get_memory_string (à vérifier))
- `/memoire/ecrire_chaine` (type pilote set_memory_string (à vérifier))
- `/memoire/gerer_flux` (type pilote manage_data_stream (à vérifier))

**Appelle**
- `/pont/memoire/get_memory_string` (type pilote (à vérifier)) → Pepper (NAOqi, ROS 1) via ros1_bridge
- `/pont/memoire/set_memory_string` (type pilote (à vérifier)) → Pepper (NAOqi, ROS 1) via ros1_bridge
- `/pont/memoire/manage_data_stream` (type pilote (à vérifier)) → Pepper (NAOqi, ROS 1) via ros1_bridge

### `vie_autonome` (pepper_interface_robot)
Règle le niveau de Vie Autonome (AutonomousLife) de Pepper, niveau 2 pendant la mission.

**Publie**
- `/diagnostics` (diagnostic_msgs/DiagnosticArray) → moniteur_sante

**Sert**
- `/robot/definir_niveau_vie_autonome` (type pilote set_autonomous_life_level (à vérifier))

**Appelle**
- `/pont/set_autonomous_life_level` (type pilote (à vérifier)) → Pepper (NAOqi, ROS 1) via ros1_bridge

### `adaptateur_animation` (pepper_interface_robot)
Traduit les commandes d'articulations des gestes en messages du pilote NAOqi.

**Publie**
- `/pont/joint_angles` (naoqi_bridge_msgs/JointAnglesWithSpeed (à vérifier)) → Pepper (NAOqi, ROS 1) via ros1_bridge
- `/diagnostics` (diagnostic_msgs/DiagnosticArray) → moniteur_sante

**S'abonne**
- `/animation/commande_articulations` (naoqi_bridge_msgs/JointAnglesWithSpeed (à vérifier)) ← geste

### `detecteur_visiteur` (pepper_perception)
Détecte la présence, la distance et l'angle d'un visiteur dans l'image de la caméra frontale.

**Publie**
- `/perception/visiteur` (Visiteur) → superviseur_guide

**S'abonne**
- `/pepper/camera/front/image_raw` (sensor_msgs/Image) ← adaptateur_capteurs

### `lecteur_code_barres` (pepper_perception)
Lit les codes-barres des œuvres dans l'image frontale et estime leur pose.

**Publie**
- `/perception/code_barres` (CodeBarres) → superviseur_guide, localisation, exploration

**S'abonne**
- `/pepper/camera/front/image_raw` (sensor_msgs/Image) ← adaptateur_capteurs

### `detecteur_obstacles` (pepper_perception)
Fusionne laser, sonar et profondeur pour produire la liste des obstacles proches.

**Publie**
- `/perception/obstacles` (TableauObstacles) → evitement_obstacles

**S'abonne**
- `/pepper/camera/depth/image_raw` (sensor_msgs/Image) ← adaptateur_capteurs
- `/pepper/laser` (sensor_msgs/LaserScan) ← adaptateur_capteurs
- `/pepper/sonar` (sensor_msgs/Range) ← adaptateur_capteurs

### `cartographe_occupation` (pepper_cartographie)
Construit la grille d'occupation du musée (laser + odométrie + pose).

**Publie**
- `/carte` (nav_msgs/OccupancyGrid) → localisation, planificateur_global, exploration

**S'abonne**
- `/pepper/laser` (sensor_msgs/LaserScan) ← adaptateur_capteurs
- `/pepper/odom` (nav_msgs/Odometry) ← adaptateur_capteurs
- `/localisation/pose` (geometry_msgs/PoseWithCovarianceStamped) ← localisation

### `registre_poi` (pepper_cartographie)
Registre des points d'intérêt (œuvres, toilettes, sortie, accueil), chargé depuis data/pois.yaml et data/oeuvres.yaml.

**Sert**
- `/cartographie/obtenir_poi` (ObtenirPoi)
- `/cartographie/lister_pois` (ListerPois)
- `/cartographie/sauvegarder_poi` (SauvegarderPoi)

### `localisation` (pepper_localisation)
Estime la pose du robot dans la carte (laser + odométrie), recalée par les codes-barres (correcteur_reperes).

**Publie**
- `/localisation/pose` (geometry_msgs/PoseWithCovarianceStamped) → cartographe_occupation, planificateur_global, suiveur_trajectoire, exploration, geste
- `/diagnostics` (diagnostic_msgs/DiagnosticArray) → moniteur_sante

**S'abonne**
- `/pepper/laser` (sensor_msgs/LaserScan) ← adaptateur_capteurs
- `/pepper/odom` (nav_msgs/Odometry) ← adaptateur_capteurs
- `/carte` (nav_msgs/OccupancyGrid) ← cartographe_occupation
- `/perception/code_barres` (CodeBarres) ← lecteur_code_barres

### `gestionnaire_navigation` (pepper_navigation)
Serveur d'action NaviguerVersPoi : orchestre planification, exécution, évitement, replanification, échec.

**Publie**
- `/navigation/etat` (EtatNavigation) → superviseur_guide, serveur_tablette
- `/diagnostics` (diagnostic_msgs/DiagnosticArray) → moniteur_sante

**Sert**
- `/navigation/naviguer_vers_poi` (action NaviguerVersPoi)

**Appelle**
- `/navigation/calculer_chemin` (nav_msgs/GetPlan) → planificateur_global
- `/cartographie/obtenir_poi` (ObtenirPoi) → registre_poi

### `planificateur_global` (pepper_navigation)
Planificateur global A* sur la grille d'occupation, publie le chemin.

**Publie**
- `/navigation/chemin` (nav_msgs/Path) → suiveur_trajectoire

**S'abonne**
- `/carte` (nav_msgs/OccupancyGrid) ← cartographe_occupation
- `/localisation/pose` (geometry_msgs/PoseWithCovarianceStamped) ← localisation

**Sert**
- `/navigation/calculer_chemin` (nav_msgs/GetPlan)

### `suiveur_trajectoire` (pepper_navigation)
Suit le chemin global et produit une vitesse brute.

**Publie**
- `/navigation/cmd_vel_brut` (geometry_msgs/Twist) → evitement_obstacles

**S'abonne**
- `/localisation/pose` (geometry_msgs/PoseWithCovarianceStamped) ← localisation
- `/navigation/chemin` (nav_msgs/Path) ← planificateur_global

### `evitement_obstacles` (pepper_navigation)
Évitement local DWA : filtre la vitesse brute selon les obstacles et l'arrêt d'urgence.

**Publie**
- `/cmd_vel` (geometry_msgs/Twist) → adaptateur_mouvement

**S'abonne**
- `/perception/obstacles` (TableauObstacles) ← detecteur_obstacles
- `/navigation/cmd_vel_brut` (geometry_msgs/Twist) ← suiveur_trajectoire
- `/systeme/arret_urgence` (std_msgs/Bool) ← moniteur_sante

### `exploration` (pepper_navigation)
Ronde d'apprentissage (mode ADMIN / mise à jour) : parcourt le musée, découvre les œuvres, enregistre les POI.

**Publie**
- `/navigation/etat` (EtatNavigation) → superviseur_guide, serveur_tablette

**S'abonne**
- `/carte` (nav_msgs/OccupancyGrid) ← cartographe_occupation
- `/localisation/pose` (geometry_msgs/PoseWithCovarianceStamped) ← localisation
- `/perception/code_barres` (CodeBarres) ← lecteur_code_barres

**Sert**
- `/navigation/lancer_ronde` (std_srvs/Trigger)

**Appelle**
- `/navigation/calculer_chemin` (nav_msgs/GetPlan) → planificateur_global
- `/cartographie/sauvegarder_poi` (SauvegarderPoi) → registre_poi

### `gestionnaire_dialogue` (pepper_dialogue)
Gère les sujets de dialogue (.top), fait parler Pepper, reconnaît les intentions du visiteur.

**Publie**
- `/dialogue/intention` (IntentionVisiteur) → superviseur_guide

**S'abonne**
- `/mission/etat` (EtatMission) ← superviseur_guide
- `/memoire/evenements` (std_msgs/String) ← adaptateur_memoire

**Sert**
- `/dialogue/dire` (Dire)
- `/dialogue/definir_sujet` (DefinirSujetDialogue)

**Appelle**
- `/memoire/lire_chaine` (type pilote get_memory_string (à vérifier)) → adaptateur_memoire
- `/memoire/ecrire_chaine` (type pilote set_memory_string (à vérifier)) → adaptateur_memoire
- `/memoire/gerer_flux` (type pilote manage_data_stream (à vérifier)) → adaptateur_memoire

### `geste` (pepper_gestes)
Serveur d'action PointerVers : calcule la géométrie du pointage et commande les bras.

**Publie**
- `/animation/commande_articulations` (naoqi_bridge_msgs/JointAnglesWithSpeed (à vérifier)) → adaptateur_animation

**S'abonne**
- `/localisation/pose` (geometry_msgs/PoseWithCovarianceStamped) ← localisation

**Sert**
- `/gestes/pointer_vers` (action PointerVers)

### `serveur_tablette` (pepper_tablette)
Sert les pages web de la tablette et remonte les choix tactiles du visiteur.

**Publie**
- `/dialogue/intention` (IntentionVisiteur) → superviseur_guide

**S'abonne**
- `/navigation/etat` (EtatNavigation) ← gestionnaire_navigation, exploration
- `/mission/etat` (EtatMission) ← superviseur_guide

**Sert**
- `/tablette/afficher` (AfficherContenu)

**Appelle**
- `/cartographie/lister_pois` (ListerPois) → registre_poi

### `superviseur_guide` (pepper_superviseur)
Cerveau de la mission : machine à états ATTENTE → ACCUEIL → … → RETOUR.

**Publie**
- `/mission/etat` (EtatMission) → gestionnaire_dialogue, serveur_tablette

**S'abonne**
- `/perception/visiteur` (Visiteur) ← detecteur_visiteur
- `/perception/code_barres` (CodeBarres) ← lecteur_code_barres
- `/navigation/etat` (EtatNavigation) ← gestionnaire_navigation, exploration
- `/dialogue/intention` (IntentionVisiteur) ← gestionnaire_dialogue, serveur_tablette
- `/systeme/arret_urgence` (std_msgs/Bool) ← moniteur_sante

**Appelle**
- `/navigation/naviguer_vers_poi` (action NaviguerVersPoi) → gestionnaire_navigation
- `/navigation/lancer_ronde` (std_srvs/Trigger) → exploration
- `/gestes/pointer_vers` (action PointerVers) → geste
- `/cartographie/obtenir_poi` (ObtenirPoi) → registre_poi
- `/cartographie/lister_pois` (ListerPois) → registre_poi
- `/dialogue/dire` (Dire) → gestionnaire_dialogue
- `/dialogue/definir_sujet` (DefinirSujetDialogue) → gestionnaire_dialogue
- `/tablette/afficher` (AfficherContenu) → serveur_tablette
- `/robot/definir_niveau_vie_autonome` (type pilote set_autonomous_life_level (à vérifier)) → vie_autonome

### `moniteur_sante` (pepper_superviseur)
Agrège les diagnostics, déclenche l'arrêt d'urgence.

**Publie**
- `/systeme/arret_urgence` (std_msgs/Bool) → evitement_obstacles, superviseur_guide

**S'abonne**
- `/diagnostics` (diagnostic_msgs/DiagnosticArray) ← adaptateur_capteurs, adaptateur_mouvement, adaptateur_memoire, vie_autonome, adaptateur_animation, localisation, gestionnaire_navigation

