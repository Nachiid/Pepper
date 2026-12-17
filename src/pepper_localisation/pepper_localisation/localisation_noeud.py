"""
Nœud ROS 2 : localisation
Paquet    : pepper_localisation
Rôle      : Estime la pose du robot dans la carte (laser + odométrie), recalée par les codes-barres (correcteur_reperes).

Publie :
  - /localisation/pose  [geometry_msgs/PoseWithCovarianceStamped]  ->  cartographe_occupation, planificateur_global, suiveur_trajectoire, exploration, geste
  - /diagnostics  [diagnostic_msgs/DiagnosticArray]  ->  moniteur_sante
S'abonne à :
  - /pepper/laser  [sensor_msgs/LaserScan]  <-  adaptateur_capteurs
  - /pepper/odom  [nav_msgs/Odometry]  <-  adaptateur_capteurs
  - /carte  [nav_msgs/OccupancyGrid]  <-  cartographe_occupation
  - /perception/code_barres  [CodeBarres]  <-  lecteur_code_barres
"""
