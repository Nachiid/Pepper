"""
Nœud ROS 2 : adaptateur_memoire
Paquet    : pepper_interface_robot
Rôle      : Passerelle vers ALMemory/ALDialog : lecture/écriture de variables, flux d'événements (reconnaissance vocale, topics .top).

Publie :
  - /memoire/evenements  [std_msgs/String]  ->  gestionnaire_dialogue
  - /diagnostics  [diagnostic_msgs/DiagnosticArray]  ->  moniteur_sante
S'abonne à :
  - /pont/memoire/evenements  [std_msgs/String (type pilote à vérifier)]  <-  Pepper (NAOqi, ROS 1) via ros1_bridge
Sert (serveur) :
  - /memoire/lire_chaine  [type pilote get_memory_string (à vérifier)]  (clients : gestionnaire_dialogue)
  - /memoire/ecrire_chaine  [type pilote set_memory_string (à vérifier)]  (clients : gestionnaire_dialogue)
  - /memoire/gerer_flux  [type pilote manage_data_stream (à vérifier)]  (clients : gestionnaire_dialogue)
Appelle (client) :
  - /pont/memoire/get_memory_string  [type pilote (à vérifier)]  (serveur : Pepper (NAOqi, ROS 1) via ros1_bridge)
  - /pont/memoire/set_memory_string  [type pilote (à vérifier)]  (serveur : Pepper (NAOqi, ROS 1) via ros1_bridge)
  - /pont/memoire/manage_data_stream  [type pilote (à vérifier)]  (serveur : Pepper (NAOqi, ROS 1) via ros1_bridge)
"""
