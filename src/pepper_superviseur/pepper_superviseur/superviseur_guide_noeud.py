"""
Nœud ROS 2 : superviseur_guide
Paquet    : pepper_superviseur
Rôle      : Cerveau de la mission : machine à états ATTENTE → ACCUEIL → … → RETOUR.

Publie :
  - /mission/etat  [EtatMission]  ->  gestionnaire_dialogue, serveur_tablette
S'abonne à :
  - /perception/visiteur  [Visiteur]  <-  detecteur_visiteur
  - /perception/code_barres  [CodeBarres]  <-  lecteur_code_barres
  - /navigation/etat  [EtatNavigation]  <-  gestionnaire_navigation, exploration
  - /dialogue/intention  [IntentionVisiteur]  <-  gestionnaire_dialogue, serveur_tablette
  - /systeme/arret_urgence  [std_msgs/Bool]  <-  moniteur_sante
Appelle (client) :
  - /navigation/naviguer_vers_poi  [action NaviguerVersPoi]  (serveur : gestionnaire_navigation)
  - /navigation/lancer_ronde  [std_srvs/Trigger]  (serveur : exploration)
  - /gestes/pointer_vers  [action PointerVers]  (serveur : geste)
  - /cartographie/obtenir_poi  [ObtenirPoi]  (serveur : registre_poi)
  - /cartographie/lister_pois  [ListerPois]  (serveur : registre_poi)
  - /dialogue/dire  [Dire]  (serveur : gestionnaire_dialogue)
  - /dialogue/definir_sujet  [DefinirSujetDialogue]  (serveur : gestionnaire_dialogue)
  - /tablette/afficher  [AfficherContenu]  (serveur : serveur_tablette)
  - /robot/definir_niveau_vie_autonome  [type pilote set_autonomous_life_level (à vérifier)]  (serveur : vie_autonome)
"""
