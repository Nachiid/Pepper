"""
Nœud ROS 2 : geste
Paquet    : pepper_gestes
Rôle      : Serveur d'action PointerVers : calcule la géométrie du pointage et commande les bras.

Publie :
  - /animation/commande_articulations  [naoqi_bridge_msgs/JointAnglesWithSpeed (à vérifier)]  ->  adaptateur_animation
S'abonne à :
  - /localisation/pose  [geometry_msgs/PoseWithCovarianceStamped]  <-  localisation
Sert (serveur) :
  - /gestes/pointer_vers  [action PointerVers]  (clients : superviseur_guide)
"""
