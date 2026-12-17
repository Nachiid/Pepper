# Architecture en couches

| Couche Pepperoni | Paquet | Équivalent Autoware |
|---|---|---|
| Interface robot | `pepper_interface_robot` | Sensing + Vehicle Interface |
| Perception | `pepper_perception` | Perception |
| Carte | `pepper_cartographie` | Map |
| Localisation | `pepper_localisation` | Localization |
| Navigation | `pepper_navigation` | Planning + Control |
| Interaction | `pepper_dialogue` | HMI / API |
| Interaction | `pepper_gestes` | HMI / API |
| Interaction | `pepper_tablette` | HMI / API |
| Décision et sûreté | `pepper_superviseur` | System |

Référence : https://docs.autoware.org/main/design/autoware-architecture-v1/#high-level-architecture-design
