"""
Nœud ROS 2 : adaptateur_animation
Paquet    : pepper_interface_robot
Rôle      : Traduit les commandes d'articulations des gestes en messages du pilote NAOqi.

Publie :
  - /pont/joint_angles  [naoqi_bridge_msgs/JointAnglesWithSpeed (à vérifier)]  ->  Pepper (NAOqi, ROS 1) via ros1_bridge
  - /diagnostics  [diagnostic_msgs/DiagnosticArray]  ->  moniteur_sante
S'abonne à :
  - /animation/commande_articulations  [naoqi_bridge_msgs/JointAnglesWithSpeed (à vérifier)]  <-  geste
"""
