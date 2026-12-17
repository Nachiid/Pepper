"""
Nœud ROS 2 : moniteur_sante
Paquet    : pepper_superviseur
Rôle      : Agrège les diagnostics, déclenche l'arrêt d'urgence.

Publie :
  - /systeme/arret_urgence  [std_msgs/Bool]  ->  evitement_obstacles, superviseur_guide
S'abonne à :
  - /diagnostics  [diagnostic_msgs/DiagnosticArray]  <-  adaptateur_capteurs, adaptateur_mouvement, adaptateur_memoire, vie_autonome, adaptateur_animation, localisation, gestionnaire_navigation
"""
