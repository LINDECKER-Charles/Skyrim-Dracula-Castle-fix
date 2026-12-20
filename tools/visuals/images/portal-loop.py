"""Fix 2: a familiar's home package restarts after every fight, cell load, alias change or AI re-evaluation, and the
original HO20_PetHomeScript played the portal sound and teleport on each restart. With the fix it teleports only an
actor that is alive, follows no one and is away from its home, and ignores restarts during a teleport: once."""
import data
import kit
from kit import AFTER_INK, BEFORE_INK, BOLD, INK, INK_DIM, LIGHT, PAPER

NAME = "portal-loop"
SIZE = (1600, 900)
STAMP = False

SCRIPT = "HO20_PetHomeScript"
X0, X1 = 330, 1545
BEFORE_Y, AFTER_Y = 395, 650  # centre lines of the two tracks


def facts(assets):
    src = assets.src
    src.doc("A sandbox package restarts after every fight, cell load, alias change or AI re-evaluation")
    src.doc("waits 2 s and moves the actor home **every time** its home package (re)starts")
    src.doc("ignores package restarts while a teleport is running")
    src.doc("teleports only an actor that is alive, not a teammate, not in `CurrentFollowerFaction`, and away from its "
            "home marker")
    for code in ("MAGConjurePortal.Play(pet)", "MGTeleportOutEffect.Play(pet, 3)", "Utility.Wait(2)",
                 "pet.IsDead()", "pet.IsPlayerTeammate()", "If IsAtHome(pet)", 'GoToState("Teleporting")',
                 "State Teleporting"):
        src.psc(code, SCRIPT)
    src.doc("Scourge uses the Dawnguard death-hound voice, which growls continuously while stuck in")
    status = data.expect_equal(src.fix(2).status, "Confirmed cause, effect on the noise likely", "status of fix 2")
    return {"status": status}


# (header, sub-header, what the fixed script does: None = teleports, else the check that stops it)
EVENTS = [
    ("Dismissed", "far from home", None),
    ("Restart during", "the 2 s teleport", "already teleporting"),
    ("A fight", "ends", "already home"),
    ("Cell", "loads", "already home"),
    ("Alias", "changes", "already home"),
    ("AI", "re-evaluated", "already home"),
]


def render(assets):
    f = facts(assets)
    c = kit.Canvas.on_parchment(assets, SIZE)
    c.note_title(64, "The portal sound on every restart", 54)
    c.text((800, 108), "A familiar's home package restarts often: each restart ran the teleport home.", 25, INK, LIGHT,
           "ms")

    n = len(EVENTS)
    step = (X1 - X0) / n
    xs = [X0 + step * (i + 0.5) for i in range(n)]

    # Time axis with the restarts.
    axis_y = 238
    c.arrow([(X0 - 10, axis_y), (X1 + 2, axis_y)], INK, 3, 16)
    c.text((X0 - 24, axis_y), "time", 22, INK_DIM, BOLD, "rm", 0.14, upper=True)
    c.text((60, axis_y - 52), "Home package", 26, INK, BOLD, "ls")
    c.text((60, axis_y - 20), "(re)starts", 26, INK, BOLD, "ls")
    for i, (x, (h1, h2, _)) in enumerate(zip(xs, EVENTS)):
        c.text((x, 160), h1, 25, INK, BOLD, "ms")
        c.text((x, 190), h2, 25, INK, BOLD, "ms")
        c.box((x - 9, axis_y - 9, x + 9, axis_y + 9), INK, fill=INK + (255,), radius=9)
        c.line([(x, axis_y + 12), (x, AFTER_Y + 92)], INK_DIM + (110,), 2, dashed=True, dash=(6, 8))

    # The two tracks.
    for y, ok in ((BEFORE_Y, False), (AFTER_Y, True)):
        c.tag((60, y - 66), ok, 24, anchor="l")
        c.box((50, y - 100, X1, y + 100), kit.tone(ok, ink=True), fill=PAPER + (45,), width=2, radius=12)
    c.paragraph((60, BEFORE_Y - 6), "Portal sound and teleport on every restart", 250, 26, BEFORE_INK, BOLD, 1.15)
    c.paragraph((60, AFTER_Y - 6), "Only when alive, following no one and away from home", 250, 26, AFTER_INK, BOLD,
                1.15)

    for x, (_h1, _h2, stop) in zip(xs, EVENTS):
        if stop is None:  # the one restart that should teleport
            sound(c, (x, BEFORE_Y - 14), INK)
            c.text((x, BEFORE_Y + 70), "portal (wanted)", 23, INK, BOLD, "ms")
            sound(c, (x, AFTER_Y - 14), AFTER_INK)
            c.text((x, AFTER_Y + 70), "portal, once", 23, AFTER_INK, BOLD, "ms")
        else:
            sound(c, (x, BEFORE_Y - 14), BEFORE_INK)
            c.text((x, BEFORE_Y + 70), "portal again", 23, BEFORE_INK, BOLD, "ms")
            muted(c, (x, AFTER_Y - 14))
            c.text((x, AFTER_Y + 40), "silent:", 23, INK, LIGHT, "ms")
            c.text((x, AFTER_Y + 70), stop, 23, AFTER_INK, BOLD, "ms")

    w = c.text((60, 800), "Checks added before teleporting:", 24, INK, BOLD, "ls")
    c.text((60 + w + 16, 800), "alive · not a teammate · not in CurrentFollowerFaction · away from its home marker · "
           "no teleport running", 24, INK, LIGHT, "ls")

    c.text((60, 868), "Status:", 22, INK, BOLD, "ls", 0.1, upper=True)
    c.text((160, 868), f"{f['status']} (another source to rule out: a death-hound growl in combat).", 23, INK, LIGHT,
           "ls")
    return c.finish()


def sound(c, centre, tone):
    """♪ in front of a teleport mark."""
    x, y = centre
    portal(c, (x + 16, y), 30, tone)
    c.text((x - 26, y + 22), "♪", 54, tone, BOLD, "ms")


def muted(c, centre):
    """A struck-out ♪: no sound."""
    x, y = centre
    c.text((x, y + 18), "♪", 62, INK + (200,), BOLD, "ms")
    c.line([(x - 24, y + 18), (x + 24, y - 34)], AFTER_INK, 5)


def portal(c, centre, r, tone, width=3):
    """A teleport: three nested ellipses (drawn here)."""
    cx, cy = centre
    for k, a in ((1.0, 255), (0.68, 200), (0.38, 150)):
        c.box((cx - r * k, cy - r * k * 1.25, cx + r * k, cy + r * k * 1.25), tone + (a,), width=width,
              radius=r * k)
