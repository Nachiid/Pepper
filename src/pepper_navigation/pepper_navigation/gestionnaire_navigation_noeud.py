"""
Nœud ROS 2 : gestionnaire_navigation
Paquet    : pepper_navigation
Rôle      : Serveur d'action NaviguerVersPoi : orchestre planification, exécution, évitement, replanification, échec.

Publie :
  - /navigation/etat  [EtatNavigation]  ->  superviseur_guide, serveur_tablette
  - /diagnostics  [diagnostic_msgs/DiagnosticArray]  ->  moniteur_sante
Sert (serveur) :
  - /navigation/naviguer_vers_poi  [action NaviguerVersPoi]  (clients : superviseur_guide)
Appelle (client) :
  - /navigation/calculer_chemin  [nav_msgs/GetPlan]  (serveur : planificateur_global)
  - /cartographie/obtenir_poi  [ObtenirPoi]  (serveur : registre_poi)
"""
