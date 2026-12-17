"""
Nœud ROS 2 : suiveur_trajectoire
Paquet    : pepper_navigation
Rôle      : Suit le chemin global et produit une vitesse brute.

Publie :
  - /navigation/cmd_vel_brut  [geometry_msgs/Twist]  ->  evitement_obstacles
S'abonne à :
  - /localisation/pose  [geometry_msgs/PoseWithCovarianceStamped]  <-  localisation
  - /navigation/chemin  [nav_msgs/Path]  <-  planificateur_global
"""
