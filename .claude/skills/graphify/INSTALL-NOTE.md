# graphify — note d'installation (Mourad, 2026-11-30)

Skill copié depuis le paquet PyPI officiel `graphifyy` 0.9.123 (dépôt github.com/Graphify-Labs/graphify, licence Apache-2.0).
Installé SANS les « hooks » : `graphify install` voudrait aussi écrire ~/.claude/skills (global), ~/.claude/CLAUDE.md et enregistrer
des hooks PreToolUse/SessionStart qui s'exécutent avant les outils Read/Grep/Glob. Non fait : à ne faire qu'avec l'accord explicite de Mourad.
La commande `graphify` (CLI) n'est PAS installée : `uv tool install graphifyy` a été refusé par le contrôle de sécurité de la session.
Sans la CLI, le skill essaiera de l'installer lui-même au premier `/graphify`.
