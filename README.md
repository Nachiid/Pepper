# Pepperoni : Pepper, guide de musée (ROS 2)
Pepper accueille le visiteur, le guide vers un tableau ou une zone (toilettes, sortie), vérifie le code-barres, présente l'œuvre (parole, geste, tablette), répond aux questions puis retourne à l'accueil.

## Couches
| Couche | Paquet | Nœuds |
|---|---|---|
| Interface robot | pepper_robot_interface | sensor_adapter, motion_adapter, memory_adapter, autonomous_life, animation_adapter |
| Perception | pepper_perception | visitor_detector, barcode_scanner, obstacle_detector |
| Carte | pepper_mapping | occupancy_mapper, poi_registry |
| Localisation | pepper_localization | localization |
| Navigation | pepper_navigation | navigation_manager, global_planner (A*), trajectory_follower, obstacle_avoidance (DWA), exploration |
| Interaction | pepper_dialogue, pepper_gesture, pepper_tablet | dialogue_manager, gesture, tablet_server |
| Décision et sûreté | pepper_supervisor | guide_supervisor, health_monitor |
| Contrats / lancement | pepper_interfaces, pepper_bringup | msg, srv, action, launch |

Seul pepper_robot_interface parle au robot (pilotes NAOqi en ROS 1, via ros1_bridge). Les autres paquets sont en ROS 2 pur (transférabilité).

## Topics (émetteur → abonnés)
Les types sans préfixe de paquet viennent de pepper_interfaces.

| Topic | Type | Émetteur → abonnés |
|---|---|---|
| /pepper/camera/front/image_raw | sensor_msgs/Image | sensor_adapter → visitor_detector, barcode_scanner |
| /pepper/camera/depth/image_raw | sensor_msgs/Image | sensor_adapter → obstacle_detector |
| /pepper/laser | sensor_msgs/LaserScan | sensor_adapter → occupancy_mapper, localization, obstacle_detector |
| /pepper/sonar | sensor_msgs/Range | sensor_adapter → obstacle_detector |
| /pepper/odom | nav_msgs/Odometry | sensor_adapter → localization, occupancy_mapper |
| /map | nav_msgs/OccupancyGrid | occupancy_mapper → localization, global_planner, exploration |
| /localization/pose | geometry_msgs/PoseWithCovarianceStamped | localization → occupancy_mapper, global_planner, trajectory_follower, exploration, gesture |
| /perception/visitor | Visitor | visitor_detector → guide_supervisor |
| /perception/barcode | Barcode | barcode_scanner → guide_supervisor, localization, exploration |
| /perception/obstacles | ObstacleArray | obstacle_detector → obstacle_avoidance |
| /navigation/path | nav_msgs/Path | global_planner → trajectory_follower |
| /navigation/cmd_vel_raw | geometry_msgs/Twist | trajectory_follower → obstacle_avoidance |
| /cmd_vel | geometry_msgs/Twist | obstacle_avoidance → motion_adapter |
| /navigation/etat | NavigationState | navigation_manager, exploration → guide_supervisor, tablet_server |
| /dialogue/intent | VisitorIntent | dialogue_manager, tablet_server → guide_supervisor |
| /mission/state | MissionState | guide_supervisor → dialogue_manager, tablet_server |
| /diagnostics | diagnostic_msgs/DiagnosticArray | adapters, localization, navigation_manager → health_monitor |
| /system/emergency_stop | std_msgs/Bool | health_monitor → obstacle_avoidance, guide_supervisor |

## Services et actions (client → serveur)
| Nom | Type | Client → serveur |
|---|---|---|
| /navigation/navigate_to_poi | action NavigateToPoi | guide_supervisor → navigation_manager |
| /navigation/compute_path | nav_msgs/GetPlan | navigation_manager, exploration → global_planner |
| /navigation/lancer_ronde | std_srvs/Trigger | guide_supervisor → exploration |
| /gesture/point_at | action PointAt | guide_supervisor → gesture |
| /mapping/get_poi | GetPoi | guide_supervisor, navigation_manager → poi_registry |
| /mapping/list_pois | ListPois | tablet_server, guide_supervisor → poi_registry |
| /mapping/save_poi | SavePoi | exploration → poi_registry |
| /dialogue/say | Say | guide_supervisor → dialogue_manager |
| /dialogue/set_topic | SetDialogueTopic | guide_supervisor → dialogue_manager |
| /tablet/show | ShowContent | guide_supervisor → tablet_server |

## Pont vers le robot (types du pilote, à vérifier sur le robot)
- dialogue_manager → memory_adapter → manage_data_stream, get_memory_string, set_memory_string (variables du dialogue, fichiers .top).
- guide_supervisor → autonomous_life → set_autonomous_life_level (niveau 2).
- gesture → animation_adapter → commandes des articulations.

## Flux principal
```mermaid
flowchart LR
  Robot[Pepper NAOqi ROS1] <--> RI[robot_interface]
  RI --> PER[perception]
  RI --> MAP[mapping]
  RI --> LOC[localization]
  MAP --> LOC
  MAP --> NAV[navigation]
  LOC --> NAV
  PER --> NAV
  PER --> SUP[supervisor]
  SUP <--> NAV
  SUP <--> DIA[dialogue]
  SUP <--> TAB[tablet]
  SUP --> GES[gesture]
  NAV --> RI
  DIA --> RI
  GES --> RI
```

## Machine à états (guide_supervisor)
ATTENTE → ACCUEIL → CHOIX → GUIDAGE → VERIFICATION → PRESENTATION → QUESTIONS → (tableau suivant : GUIDAGE | fin : RETOUR → ATTENTE).
Zone (toilettes, sortie) : GUIDAGE → CHOIX ou RETOUR, sans vérification.
Code-barres différent : MISE_A_JOUR (annonce, lancer_ronde, nouveau chemin A*) → GUIDAGE.
Mode ADMIN : ronde initiale d'apprentissage des œuvres, puis retour à la position initiale.
Navigation : EN_ATTENTE → PLANIFICATION → EXECUTION ↔ EVITEMENT ; blocage → replanification ; aucun chemin → ECHEC.
