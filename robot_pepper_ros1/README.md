# Côté robot : Pepper (NAOqi, ROS 1)

Ce dossier décrit la partie qui tourne **côté Pepper / ROS 1**. Elle est reliée au reste du projet (ROS 2) uniquement par `ros1_bridge`.

```
Pepper (NAOqi) <-> pilote naoqi_driver (ROS 1) <-> ros1_bridge <-> /pont/* (ROS 2) <-> pepper_interface_robot
```

Seul le paquet `pepper_interface_robot` lit ou écrit les topics `/pont/*`.
La correspondance exacte des noms est dans `src/pepper_lancement/config/pont.yaml`.
