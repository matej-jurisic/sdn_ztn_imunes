# SDN Zero Trust Network (ZTN) s IMUNES-om

Ovaj projekt implementira **Zero Trust Network (ZTN)** arhitekturu unutar **IMUNES** mrežnog emulatora koristeći **SDN (Software-Defined Networking)** principe. Sustav se temelji na dinamičkom upravljanju mrežnim poltikama i autorizaciji korisnika putem Ryu kontrolera i postavljanjem prava Policy dashboarda.

## Instalacija i Setup

Prije pokretanja eksperimenta u IMUNES-u, potrebno je izgraditi Docker slike za specifične mrežne entitete. Pokrenite sljedeće naredbe u korijenskom direktoriju projekta:

```bash
sudo docker build -f Dockerfile.controller -t imunes/sdn:controller .
sudo docker build -f Dockerfile.hostapd -t imunes/sdn:hostapd .
sudo docker build -f Dockerfile.openvs -t imunes/sdn:openvs .
sudo docker build -f Dockerfile.policy -t imunes/sdn:policy .

```

### Konfiguracija Policy Node-a

Kako biste pristupili **Frontend sučelju Policy Managera** s vašeg lokalnog računala, potrebno je:

1. Dodijeliti IP adresu `policy` čvoru koja je rutabilna s vašeg host sustava.
2. Osigurati mrežnu povezanost između Docker kontejnera i lokalnog sučelja.

---

## Pokretanje sustava

Nakon što su Docker slike izgrađene i eksperiment je pokrenut u IMUNES-u, slijedite ove korake:

### 1. Pokretanje SDN Kontrolera

Na čvoru `sdn_controller`, potrebno je aktivirati Python virtualno okruženje i pokrenuti Ryu aplikaciju:

```bash
source ryu-env/bin/activate
ryu-manager main.py

```

### 2. Simulacija Autentifikacije (Hostapd)

`hostapd` čvor služi za simulaciju prijave korisnika. Za testiranje sustava, možete ručno upisivati logove u testnu datoteku:

```bash
echo "2026-01-20T21:53:54.293347+00:00 hostapd hostapd: eth2: STA 42:00:aa:00:00:0c IEEE 802.1X: old identity 'matej@example.com' updated with User-Name from Access-Accept 'matej@example.com'" >> test_syslog.log

```

*Ova naredba simulira uspješnu IEEE 802.1X autentifikaciju korisnika `matej@example.com`.*

---

## Arhitektura čvorova

| Čvor | Opis |
| --- | --- |
| **Controller** | Centralni mozak (Ryu) koji upravlja protokom prometa na temelju identiteta. |
| **Hostapd** | Simulira pristupnu točku i logira autentifikacijske događaje. |
| **OpenVS** | Open vSwitch koji vrši prosljeđivanje paketa prema instrukcijama kontrolera. |
| **Policy** | Upravljački čvor za definiranje sigurnosnih pravila (s web sučeljem). |

---

## Napomene

* Open vSwitch čvorovi moraju biti povezani "direct" linkovima.
* Logovi na `hostapd` čvoru moraju biti u točnom formatu kako bi ih parser unutar kontrolera mogao pročitati.

---