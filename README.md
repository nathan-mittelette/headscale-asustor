# headscale-native pour NAS ASUSTOR (ADM)

[![Licence MIT](https://img.shields.io/badge/licence-MIT-blue.svg)](LICENSE)

> English summary: native **APKG 2.0** package of [Headscale](https://headscale.net) for ASUSTOR NAS (x86-64, ADM, no Docker). This README is in French.

Package communautaire non officiel **APKG 2.0** de [Headscale](https://headscale.net) pour les NAS ASUSTOR **x86-64** sous ADM, **sans Docker**. Le paquet n'est pas publié ni maintenu par le projet Headscale ou par ASUSTOR.

- Identifiant App Central : `headscale-native` (distinct du package Docker officiel, donc cohabitation possible si les ports sont ajustés des deux côtés)
- Binaire : release officielle upstream `headscale_<version>_linux_amd64`, téléchargée à chaque build, **jamais committée** dans ce dépôt, intégrité vérifiée en **sha256** contre `checksums.txt` publié par upstream
- Version logicielle et version de package découplées : Headscale `0.29.8` → package `0.29.8.r1`

## Prérequis

- NAS ASUSTOR x86-64, ADM 4.3.0 ou supérieur
- Port **8080** libre sur le NAS (HTTP/API Headscale). Les ports 9090 (métriques) et 50443 (gRPC) ne sont liés qu'à `127.0.0.1`
- Espace disque : le binaire fait ~50 Mo, la base SQLite est créée à la première exécution

## Téléchargement

Les `.apk` sont publiés dans les [Releases GitHub de ce dépôt](https://github.com/nathan-mittelette/headscale-asustor/releases), nommés `headscale-native_<version>.r1_x86-64.apk`.

## Installation

1. Télécharger le `.apk` sur votre machine.
2. Dans ADM : **App Central → Gérer (⚙) → Installation manuelle**.
3. Sélectionner le fichier `.apk` téléchargé, puis valider l'installation.

À la première installation, le script `post-install.sh` crée :

- le répertoire de données `/usr/local/AppData/headscale-native/`
- la configuration initiale `/usr/local/AppData/headscale-native/config.yaml`

## Chemins sur le NAS

| Élément | Chemin |
|---|---|
| Binaire | `/usr/local/AppCentral/headscale-native/bin/headscale` |
| Script de cycle de vie (SSH) | `/usr/local/AppCentral/headscale-native/scripts/start-stop-status` |
| Hook appelé par ADM | `/usr/local/AppCentral/headscale-native/CONTROL/start-stop.sh` (délègue au script ci-dessus) |
| Configuration | `/usr/local/AppData/headscale-native/config.yaml` |
| Base SQLite | `/usr/local/AppData/headscale-native/headscale.db` |
| Clé Noise | `/usr/local/AppData/headscale-native/noise_private.key` |
| Socket Unix CLI | `/usr/local/AppData/headscale-native/headscale.sock` |
| PID | `/usr/local/AppData/headscale-native/headscale.pid` |
| Logs | `/usr/local/AppData/headscale-native/headscale.log` |
| Exemple de config upstream (référence, tag correspondant) | `/usr/local/AppCentral/headscale-native/etc/config-example-upstream.yaml` |

`/usr/local/AppData/headscale-native/` est un volume géré par ADM : il **survit aux mises à jour et réinstallations** du package.

## Première configuration

Éditer en SSH : `/usr/local/AppData/headscale-native/config.yaml`

À renseigner impérativement :

- `server_url` : URL **publique** utilisée par vos clients Tailscale, ex `https://vpn.example.com` (à l'installation, l'IP LAN du NAS est renseignée automatiquement ; à remplacer par votre domaine public)
- `dns.base_domain` : domaine de base du MagicDNS, ex `vpn.example.com`

Valider la configuration :

```sh
/usr/local/AppCentral/headscale-native/bin/headscale configtest -c /usr/local/AppData/headscale-native/config.yaml
```

Puis créer votre premier utilisateur et une clé d'enregistrement :

```sh
HS=/usr/local/AppCentral/headscale-native/bin/headscale
CFG=/usr/local/AppData/headscale-native/config.yaml
$HS -c $CFG users create admin
$HS -c $CFG preauthkeys create -u admin -e 24h
```

Connecter un client Tailscale avec `server_url` + la preauth key, puis approuver :

```sh
$HS -c $CFG nodes list
$HS -c $CFG nodes register -u admin -i <node-id>   # ou via la clé pré-authentifiée
```

Note : les versions récentes de Headscale ne fournissent plus de sous-commande `headscale generate config` (vérifié sur les sources v0.23.0 à v0.29.8 : seul `generate private-key` existe). La configuration initiale est donc générée à partir du modèle embarqué `apkg/etc/config.yaml.default` (schéma validé avec `headscale configtest`), et l'exemple officiel correspondant au tag packagé est embarqué en référence (`etc/config-example-upstream.yaml`).

## Relancer le service

Depuis ADM : **App Central → désactiver puis réactiver** l'application `Headscale (native)`.

En SSH :

```sh
/usr/local/AppCentral/headscale-native/scripts/start-stop-status start
/usr/local/AppCentral/headscale-native/scripts/start-stop-status stop
/usr/local/AppCentral/headscale-native/scripts/start-stop-status restart
/usr/local/AppCentral/headscale-native/scripts/start-stop-status status
```

Le script gère un fichier PID, détecte un processus déjà lancé (par son exécutable réel via `/proc/*/exe`, donc un éventuel processus Docker homonyme n'est pas touché), et arrête proprement par **SIGTERM** puis **SIGKILL** en repli, sans laisser de processus orphelin. Aucun systemd n'est utilisé : le cycle de vie passe uniquement par le script appelé par ADM.

## Mise à jour

1. Télécharger le nouveau `.apk`.
2. ADM : **App Central → Gérer → Installation manuelle**, sélectionner le nouveau `.apk` : il est installé **par-dessus** l'existant.
3. Les données (`config.yaml`, base SQLite, clés) dans `/usr/local/AppData/headscale-native/` sont **conservées**.
4. Réactiver l'application dans App Central.

## Limitations

- Pas de mise à jour automatique côté utilisateur : installer le nouveau `.apk` manuellement (un package est publié automatiquement chaque semaine si une release upstream n'a pas encore de package correspondant).
- Le port **8080** doit être libre (réservé via `register.port` dans `config.json`). Pour changer le port d'écoute : modifier `listen_addr` dans `config.yaml`.
- Cohabitation avec la version Docker de Headscale : possible uniquement si les ports sont ajustés (ex : Docker sur 8081, natif sur 8080).
- `server_url` doit être renseignée manuellement lors de la première installation pour un accès depuis l'extérieur.

## Sécurité

- Le binaire upstream n'est **jamais committé** ; il est téléchargé depuis les releases GitHub officielles de `juanfont/headscale` et son **sha256 est vérifié contre `checksums.txt`** (publié par upstream) à chaque build, en CI comme en local (`build.sh` échoue en cas d'incohérence).
- Aucun secret n'est requis par la pipeline (utilisation du `GITHUB_TOKEN` standard).
- Licence de **Headscale : BSD 3-Clause** (Copyright (c) 2020, Juan Font) — texte embarqué dans `apkg/CONTROL/license/LICENSE.txt`, sources amont : <https://github.com/juanfont/headscale>.
- Licence des scripts de packaging et de la configuration CI de ce dépôt : [MIT](LICENSE). Voir les [notices tierces](THIRD_PARTY_NOTICES.md) pour la distinction avec les fichiers amont.

## Build local (sans CI)

Prérequis : `bash`, `python3`, `jq`, `tar`, `sha256sum`, et `gh` (authentifié) ou `curl`.

```sh
make build VERSION=0.29.8
# ou
./build.sh 0.29.8
```

Le script : valide le format semver, vérifie que le tag `v0.29.8` existe upstream, télécharge `headscale_0.29.8_linux_amd64` + `checksums.txt`, vérifie le sha256, injecte la version de package `0.29.8.r1` dans `config.json` et `changelog.txt`, assemble l'arborescence dans `build/apkg-src/`, produit le `.apk` dans `dist/`, puis le valide (structure APKG 2.0, binaire présent et exécutable, scripts exécutables, icône 256x256, sha256 du binaire embarqué).

Vérifier un `.apk` sans NAS :

```sh
python3 tools/validate_apk.py dist/headscale-native_0.29.8.r1_x86-64.apk --version 0.29.8.r1
unzip -l dist/headscale-native_0.29.8.r1_x86-64.apk   # apkg-version, control.tar.gz, data.tar.gz
```

## CI GitHub Actions

- **build-headscale-native** (`workflow_dispatch`, input `version`) : télécharge et vérifie le binaire, injecte la version, package via [`asustor-contrib/ga-package-asustor-app@v2`](https://github.com/asustor-contrib/ga-package-asustor-app), valide le `.apk`, publie un artefact, crée le tag `v<version>.r1` et la **release GitHub** avec le `.apk` et les notes upstream.
- **check-upstream-headscale** (hebdomadaire, lundi 06:00 UTC, + manuel) : détecte la dernière release upstream et déclenche automatiquement **build-headscale-native** si aucun package correspondant n'existe (création du tag `v<version>.r1` et de la release GitHub).

## Structure du dépôt

```
apkg/
  CONTROL/
    config.json              # métadonnées APKG 2.0 (version injectée par le build)
    description.txt
    changelog.txt
    icon.png                 # 256x256
    license/LICENSE.txt      # BSD-3-Clause upstream
    start-stop.sh            # hook appelé par ADM -> scripts/start-stop-status
    pre-uninstall.sh         # arrêt propre avant désinstallation
    post-install.sh          # crée /usr/local/AppData/headscale-native/ + config initiale
  bin/                       # .gitkeep : le binaire y est déposé au build, jamais committé
  etc/config.yaml.default    # modèle de configuration initiale
  scripts/start-stop-status  # start|stop|restart|status, PID, SIGTERM puis SIGKILL
tools/
  apkg_create.py             # packager APKG 2.0 local (équivalent apkg-tool.py create)
  validate_apk.py            # validation du .apk sans NAS
  make_icon.py               # régénère apkg/CONTROL/icon.png
build.sh                     # build local complet
.github/workflows/           # build manuel + veille hebdomadaire upstream
```

## Communauté

- [Contribuer à ce dépôt](CONTRIBUTING.md) : bugs, pull requests, publication d'une release
- [Code de conduite](CODE_OF_CONDUCT.md)
- [Signaler une vulnérabilité en privé](SECURITY.md)
- [Propriétaires du code](.github/CODEOWNERS) (`CODEOWNERS`)
- Licence : [MIT pour le packaging](LICENSE) ; voir [les notices tierces](THIRD_PARTY_NOTICES.md) pour Headscale.

Références : [guide officiel APKG 2.0 (rev 5.1.0)](https://downloadgb.asustor.com/developer/App_Central_Developer_Guide_5.1.0_20251010.pdf), [action de packaging communautaire](https://github.com/asustor-contrib/ga-package-asustor-app), [releases Headscale](https://github.com/juanfont/headscale/releases).
