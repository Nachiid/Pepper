"""
Nœud ROS 2 : adaptateur_mouvement
Paquet    : pepper_interface_robot
Rôle      : Convertit /cmd_vel en commande de déplacement du robot et l'envoie au pont (seul nœud qui fait rouler Pepper).

Publie :
  - /pont/cmd_vel  [geometry_msgs/Twist]  ->  Pepper (NAOqi, ROS 1) via ros1_bridge
  - /diagnostics  [diagnostic_msgs/DiagnosticArray]  ->  moniteur_sante
S'abonne à :
  - /cmd_vel  [geometry_msgs/Twist]  <-  evitement_obstacles
"""
