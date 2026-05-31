---
name: taskmajor-agentic
description: Couche intelligente TaskMajor pour orchestration multi-agents pro (phases, owner, etc.)
version: 1.0.0
tags: [taskmanagement, orchestration, multiagent]
category: productivity
requires_mcp: [taskmajor]
---

## Usage
Ce skill donne à l'agent la capacité d'interagir proprement avec TaskMajor dans un setup multi-agents.

## Fonctions principales

**get_role()**  
Retourne le rôle de cet agent (défini dans le SOUL.md du profil).

**load_my_queue()**  
Charge automatiquement la resource correspondant à ton rôle (ex: taskmajor://coder/tasks).

**get_next_task()**  
Retourne la meilleure tâche suivante selon priority / difficulty / energy / phase.

**advance_phase(task_id)**  
Passe à la phase suivante logique après complétion.

**create_subtask(...)**  
Crée une sous-tâche liée avec owner et phase.

## Instructions pour l'agent

Au début de chaque session :
1. Appelle `load_my_queue()` pour voir tes tâches.
2. Utilise `get_next_task()` pour choisir la suivante.
3. Respecte toujours la `phase` et le `verification_level`.
