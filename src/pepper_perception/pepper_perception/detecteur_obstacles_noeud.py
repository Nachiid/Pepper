"""
Nœud ROS 2 : detecteur_obstacles
Paquet    : pepper_perception
Rôle      : Fusionne laser, sonar et profondeur pour produire la liste des obstacles proches.

Publie :
  - /perception/obstacles  [TableauObstacles]  ->  evitement_obstacles
S'abonne à :
  - /pepper/camera/depth/image_raw  [sensor_msgs/Image]  <-  adaptateur_capteurs
  - /pepper/laser  [sensor_msgs/LaserScan]  <-  adaptateur_capteurs
  - /pepper/sonar  [sensor_msgs/Range]  <-  adaptateur_capteurs
"""
