"""
Nœud ROS 2 : serveur_tablette
Paquet    : pepper_tablette
Rôle      : Sert les pages web de la tablette et remonte les choix tactiles du visiteur.

Publie :
  - /dialogue/intention  [IntentionVisiteur]  ->  superviseur_guide
S'abonne à :
  - /navigation/etat  [EtatNavigation]  <-  gestionnaire_navigation, exploration
  - /mission/etat  [EtatMission]  <-  superviseur_guide
Sert (serveur) :
  - /tablette/afficher  [AfficherContenu]  (clients : superviseur_guide)
Appelle (client) :
  - /cartographie/lister_pois  [ListerPois]  (serveur : registre_poi)
Liaison hors ROS 2 :
  - Tablette de Pepper (navigateur) : HTTP + WebSocket (pages web de pepper_tablette/web, choix tactiles du visiteur)
"""
