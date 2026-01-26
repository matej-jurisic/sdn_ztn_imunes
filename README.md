# SDN Zero Trust Network (ZTN) s IMUNES-om

Ovaj projekt implementira **Zero Trust Network (ZTN)** arhitekturu unutar **IMUNES** mrežnog emulatora koristeći **SDN (Software-Defined Networking)** principe. Sustav se temelji na dinamičkom upravljanju mrežnim poltikama i autorizaciji korisnika putem Ryu kontrolera i postavljanjem prava Policy dashboarda.

## Instalacija i Setup

Prije pokretanja eksperimenta u IMUNES-u, potrebno je izgraditi Docker slike za specifične mrežne entitete. Pokrenite sljedeće naredbe u korijenskom direktoriju projekta:

```bash
sudo docker build -f Dockerfile.controller -t imunes/sdn:controller .
sudo docker build -f Dockerfile.hostapd -t imunes/sdn:hostapd .
sudo docker build -f Dockerfile.openvs -t imunes/sdn:openvs .
sudo docker build -f Dockerfile.policy -t imunes/sdn:policy .
sudo docker build -f Dockerfile.device -t imunes/sdn:device .
sudo docker build -f Dockerfile.radius -t imunes/sdn:radius .

```

Pokrenuti simulaciju naredbom:
```bash
sudo imunes simple_sdn.imn
```

Pri pokretanju eksperimenta imunes će javiti grešku postavljanja na čvoru hostapd_r, ova greška se može ignorirati za sada.

### Topologija

![topologija](images/image.png)

| Grupa                                         | Nodeovi                                            | Uloga u mreži / funkcija                                                                          |
| --------------------------------------------- | -------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| **PC uređaji (interni)**              | pc1, pc2, pc3, pc6, pc7 | Klijenti unutar mreže, testiraju pristup SDN i LAN segmentima, koriste statičke adrese i ne prijavljuju se u mrežu.    |
| **PC uređaji (vanjski)** | pc8                                          | Klijent spojen na vanjski dio mreže preko hostapd_r pristupne točke. Koristi 802.1X autentikaciju i DHCP dodjelu adrese kako bi dobio pristup unutarnjoj mreži.      |
| **SDN switchevi**                             | sdn_sw1, sdn_sw2, sdn_sw3          | Open vSwitch, upravljani SDN controllerom; kontroliraju tok prometa u mreži.               |
| **SDN controller**                            | sdn_controller                                | Centralno upravlja SDN switchevima, programira tokove prometa.                      |
| **Tradicionalni LAN switch**                  | switch1                                    | Povezuje uređaje u LAN segmentu; omogućuje osnovnu Layer 2 komunikaciju.                          |
| **DHCP server**                               | dhcp                                   | Dodjeljuje IP adrese krajnjim uređajima. |
| **RADIUS server**                             | radius                                        | Autentikacija korisnika (802.1X), koristi se za hostapd autentikaciju i pristup.                          |
| **Policy / API server**                       | policy_api                                   | Upravljanje mrežnim politikama i pravilima kroz koja dalje implementira SDN kontroler.                                    |
| **Router / Hostapd AP**                       | hostapd_r                                  | Pristupna točka, DHCP relay, prosljeđivanje prometa između SDN i bežične mreže.           |
| **External / NAT gateway**                    | ext1                                         | Omogućuje pristup klijentu za upravljanje policyi API-jem.         |



### Policy API

Pri pokretanju eksperimenta policy API će biti popunjen podatcima bitnima za ovaj primjer:

- Korisnici: DHCP Server, Hostapd AP, SDN Controller, testuser
- Resursi: Policy API, Lab Server
- Uređaji: dhcp (10.0.5.5), hostapd_r(10.0.0.1), policy_api(10.0.0.28), pc7(10.0.0.27), pc6(10.0.0.26), radius(10.0.4.10)
- DodijeljeniResursi: pc7 <-> Lab Server, policy_api <-> Policy API
- PravaPristupa: 
    - Korisnik "DHCP Server" -> Resurs "Policy API"
    - Korisnik "Hostapd AP" -> Resurs "Policy API"
    - Korisnik "SDN Controller" -> Resurs "Policy API"
    - Korisnik "testuser" -> Resurs "Lab Server"

### Konfiguracija Policy Node-a

Kako biste pristupili **Frontend sučelju Policy Managera** s vašeg lokalnog računala, potrebno je:

1. Dodijeliti IP adresu `policy` čvoru (eth1) koja je rutabilna s vašeg host sustava.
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

### 2. Autentikacija uređaja

Na čvoru `pc8`, potrebno je aktivirati skriptu koja redom obavlja hostapd autentikaciju, dhcp dodjelu adrese i obavještavanje policy API-ja

```bash
/authenticate.sh

```


### 3. Provjera pristupa

- pc8 -> Policy API

![alt text](images/image-1.png)

- pc8 -> Lab Server

![alt text](images/image-2.png)

Prvi paket se trenutno izgubi, sdn kontroler treba nadograditi da ga propusti.

- Pregled postavljanja politika u sdn kontroleru

![alt text](images/image-4.png)

---

## Napomene

* Open vSwitch čvorovi moraju biti povezani "direct" linkovima.
* pc8 sa hostapd čvorom mora biti povezan "direct" linkovima.

---