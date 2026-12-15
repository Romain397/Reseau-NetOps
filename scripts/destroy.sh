#!/usr/bin/env bash
# Ne supprimer que les ressources de cette topologie, après sauvegarde locale.
set -euo pipefail
cd -- "$(dirname -- "$0")/.."
[[ ${1:-} == --confirm-netops ]] || { echo "Ajouter --confirm-netops pour supprimer le lab netops." >&2; exit 2; }
python3 scripts/prepare.py --check
[[ -d clab-netops && ! -L clab-netops ]]
python3 - <<'PY'
import json, pathlib, subprocess, yaml
topo = pathlib.Path('topology.yml').resolve()
model = yaml.safe_load(topo.read_text())
assertion = model['name'] == 'netops' and model['mgmt']['network'] == 'netops-mgmt'
if not assertion:
    raise SystemExit('Nom du laboratoire inattendu')
expected = {'clab-netops-' + name for name in model['topology']['nodes']}
data = json.loads(subprocess.check_output(['docker','network','inspect','netops-mgmt']))[0]
if {c['Name'] for c in data['Containers'].values()} != expected:
    raise SystemExit('Réseau partagé ou laboratoire incomplet. Examiner docker ps -a.')
for item in json.loads(subprocess.check_output(['docker','inspect',*sorted(expected)])):
    if item['Config']['Labels'].get('clab-topo-file') != str(topo):
        raise SystemExit('Autre topologie détectée')
PY
umask 077
backup=$(mktemp -d "$HOME/netops-backup.XXXXXXXX")
echo "Sauvegarde privée dans $backup"
git rev-parse HEAD > "$backup/revision"
cp topology.yml "$backup/"
if [[ -f topology.yml.annotations.json ]]; then cp topology.yml.annotations.json "$backup/"; fi
for file in configs/base/*.cfg; do
    name=$(basename "$file" .cfg)
    docker exec "clab-netops-$name" Cli -p 15 -c 'show running-config' > "$backup/$name.cfg"
    grep -Fxq "hostname $name" "$backup/$name.cfg"
done
sudo -n tar -cf - clab-netops > "$backup/lab.tar"
tar -tf "$backup/lab.tar" > /dev/null
sudo -n containerlab destroy -t topology.yml --cleanup
[[ ! -e clab-netops ]]
test -z "$(docker ps -a --filter label=containerlab=netops -q)"
echo "Laboratoire netops supprimé."
