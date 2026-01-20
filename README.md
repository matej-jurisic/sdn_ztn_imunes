# Diplomski projekt 2025-2026

## Upute za pokretanje

- dohvatiti [switch_discovery.imn](switch_discovery.imn) IMUNES topologiju
- dohvatiti [switch.sh](./scripts/switch.sh) i [newHopeDiscoveryController.py](./scripts/newHopeDiscoveryController.py) iz scripts foldera

Najprije je potrebno kreirati docker image s potrebnom verzijom Pythona i paketima.

Pokrenuti Docker container:

```bash
vroot="imunes/template"
ULIMITS="--ulimit nofile=10240:10240 --ulimit nproc=65356:65536"
did=`docker run --detach --tty --net='bridge' $ULIMITS $vroot`
docker exec -it $did sh
```

NAPOMENA! Ovo se razlikuje od dosadašnjih zato što je dodan libbz2-dev.

Zatim unutar containera instalirati potrebne pakete i Python:

```bash
apt update
apt upgrade
apt-get install libssl-dev libffi-dev zlib1g-dev libbz2-dev build-essential wget openvswitch-switch openvswitch-common

wget https://www.python.org/ftp/python/3.9.18/Python-3.9.18.tgz
tar -xf Python-3.9.18.tgz
cd Python-3.9.18
./configure --enable-optimizations --with-ensurepip=install
make -j$(nproc)
make altinstall

cd ..
rm /Python-3.9.18.tgz
rm -fr Python-3.9.18

pip3.9 install "ryu==4.34" "eventlet==0.30.2" "greenlet==2.0.2" "setuptools==57.5.0"

exit
```

Zatim pronaći container ID pomoću:

```bash
docker ps -a
```

Dodati switch.sh skriptu za pokretanje Open vSwitcha u container:

```bash
docker cp path/to/switch.sh container_id:/
```

Dodati simple_controller.py u container:

```bash
docker cp path/to/newHopeDiscoveryController.py container_id:/
```

Alternativna dodavanju datoteka direktno u container je korištenje hcp naredbe.

Spremiti novi Docker image:

```bash
docker commit container_id imunes/template:sdn
```

Pokrenuti simple_sdn.imn:

```bash
imunes switch_discovery.imn
```

Pokrenuti eksperiment.

Na sdn_switch:

```bash
chmod +x switch.sh
./switch.sh
```

Na sdn_controller:

```bash
python3.9 -m venv ryu-env
source ryu-env/bin/activate
ryu-manager newHopeDiscoveryController.py
```

PROBLEM: Zbog nepoznatih razloga link discovery ne radi. LLDP paketi se šalju ali ne dolaze do controllera.
	
