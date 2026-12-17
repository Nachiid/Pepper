"""
Nœud ROS 2 : planificateur_global
Paquet    : pepper_navigation
Rôle      : Planificateur global A* sur la grille d'occupation, publie le chemin.

Publie :
  - /navigation/chemin  [nav_msgs/Path]  ->  suiveur_trajectoire
S'abonne à :
  - /carte  [nav_msgs/OccupancyGrid]  <-  cartographe_occupation
  - /localisation/pose  [geometry_msgs/PoseWithCovarianceStamped]  <-  localisation
Sert (serveur) :
  - /navigation/calculer_chemin  [nav_msgs/GetPlan]  (clients : gestionnaire_navigation, exploration)
"""
