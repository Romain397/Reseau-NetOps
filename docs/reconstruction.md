# Reconstruire le laboratoire partagé

Depuis LAB, dans `~/Reseau-NetOps`, prévenir le groupe avant toute interruption.
Pour observer le laboratoire sans le modifier, utiliser `sudo -n containerlab inspect -t topology.yml`.

## J1 — Cycle de base

1. Vérifier la révision Git, les deux images locales et l’espace disque. Exécuter `python3 scripts/prepare.py --check`.
2. Pour retirer le laboratoire complet, exécuter `bash scripts/destroy.sh --confirm-netops`. Le script contrôle le chemin de topologie et les treize membres du réseau. Il archive le répertoire Containerlab, les configurations actives, les annotations éventuelles et la révision dans un dossier privé du compte LAB. Ces fichiers peuvent contenir des secrets. Les conserver hors de Git.
3. Pour recréer les treize nœuds de base, exécuter `bash scripts/deploy.sh`. Le répertoire clab-netops est régénéré. Le dessin personnel reste à côté de topology.yml.
4. Attendre la disponibilité des CLI EOS et lancer `python3 scripts/verify.py`. Les 61 contrôles couvrent les interfaces et le voisinage direct.

En cas d’erreur, lire les journaux dans `reports/` et comparer les nœuds à `topology.yml`. Un réseau incomplet ou contenant un équipement extérieur interrompt le script de suppression avant la destruction. La procédure cible exclusivement netops.

## Cycle complet avec service L3VPN

Sur LAB, vérifier les prérequis Docker, Containerlab, les images locales, OpenSSL, Python avec Jinja2 et PyYAML, Ansible avec les collections arista.eos et ansible.netcommon, et sudo sans interaction. La procédure utilise le compte NetOps.

| Situation | Commande depuis la racine du dépôt |
|---|---|
| Laboratoire absent, démarrer et provisionner | `bash scripts/rebuild.sh` |
| Laboratoire présent, sauvegarder, supprimer puis reconstruire | `bash scripts/rebuild.sh --confirm-netops` |
| Accès déjà configuré, rejouer les playbooks | `~/.local/bin/ansible-playbook playbooks/site.yml` |
| Vérifier le service existant sans le modifier | `~/.local/bin/ansible-playbook playbooks/checkup.yml` |

Le délai commun démarre avant les vérifications initiales et la sauvegarde. Il s’arrête après les contrôles de routage, les quatre communications internes et les huit tests croisés. Les deux intranets doivent donc être validés en moins de 1 200 secondes ou exactement à ce seuil. Les durées cumulées et la révision Git sont conservées dans `reports/rebuild.*/`. Les images sont déjà disponibles sur LAB.

Si une étape échoue, lire le premier échec dans `run.log`. Si le déploiement est complet, reprendre à partir de `python3 scripts/bootstrap.py` pour l’accès, puis rejouer les playbooks de configuration et de vérification. Pour prouver le délai de reconstruction, il faut ensuite refaire un cycle intégral chronométré.
