## Description

<!-- Décrivez le changement et le problème qu'il résout -->

## Type de changement

- [ ] Correction (packaging, scripts, CI)
- [ ] Documentation
- [ ] Refactoring sans changement de comportement
- [ ] Autre

## Vérifications effectuées

- [ ] `./build.sh <version>` passe de bout en bout (tag vérifié, téléchargement, sha256, packaging, validation)
- [ ] `python3 tools/validate_apk.py dist/*.apk --version <version-package>` OK
- [ ] `sh -n` OK sur tous les scripts shell modifiés
- [ ] Workflows YAML valides (`python3 -c "import yaml; yaml.safe_load(open(f))"`)
- [ ] Aucun binaire `headscale` ni `.apk` committé
- [ ] README à jour si un comportement documenté a changé
