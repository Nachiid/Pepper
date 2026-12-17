"""
Nœud ROS 2 : exploration
Paquet    : pepper_navigation
Rôle      : Ronde d'apprentissage (mode ADMIN / mise à jour) : parcourt le musée, découvre les œuvres, enregistre les POI.

Publie :
  - /navigation/etat  [EtatNavigation]  ->  superviseur_guide, serveur_tablette
S'abonne à :
  - /carte  [nav_msgs/OccupancyGrid]  <-  cartographe_occupation
  - /localisation/pose  [geometry_msgs/PoseWithCovarianceStamped]  <-  localisation
  - /perception/code_barres  [CodeBarres]  <-  lecteur_code_barres
Sert (serveur) :
  - /navigation/lancer_ronde  [std_srvs/Trigger]  (clients : superviseur_guide)
Appelle (client) :
  - /navigation/calculer_chemin  [nav_msgs/GetPlan]  (serveur : planificateur_global)
  - /cartographie/sauvegarder_poi  [SauvegarderPoi]  (serveur : registre_poi)
"""
