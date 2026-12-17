"""
Nœud ROS 2 : cartographe_occupation
Paquet    : pepper_cartographie
Rôle      : Construit la grille d'occupation du musée (laser + odométrie + pose).

Publie :
  - /carte  [nav_msgs/OccupancyGrid]  ->  localisation, planificateur_global, exploration
S'abonne à :
  - /pepper/laser  [sensor_msgs/LaserScan]  <-  adaptateur_capteurs
  - /pepper/odom  [nav_msgs/Odometry]  <-  adaptateur_capteurs
  - /localisation/pose  [geometry_msgs/PoseWithCovarianceStamped]  <-  localisation
"""
