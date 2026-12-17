"""
Nœud ROS 2 : vie_autonome
Paquet    : pepper_interface_robot
Rôle      : Règle le niveau de Vie Autonome (AutonomousLife) de Pepper, niveau 2 pendant la mission.

Publie :
  - /diagnostics  [diagnostic_msgs/DiagnosticArray]  ->  moniteur_sante
Sert (serveur) :
  - /robot/definir_niveau_vie_autonome  [type pilote set_autonomous_life_level (à vérifier)]  (clients : superviseur_guide)
Appelle (client) :
  - /pont/set_autonomous_life_level  [type pilote (à vérifier)]  (serveur : Pepper (NAOqi, ROS 1) via ros1_bridge)
"""
