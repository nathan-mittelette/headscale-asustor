# Politique de sécurité

## Signaler une vulnérabilité

**Ne créez pas d'issue publique pour une vulnérabilité.**

Signalez-la en privé via l'onglet **Security → Advisories → « Report a vulnerability »** de ce dépôt :
https://github.com/nathan-mittelette/headscale-asustor/security/advisories/new

ou par email à nathan-mittelette@users.noreply.github.com.

Accusé de réception sous 7 jours ; nous visons une correction ou une mesure d'atténuation sous 30 jours selon la criticité.

## Périmètre

**En scope** : les scripts de packaging (`apkg/`, `build.sh`, `tools/`), les workflows CI (`.github/workflows/`), la configuration APKG (`config.json` et le cycle de vie).

**Hors scope** : les vulnérabilités du binaire **Headscale** lui-même. Signalez-les upstream via les [Security Advisories de juanfont/headscale](https://github.com/juanfont/headscale/security/advisories) ; la version corrigée est ensuite intégrée ici via le workflow de build.

## Mesures en place

- Le binaire upstream n'est **jamais committé** : il est téléchargé depuis les releases GitHub officielles et son **sha256 est vérifié contre `checksums.txt`** publié par upstream, à chaque build (CI et local).
- Aucun secret n'est requis ni stocké dans ce dépôt ; la CI n'utilise que le `GITHUB_TOKEN` standard du runner.
- Les scripts de cycle de vie ne tuent que le processus appartenant exactement au binaire installé (via `/proc/*/exe`), avec SIGTERM avant SIGKILL : pas de suppression de processus étrangers (y compris un éventuel headscale Docker).
