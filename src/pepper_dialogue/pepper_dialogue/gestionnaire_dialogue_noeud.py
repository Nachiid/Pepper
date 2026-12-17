"""
Nœud ROS 2 : gestionnaire_dialogue
Paquet    : pepper_dialogue
Rôle      : Gère les sujets de dialogue (.top), fait parler Pepper, reconnaît les intentions du visiteur.

Publie :
  - /dialogue/intention  [IntentionVisiteur]  ->  superviseur_guide
S'abonne à :
  - /mission/etat  [EtatMission]  <-  superviseur_guide
  - /memoire/evenements  [std_msgs/String]  <-  adaptateur_memoire
Sert (serveur) :
  - /dialogue/dire  [Dire]  (clients : superviseur_guide)
  - /dialogue/definir_sujet  [DefinirSujetDialogue]  (clients : superviseur_guide)
Appelle (client) :
  - /memoire/lire_chaine  [type pilote get_memory_string (à vérifier)]  (serveur : adaptateur_memoire)
  - /memoire/ecrire_chaine  [type pilote set_memory_string (à vérifier)]  (serveur : adaptateur_memoire)
  - /memoire/gerer_flux  [type pilote manage_data_stream (à vérifier)]  (serveur : adaptateur_memoire)
"""
