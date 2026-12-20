# Contribuer à headscale-asustor

Merci de votre intérêt pour ce dépôt ! Ce projet empaquette [Headscale](https://headscale.net) nativement (APKG 2.0, sans Docker) pour les NAS ASUSTOR x86-64 sous ADM.

## Signaler un bug ou proposer une amélioration

- Ouvrez une [issue](https://github.com/nathan-mittelette/headscale-asustor/issues) (des modèles sont proposés à la création).
- Pour un bug : indiquez la version du `.apk`, la version d'ADM, le modèle de NAS, et joignez un extrait pertinent de `/usr/local/AppData/headscale-native/headscale.log`. Masquez les clés d’authentification, les noms de machines et les adresses privées avant de publier.
- Les questions d'utilisation de Headscale lui-même relèvent de la [documentation upstream](https://headscale.net/stable/) ou du [forum ASUSTOR](https://forum.asustor.com/).
- Une vulnérabilité de sécurité se signale **en privé**, voir [SECURITY.md](SECURITY.md).

## Proposer une modification (pull request)

Les pull requests vers ce dépôt sont réservées aux collaborateurs invités. Sans accès en écriture, décrivez votre proposition dans une [issue](https://github.com/nathan-mittelette/headscale-asustor/issues) ; pour une vulnérabilité, utilisez le canal privé indiqué dans [SECURITY.md](SECURITY.md).

1. Créez une branche du dépôt depuis `main` : `git checkout -b fix/ma-branche`.
2. Ne committez **jamais** le binaire `headscale` (`apkg/bin/headscale` est ignoré par `.gitignore`) ni aucun fichier `.apk`.
3. Testez localement avant de pousser :

   ```sh
   ./build.sh 0.29.8   # build complet : tag vérifié, téléchargement, sha256, packaging, validation
   python3 tools/validate_apk.py dist/headscale-native_0.29.8.r1_x86-64.apk --version 0.29.8.r1
   sh -n apkg/scripts/start-stop-status apkg/CONTROL/*.sh
   python3 -c "import yaml,glob; [yaml.safe_load(open(f)) for f in glob.glob('.github/**/*.yml', recursive=True)]"
   ```

4. Ouvrez une pull request en remplissant le [modèle de PR](.github/PULL_REQUEST_TEMPLATE.md). Les propriétaires du code ([.github/CODEOWNERS](.github/CODEOWNERS)) sont automatiquement désignés comme reviewers.

## Publier un package (mainteneurs)

Lancez le workflow **build-headscale-native** (déclenchement manuel) avec l'input `version` (ex : `0.29.8`) :

```sh
gh workflow run build-headscale-native --repo nathan-mittelette/headscale-asustor --ref main -f version=0.29.8
```

Le workflow télécharge le binaire officiel, vérifie son sha256 contre `checksums.txt` upstream, produit et valide le `.apk`, crée le tag `v<version>.r1` et la release GitHub. **Ne poussez jamais de tag ni de release depuis votre machine.**

Le workflow hebdomadaire **check-upstream-headscale** déclenche le build lorsqu'une release upstream n'a pas encore de package correspondant. Ce build publie le tag et la release après validation du paquet.

## Style de code

- Shell POSIX (`sh`) compatible BusyBox ADM dans `apkg/` : pas de bashismes.
- Fichiers en LF, scripts exécutables (bit `+x` conservé par git).
- Le binaire upstream n'est jamais committé.
- README mis à jour dès qu'un comportement documenté change.
