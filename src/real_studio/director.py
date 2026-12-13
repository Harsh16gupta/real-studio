"""Local, deterministic direction. Preference evidence stays project-scoped."""

from .catalog import database
from .contracts import Brief
from .inspiration import techniques
from .workspace import check_id


def taste(project: str, observation: str = "", decision: str = "inspect"):
    """Inspect, favor, dislike, forget or reset project observations."""
    check_id(project)
    with database() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS taste(
          project TEXT, observation TEXT, decision TEXT, updated TEXT,
          PRIMARY KEY(project,observation))""")
        if decision == "reset":
            db.execute("DELETE FROM taste WHERE project=?", (project,))
        elif decision == "forget":
            db.execute(
                "DELETE FROM taste WHERE project=? AND observation=?", (project, observation)
            )
        elif decision in ("favor", "dislike"):
            if observation not in {r["id"] for r in techniques()}:
                raise ValueError("Unknown observation")
            db.execute(
                "INSERT OR REPLACE INTO taste VALUES(?,?,?,CURRENT_TIMESTAMP)",
                (project, observation, decision),
            )
        elif decision != "inspect":
            raise ValueError("Unknown preference")
        return [
            dict(r)
            for r in db.execute(
                "SELECT * FROM taste WHERE project=? ORDER BY updated DESC,rowid DESC",
                (project,),
            )
        ]


def direct(hook, project, query, requested=None):
    rows = {r["id"]: r["observation"] for r in techniques()}
    preferences = {r["observation"]: r["decision"] for r in taste(project)}
    if requested and requested not in rows:
        raise ValueError("Unavailable inspiration")
    choice = requested or next(
        (i for i in preferences if i in rows and preferences[i] == "favor"),
        next((i for i in rows if preferences.get(i) != "dislike"), None),
    )
    hold = bool(choice and "hold" in rows[choice]["craft"].split())
    common = dict(version=2, hook=hook.revision, inspiration=(choice,) if choice else ())
    return (
        Brief(
            **common,
            variation="eclipse",
            premise="A request for time gathers weight.",
            opening="A single word under a crescent moon",
            turn="Hold the final word" if hold else "Let the last word rise",
            ending="Release the words back into the orbit",
            type_intent="hold" if hold else "rise",
        ),
        Brief(
            **common,
            variation="passage",
            premise="The view leaves while we ask it to stay.",
            opening="Find a moving horizon",
            turn="Withdraw the caption to reveal distance",
            ending="Leave the frame to the landscape",
            type_intent="subtitle",
            shot=query,
        ),
    )
