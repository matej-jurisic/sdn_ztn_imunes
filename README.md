# Diplomski projekt 2025-2026

## Upute za pokretanje

- dohvatiti simple_sdn.imn IMUNES topologiju
- dohvatiti switch.sh, controller.sh i simple_controller.py iz scripts foldera
- pokrenuti server koji će posluživati te 3 datoteke kako bi ih računala unutar IMUNES simulacije mogla dohvatiti (npr. python3 -m http.server 8000)
- otvoriti simple_sdn.imn u IMUNES-u i pokrenuti eksperiment
- na pc1, pc2 i pc3:
```bash
	ip addr flush eth0
	ip addr add 10.0.0.x/24 dev eth0
```
  gdje x odgovara rednom broju računala
- na pc4 i pc5:
```bash
	echo "nameserver 8.8.8.8" > /etc/resolv.conf
	apt-get update
	apt-get install wget
```
- na pc4:
```bash
	wget http://10.0.3.21:8000/switch.sh
	chmod +x switch.sh
	./switch.sh	# switch.sh će preuzeti potrebne pakete, pokrenuti virtualni switch te mu dodijeliti sučelja na koja su spojeni pc1, pc2 i pc3
```
- na pc5:
```bash
	wget http://10.0.4.21:8000/controller.sh
	wget http://10.0.4.21:8000/simple_controller.py
	chmod +x controller.sh
	./controller.sh		# controller.sh će preuzeti potrebnu verziju pythona (3.9.18)
	python3.9 -m venv ryu-env
	source ryu-env/bin/activate
	pip install "ryu==4.34" "eventlet==0.30.2" "greenlet==2.0.2" "setuptools==57.5.0"
	ryu-manager simple_controller.py
```
- zbog filtriranja po izvorišnoj IP adresi (dozvoljene adrese su 10.0.0.1 i 10.0.0.2), sada bi komunikacija između pc1 i pc2 trebala raditi, a između pc1 i pc3, te pc2 i pc3 ne

	
