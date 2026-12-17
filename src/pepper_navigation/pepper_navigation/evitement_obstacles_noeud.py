"""
Nœud ROS 2 : evitement_obstacles
Paquet    : pepper_navigation
Rôle      : Évitement local DWA : filtre la vitesse brute selon les obstacles et l'arrêt d'urgence.

Publie :
  - /cmd_vel  [geometry_msgs/Twist]  ->  adaptateur_mouvement
S'abonne à :
  - /perception/obstacles  [TableauObstacles]  <-  detecteur_obstacles
  - /navigation/cmd_vel_brut  [geometry_msgs/Twist]  <-  suiveur_trajectoire
  - /systeme/arret_urgence  [std_msgs/Bool]  <-  moniteur_sante
"""
