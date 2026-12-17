"""
Nœud ROS 2 : lecteur_code_barres
Paquet    : pepper_perception
Rôle      : Lit les codes-barres des œuvres dans l'image frontale et estime leur pose.

Publie :
  - /perception/code_barres  [CodeBarres]  ->  superviseur_guide, localisation, exploration
S'abonne à :
  - /pepper/camera/front/image_raw  [sensor_msgs/Image]  <-  adaptateur_capteurs
"""
