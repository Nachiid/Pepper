# Graphe d'interaction ROS 2 (détaillé)

Traits pleins : topics (étiquette = nom du topic). Traits pointillés : services et actions (étiquette = nom).

```mermaid
flowchart LR
  pepper_robot[["Pepper (NAOqi, ROS 1) via ros1_bridge"]]
  tablette_pepper[["Tablette de Pepper (navigateur)"]]
  subgraph pepper_interface_robot["pepper_interface_robot (Interface robot)"]
    adaptateur_capteurs
    adaptateur_mouvement
    adaptateur_memoire
    vie_autonome
    adaptateur_animation
  end
  subgraph pepper_perception["pepper_perception (Perception)"]
    detecteur_visiteur
    lecteur_code_barres
    detecteur_obstacles
  end
  subgraph pepper_cartographie["pepper_cartographie (Carte)"]
    cartographe_occupation
    registre_poi
  end
  subgraph pepper_localisation["pepper_localisation (Localisation)"]
    localisation
  end
  subgraph pepper_navigation["pepper_navigation (Navigation)"]
    gestionnaire_navigation
    planificateur_global
    suiveur_trajectoire
    evitement_obstacles
    exploration
  end
  subgraph pepper_dialogue["pepper_dialogue (Interaction)"]
    gestionnaire_dialogue
  end
  subgraph pepper_gestes["pepper_gestes (Interaction)"]
    geste
  end
  subgraph pepper_tablette["pepper_tablette (Interaction)"]
    serveur_tablette
  end
  subgraph pepper_superviseur["pepper_superviseur (Décision et sûreté)"]
    superviseur_guide
    moniteur_sante
  end
  pepper_robot -->|"/pont/camera/front/image_raw"| adaptateur_capteurs
  pepper_robot -->|"/pont/camera/depth/image_raw"| adaptateur_capteurs
  pepper_robot -->|"/pont/laser"| adaptateur_capteurs
  pepper_robot -->|"/pont/sonar"| adaptateur_capteurs
  pepper_robot -->|"/pont/odom"| adaptateur_capteurs
  pepper_robot -->|"/pont/memoire/evenements"| adaptateur_memoire
  adaptateur_mouvement -->|"/pont/cmd_vel"| pepper_robot
  adaptateur_animation -->|"/pont/joint_angles"| pepper_robot
  adaptateur_capteurs -->|"/pepper/camera/front/image_raw"| detecteur_visiteur
  adaptateur_capteurs -->|"/pepper/camera/front/image_raw"| lecteur_code_barres
  adaptateur_capteurs -->|"/pepper/camera/depth/image_raw"| detecteur_obstacles
  adaptateur_capteurs -->|"/pepper/laser"| cartographe_occupation
  adaptateur_capteurs -->|"/pepper/laser"| localisation
  adaptateur_capteurs -->|"/pepper/laser"| detecteur_obstacles
  adaptateur_capteurs -->|"/pepper/sonar"| detecteur_obstacles
  adaptateur_capteurs -->|"/pepper/odom"| localisation
  adaptateur_capteurs -->|"/pepper/odom"| cartographe_occupation
  cartographe_occupation -->|"/carte"| localisation
  cartographe_occupation -->|"/carte"| planificateur_global
  cartographe_occupation -->|"/carte"| exploration
  localisation -->|"/localisation/pose"| cartographe_occupation
  localisation -->|"/localisation/pose"| planificateur_global
  localisation -->|"/localisation/pose"| suiveur_trajectoire
  localisation -->|"/localisation/pose"| exploration
  localisation -->|"/localisation/pose"| geste
  detecteur_visiteur -->|"/perception/visiteur"| superviseur_guide
  lecteur_code_barres -->|"/perception/code_barres"| superviseur_guide
  lecteur_code_barres -->|"/perception/code_barres"| localisation
  lecteur_code_barres -->|"/perception/code_barres"| exploration
  detecteur_obstacles -->|"/perception/obstacles"| evitement_obstacles
  planificateur_global -->|"/navigation/chemin"| suiveur_trajectoire
  suiveur_trajectoire -->|"/navigation/cmd_vel_brut"| evitement_obstacles
  evitement_obstacles -->|"/cmd_vel"| adaptateur_mouvement
  gestionnaire_navigation -->|"/navigation/etat"| superviseur_guide
  gestionnaire_navigation -->|"/navigation/etat"| serveur_tablette
  exploration -->|"/navigation/etat"| superviseur_guide
  exploration -->|"/navigation/etat"| serveur_tablette
  gestionnaire_dialogue -->|"/dialogue/intention"| superviseur_guide
  serveur_tablette -->|"/dialogue/intention"| superviseur_guide
  superviseur_guide -->|"/mission/etat"| gestionnaire_dialogue
  superviseur_guide -->|"/mission/etat"| serveur_tablette
  adaptateur_memoire -->|"/memoire/evenements"| gestionnaire_dialogue
  geste -->|"/animation/commande_articulations"| adaptateur_animation
  adaptateur_capteurs -->|"/diagnostics"| moniteur_sante
  adaptateur_mouvement -->|"/diagnostics"| moniteur_sante
  adaptateur_memoire -->|"/diagnostics"| moniteur_sante
  vie_autonome -->|"/diagnostics"| moniteur_sante
  adaptateur_animation -->|"/diagnostics"| moniteur_sante
  localisation -->|"/diagnostics"| moniteur_sante
  gestionnaire_navigation -->|"/diagnostics"| moniteur_sante
  moniteur_sante -->|"/systeme/arret_urgence"| evitement_obstacles
  moniteur_sante -->|"/systeme/arret_urgence"| superviseur_guide
  superviseur_guide -. "/navigation/naviguer_vers_poi" .-> gestionnaire_navigation
  gestionnaire_navigation -. "/navigation/calculer_chemin" .-> planificateur_global
  exploration -. "/navigation/calculer_chemin" .-> planificateur_global
  superviseur_guide -. "/navigation/lancer_ronde" .-> exploration
  superviseur_guide -. "/gestes/pointer_vers" .-> geste
  superviseur_guide -. "/cartographie/obtenir_poi" .-> registre_poi
  gestionnaire_navigation -. "/cartographie/obtenir_poi" .-> registre_poi
  serveur_tablette -. "/cartographie/lister_pois" .-> registre_poi
  superviseur_guide -. "/cartographie/lister_pois" .-> registre_poi
  exploration -. "/cartographie/sauvegarder_poi" .-> registre_poi
  superviseur_guide -. "/dialogue/dire" .-> gestionnaire_dialogue
  superviseur_guide -. "/dialogue/definir_sujet" .-> gestionnaire_dialogue
  superviseur_guide -. "/tablette/afficher" .-> serveur_tablette
  gestionnaire_dialogue -. "/memoire/lire_chaine" .-> adaptateur_memoire
  gestionnaire_dialogue -. "/memoire/ecrire_chaine" .-> adaptateur_memoire
  gestionnaire_dialogue -. "/memoire/gerer_flux" .-> adaptateur_memoire
  superviseur_guide -. "/robot/definir_niveau_vie_autonome" .-> vie_autonome
  adaptateur_memoire -. "/pont/memoire/get_memory_string" .-> pepper_robot
  adaptateur_memoire -. "/pont/memoire/set_memory_string" .-> pepper_robot
  adaptateur_memoire -. "/pont/memoire/manage_data_stream" .-> pepper_robot
  vie_autonome -. "/pont/set_autonomous_life_level" .-> pepper_robot
  serveur_tablette <-->|"HTTP/WebSocket"| tablette_pepper
```
