# SDN Zero Trust Network (ZTN) s IMUNES-om

Ovaj projekt implementira **Zero Trust Network (ZTN)** arhitekturu unutar **IMUNES** mrežnog emulatora koristeći **SDN (Software-Defined Networking)** principe. Sustav se temelji na dinamičkom upravljanju mrežnim poltikama i autorizaciji korisnika putem Ryu kontrolera i postavljanjem prava Policy dashboarda.

## Instalacija i Setup

Prije pokretanja eksperimenta u IMUNES-u, potrebno je izgraditi Docker slike za specifične mrežne entitete. Pokrenite sljedeće naredbe u korijenskom direktoriju projekta:

```bash
sudo docker build -f Dockerfile.controller -t imunes/sdn:controller .
sudo docker build -f Dockerfile.hostapd -t imunes/sdn:hostapd .
sudo docker build -f Dockerfile.openvs -t imunes/sdn:openvs .
sudo docker build -f Dockerfile.device -t imunes/sdn:device .
sudo docker build -f Dockerfile.radius -t imunes/sdn:radius .
sudo docker build -f Dockerfile.policy -t imunes/sdn:policy .
```

Također je potrebno osigurati da je učitan `openvswitch` modul na računalu na kojem se pokreće eksperiment. To se može provjeriti korištenjem naredbe:
```bash
lsmod | grep openvswitch
```

U slučaju da je ispis prazan, modul se učita naredbama:
```bash
sudo modprobe openvswitch
echo openvswitch | sudo tee /etc/modules-load.d/openvswitch.conf
```

Pokrenuti simulaciju naredbom:
```bash
sudo imunes simple_sdn.imn
```

Pri pokretanju eksperimenta imunes će javiti grešku postavljanja na čvoru hostapd_r, ova greška se može ignorirati.

### Topologija

![Prikaz topologije mreže](images/topology.png)

| Grupa                                         | Nodeovi                                            | Uloga u mreži / funkcija                                                                          |
| --------------------------------------------- | -------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| **PC uređaji (interni)**              | pc1, pc2, pc3, pc6, pc7 | Klijenti unutar mreže, testiraju pristup SDN i LAN segmentima, koriste statičke adrese i ne prijavljuju se u mrežu.    |
| **PC uređaji (vanjski)** | pc8, pc9                                          | Klijenti spojen na vanjski dio mreže preko hostapd_r pristupne točke. Koristi se 802.1X autentikacija i DHCP dodjela adresa kako bi klijent dobio pristup unutarnjoj mreži.      |
| **Bridge**                    | pc10                                         | Spaja hostapd pristupnu točku i vanjske klijente u bridge         |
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

- Korisnici: DHCP Server, Hostapd AP, SDN Controller, testuser, newuser
- Resursi: Policy API, Lab Server, Db Server
- Uređaji: dhcp (10.0.5.5), hostapd_r(10.0.0.1), policy_api(10.0.0.28), pc7(10.0.0.27), pc6(10.0.0.26), radius(10.0.4.10)
- DodijeljeniResursi: pc7 <-> Lab Server, policy_api <-> Policy API, pc6 <-> Db Server
- PravaPristupa: 
    - Korisnik "DHCP Server" -> Resurs "Policy API"
    - Korisnik "Hostapd AP" -> Resurs "Policy API"
    - Korisnik "SDN Controller" -> Resurs "Policy API"
    - Korisnik "testuser" -> Resurs "Lab Server"
    - Korisnik "newuser" -> Resurs "Db Server"

### Konfiguracija Policy Node-a

Kako biste pristupili **Frontend sučelju Policy Managera** s vašeg lokalnog računala, IP adresa 'policy' čvora (eth1) mora biti rutabilna s vašeg host sustava.

Sučelju se može pristupiti izvan eksperimenta preko vrata **5173**.
Unutar sučelja se mogu vidjeti svi korisnici, uređaji, resursi i aktivne politike unutar mreže. Moguće je i dodavanje novih korisnika, uređaja, resursa i politika te mijenjanje postojećih politika u mreži.
Politike se definiraju između korisnika i resursa, pri čemu resurs mora biti dodijeljen nekom uređaju. To znači da tipični workflow izgleda ovako:
- Na kartici "Users" dodati novog korisnika
- Na kartici "Devices" dodati uređaj i dodijeliti mu kreiranog korisnika
- Na kartici "Resources" dodati resurs kojem se želi pristupiti
- Na kartici "Devices", pritiskom na gumb "Assign to Resource", dodijeliti resurs uređaju na kojem se nalazi
- Na kartici "Policies" dodati politiku između kreiranih korisnika i resursa

Napomena: uređaj na kojem se nalazi resurs ne mora imati dodijeljenog korisnika.

Izgled sučelja za ovaj primjer:

![Prikaz web sučelja Policy API-a](images/policies.png)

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

Na čvorovima `pc8` i `pc9` potrebno je aktivirati skriptu koja redom obavlja hostapd autentikaciju, dhcp dodjelu adrese i obavještavanje policy API-ja.
Nije bitno koji se čvor prijavi s kojim userom, ovdje je specificirano zbog daljnjeg prikazivanja rada primjera.

```bash
# pc8
/authenticate.sh testuser testing123

# pc9
/authenticate.sh newuser newuser123
```

Pokušaj pristupa različitim resursima nakon autentikacije za oba čvora:

![Pokušaj pristupa različitim resursima nakon autentikacije za oba čvora](images/sdn_access.png)

Razlog zašto ping s računala pc8 na adresu 10.0.0.27 prolazi je to što je unutar Policy Managera kreirana politika s postavkom *allow* za korisnika testuser prema resursu 10.0.0.27.  
Komunikaciju između ova dva uređaja moguće je zabraniti izmjenom postavke politike na *deny*. Tada Policy Manager obavještava kontroler o promjeni, nakon čega kontroler šalje aktualne politike prema switchevima koji sadrže zastarjele verzije. Primjer navedenoga nalazi se na slikama ispod.

Ispis kontrolera:

![Ispis kontrolera nakon primitka obavijesti o izmjenjenim politikama](images/policy_update.png)

Izvođenje naredbe ping:

![Ping s računala pc8 na 10.0.0.27](images/ping_failed.png)

Sučelje Policy Managera nakon izmjene:

![Izgled sučelja Policy Managera nakon izmjene politike](images/policy_manager_deny.png)

---

## Napomene

* Open vSwitch čvorovi moraju biti povezani "direct" linkovima.
* pc8 i pc9 sa pc10 čvorom moraju biti povezani "direct" linkovima, kao što i čvor pc10 sa čvorom hostapd_r.

---

## Provjera ispravnog rada / Debugging

* Policy API

Na policy_api node-u nakon pokretanja je moguće pokrenuti sljedeće naredbe za provjeru rada dotnet aplikacije:
```
cat /app/api_logs.txt | grep "Now listening"
# Očekivani izlaz: Now listening on: http://[::]:8080

curl -X GET http://localhost:8080/api/users
# Očekivani izlaz: JSON odgovor sa listom korisnika
```

* Openflow switchevi

Na node-u sdn_sw1 možemo provjeriti instalirana flow pravila:
```
ovs-ofctl -O OpenFlow13 dump-flows br0
```
Nakon prve autentikacije bilo kojeg uređaja na switchu moraju biti instalirana sljedeća flow pravila:
![alt text](images/flow_rules.png)

Ako pravila nedostaju, neće biti dozvoljena komunikacija hostapd <-> policy_api i dhcp <-> policy_api.
