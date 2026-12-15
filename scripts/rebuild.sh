#!/usr/bin/env bash
# Chronomètre commun aux deux intranets, contrôles inclus.
set -euo pipefail
cd -- "$(dirname -- "$0")/.."
export PATH="$HOME/.local/bin:$PATH"
umask 077
mkdir -p reports
dir=$(mktemp -d reports/rebuild.XXXXXXXX)
echo "Rapport : $dir"
exec > >(tee "$dir/run.log") 2>&1
start=$(cut -d. -f1 /proc/uptime)
mark() {
    elapsed=$(( $(cut -d. -f1 /proc/uptime) - start ))
    printf '%s %s\n' "$elapsed" "$1" | tee -a "$dir/timing.txt"
}
trap 'mark echec' ERR
git rev-parse HEAD | tee "$dir/revision"
python3 scripts/prepare.py --check
command -v ansible-playbook
sudo -n true
for image in $(python3 -c "import yaml; f=yaml.safe_load(open('data/fabric.yml')); print(f['ceos_image'], f['host_image'])"); do
    docker image inspect "$image" --format '{{.Id}}'
done
if [[ ${1:-} == --confirm-netops ]]; then
    bash scripts/destroy.sh --confirm-netops
    mark suppression
elif [[ -d clab-netops || $# -gt 0 ]]; then
    echo "Laboratoire existant ou argument inconnu. Voir docs/reconstruction.md."
    exit 2
fi
bash scripts/deploy.sh
mark deploiement
python3 scripts/bootstrap.py
mark amorcage
ansible-playbook playbooks/site.yml
mark configuration
ansible-playbook playbooks/checkup.yml
mark service_valide
if ((elapsed > 1200)); then echo 'Seuil de 20 minutes dépassé'; exit 3; fi
echo "Deux intranets vérifiés en $elapsed secondes."
