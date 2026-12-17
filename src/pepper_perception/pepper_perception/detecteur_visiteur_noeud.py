"""
Nœud ROS 2 : detecteur_visiteur
Paquet    : pepper_perception
Rôle      : Détecte la présence, la distance et l'angle d'un visiteur dans l'image de la caméra frontale.

Publie :
  - /perception/visiteur  [Visiteur]  ->  superviseur_guide
S'abonne à :
  - /pepper/camera/front/image_raw  [sensor_msgs/Image]  <-  adaptateur_capteurs
"""
