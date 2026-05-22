Tester la CLI `taskmajor`

Prérequis: activez le virtualenv du projet ou installez le paquet en editable.

1) Exécuter sans installer (itération rapide)

  python -m taskmajor.bootstrap.server --no-sync

2) Installer en editable et tester l'entrypoint

  python -m pip install -e .
  taskmajor --help
  taskmajor --no-sync

3) Vérifier création d'un répertoire local de sync

  taskmajor --sync-local-dir ~/.task_mcp/sync_server --no-sync
  ls -ld ~/.task_mcp/sync_server

4) Utiliser un taskrc/taskdata temporaires

  taskmajor --taskrc /tmp/tmptaskrc --taskdata /tmp/taskdata --no-sync

Notes:
- Ne pas passer de secret sur la ligne de commande (--sync-remote-secret n'est pas supporté).
- Pour appeler les outils MCP (sync, sync_status), démarrez le serveur puis utilisez le transport approprié (stdio/http).
