# main.py
# =================================
# === I M P O R T ===
# =================================
import sys
from operator import truediv
from os import remove

from matplotlib.backend_bases import MouseButton
from matplotlib.pyplot import ginput

from calculations import*
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backend_bases import MouseButton
from classes import*


# ===========================================
# INIT Objects
# ===========================================
testObject = GeometricObject(1,2,3)

vector01 = Vector(1,2)

point01 = Point(2,4)
point02 = Point(3,4)
# ======================================
print("====Global Lists====")

CS = CoordinateSystem()

CS.createPolyline("testObj01.obj")

#CS.addPoint(point01)
#CS.addPoint(point02)

# print polyline
print(CS.getActivePolyline())

curve1 = BezierCurve(CS.getActivePolyline())
CS.addBezierCurve(curve1)

print(matplotlib.__version__)
testObject = add_geoObjects(point01, vector01)
testObject = sub_geoObjects(point02, point01)
# ===========================================
# Math Plot Erstellen
# ===========================================

# 1. Plot erstellen und sichtbar machen
fig, (ax, ax_bernstein) = plt.subplots(1, 2, figsize=(12, 5))

# ===========================================
# helper functions
# ======================================

def findNearestPoint(point: Point, max_distance: float = 10.0):
    tmpPoints = CS.points.copy()
    for line in CS.polylines:
        tmpPoints.extend(line.points)

    if not tmpPoints:
        return None

    minPoint = None
    minLength = float("inf")

    # shortest distance
    for p in tmpPoints:
        richtungsvektor = sub_geoObjects(point, p)
        currentLength = lenght_geoObject(richtungsvektor)

        if currentLength < minLength:
            minLength = currentLength
            minPoint = p

    # only return if in range max_distance
    if minLength <= max_distance:
        return minPoint
    return None


# ===========================================
# interactive mathplot window
# ======================================


# TOGGLES
toggle_decastel = True
toggle_bernstein = True
toggle_hilfsgatter = True

def redraw():
    print("redraw")
    ax.cla()
    ax_bernstein.cla()
    ax.grid(True, linestyle="--", alpha=0.5)

    # 1. Alle aktuell vorhandenen Punkte sammeln
    current_points = list(CS.points)
    for line in CS.polylines:
        current_points.extend(line.points)

    # 2. Bounding Box berechnen (min/max +- 10)
    if current_points:
        xs = [p.x for p in current_points]
        ys = [p.y for p in current_points]

        margin = 50
        ax.set_xlim(min(xs) - margin, max(xs) + margin)
        ax.set_ylim(min(ys) - margin, max(ys) + margin)
    else:
        # Fallback, falls gar keine Punkte existieren
        ax.set_xlim(-10, 10)
        ax.set_ylim(-10, 10)

    # 3. Geometrie zeichnen
    for line in CS.polylines:
        line.draw(ax)
    for p in CS.points:
        p.draw(ax, color="blue", marker="o", size=8)

    # Draw Curve

    curve1.bezierMitdeCasteljau(steps=0.01)
    print(len(curve1.bernstein_help_points))
    curve1.bezierMitBersteinpolynom(steps=0.1)
    print(len(curve1.bernstein_help_points))

    if toggle_hilfsgatter:
        curve1.draw_castel(ax,CS.t,size=5,color="blue")

    (pointx,pointy) = curve1.ableitung_bernstein(t=1.0)
    ax.plot(
        [0.0, pointx],
        [0.0, pointy],
        color="gray",
        linestyle="-",
    )

    curve1.draw(ax,
                ax_bernstein=ax_bernstein,
                draw_bernstein=toggle_bernstein,
                draw_decastel=toggle_decastel)

    ax.set_title(
        f"Modus: {current_mode.upper()}  \n"
        f"[P]an [B]addPoint [A]dd  [M]ove  [D]elete  \n"
        f"[ESC] Normal [T]-Change \n"
        f"[1]-tog-dec [2]-tog-bern [3]-tog-hilfs"
    )
    fig.canvas.draw_idle()

current_mode = "idle"  # Mögliche Modi: 'idle', 'add', 'addPoint' 'delete', 'move_select', 'move_place'
selected_point = None

def on_key(event):
    global current_mode, selected_point,toggle_hilfsgatter

    if event.key in ("a", "d", "m","b","t","1","2","3"):
        current_mode = event.key
        selected_point = None
        ax.set_title(f"Modus: {current_mode.upper()} - Klicke ins Fenster (Esc zum Abbrechen)")
        fig.canvas.draw_idle()
    elif event.key in ("escape","p"):
        current_mode = "idle"
        selected_point = None
        ax.set_title("Modus: Normal (Pan/Zoom aktiv)")
        fig.canvas.draw_idle()

def on_click(event):
    global current_mode, selected_point,toggle_bernstein,toggle_decastel,toggle_hilfsgatter
    # Klicks ignorieren, wenn außerhalb der Achsen oder die Toolbar im Pan/Zoom-Modus ist
    if event.inaxes != ax or fig.canvas.manager.toolbar.mode != "":
        return

    clicked = Point(event.xdata, event.ydata)

    if current_mode == "1":
        toggle_decastel = not toggle_decastel
        redraw()

    if current_mode == "2":
        toggle_bernstein = not toggle_bernstein
        redraw()

    if current_mode == "3":
        toggle_hilfsgatter = not toggle_hilfsgatter
        redraw()

    if current_mode == "b":

        CS.points.append(clicked)
        redraw()

    if current_mode == "t":
        print("New T: ", end="", flush=True)
        new_t = float(sys.stdin.readline().strip())

        CS.t = new_t

        redraw()

    if current_mode == "a":
        # Zu erster Polyline hinzufügen

        if CS.polylines:

            # index von neu hinzugefügtem punkt

            print("Index in face: ", end="", flush=True)
            idx_line = int(sys.stdin.readline().strip())
            CS.getActivePolyline().addPoint(idx_line,clicked)
            redraw()

    elif current_mode == "p":
        current_mode = "idle"

    elif current_mode == "d":

        target = findNearestPoint(clicked)
        if target:
            if target in CS.points:
                CS.points.remove(target)

            line = CS.getActivePolyline()
            if target in line.points:
                line.points.remove(target)

            redraw()

    elif current_mode == "m":
        target = findNearestPoint(clicked)
        if target:
            selected_point = target
            current_mode = "move_place"
            ax.set_title("Zielposition anklicken")
            fig.canvas.draw_idle()

    elif current_mode == "move_place":
        if selected_point:
            selected_point.x = clicked.x
            selected_point.y = clicked.y
            selected_point = None
            current_mode = "idle"
            ax.set_title("Bereit")
            redraw()

# Event-Handler verknüpfen (kein while True, kein ginput mehr nötig!)
fig.canvas.mpl_connect("key_press_event", on_key)
fig.canvas.mpl_connect("button_press_event", on_click)
redraw()
plt.show()
