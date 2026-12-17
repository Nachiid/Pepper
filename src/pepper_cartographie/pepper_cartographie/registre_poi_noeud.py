"""
Nœud ROS 2 : registre_poi
Paquet    : pepper_cartographie
Rôle      : Registre des points d'intérêt (œuvres, toilettes, sortie, accueil), chargé depuis data/pois.yaml et data/oeuvres.yaml.

Sert (serveur) :
  - /cartographie/obtenir_poi  [ObtenirPoi]  (clients : superviseur_guide, gestionnaire_navigation)
  - /cartographie/lister_pois  [ListerPois]  (clients : serveur_tablette, superviseur_guide)
  - /cartographie/sauvegarder_poi  [SauvegarderPoi]  (clients : exploration)
"""
