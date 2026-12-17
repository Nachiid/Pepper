"""
Nœud ROS 2 : adaptateur_capteurs
Paquet    : pepper_interface_robot
Rôle      : Reçoit les capteurs bruts du pont (caméras, laser, sonar, odométrie), normalise horodatage/repères/QoS et les republie.

Publie :
  - /pepper/camera/front/image_raw  [sensor_msgs/Image]  ->  detecteur_visiteur, lecteur_code_barres
  - /pepper/camera/depth/image_raw  [sensor_msgs/Image]  ->  detecteur_obstacles
  - /pepper/laser  [sensor_msgs/LaserScan]  ->  cartographe_occupation, localisation, detecteur_obstacles
  - /pepper/sonar  [sensor_msgs/Range]  ->  detecteur_obstacles
  - /pepper/odom  [nav_msgs/Odometry]  ->  localisation, cartographe_occupation
  - /diagnostics  [diagnostic_msgs/DiagnosticArray]  ->  moniteur_sante
S'abonne à :
  - /pont/camera/front/image_raw  [sensor_msgs/Image]  <-  Pepper (NAOqi, ROS 1) via ros1_bridge
  - /pont/camera/depth/image_raw  [sensor_msgs/Image]  <-  Pepper (NAOqi, ROS 1) via ros1_bridge
  - /pont/laser  [sensor_msgs/LaserScan]  <-  Pepper (NAOqi, ROS 1) via ros1_bridge
  - /pont/sonar  [sensor_msgs/Range]  <-  Pepper (NAOqi, ROS 1) via ros1_bridge
  - /pont/odom  [nav_msgs/Odometry]  <-  Pepper (NAOqi, ROS 1) via ros1_bridge
"""
