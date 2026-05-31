def get_role():
    """Retourne le rôle de l'agent actuel"""
    # Peut être overriden par le SOUL.md du profil
    return "coder"  # valeur par défaut

def load_my_queue():
    """Charge la queue pré-filtrée"""
    role = get_role()
    uri = f"taskmajor://{{role}}/tasks"
    return mcp_taskmajor.read_resource(uri)

def get_next_task():
    """Retourne la meilleure tâche suivante selon les règles"""
    tasks = load_my_queue()
    if not tasks:
        return None
    # Logique intelligente (energy, phase, priority)
    return sorted(tasks, key=lambda t: (t.get('priority', 999), t.get('difficulty', 999)))[0]

def advance_phase(task_id: str):
    """Passe à la phase suivante logique"""
    current = mcp_taskmajor.get_task(task_id)
    phase_map = {
        "discovery": "planning",
        "planning": "implementation",
        "implementation": "review",
        "review": "testing",
        "testing": "deployment",
        "deployment": "done"
    }
    next_phase = phase_map.get(current['phase'])
    if next_phase:
        mcp_taskmajor.modify(task_id, {"phase": next_phase})

def create_subtask(parent_id: str, goal: str, owner: str, phase: str = "implementation", **kwargs):
    """Crée une sous-tâche liée"""
    data = {
        "description": goal,
        "owner": owner,
        "phase": phase,
        "depends": [parent_id],
        **kwargs
    }
    return mcp_taskmajor.create(data)
