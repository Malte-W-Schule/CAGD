import csv
import math
from math import sqrt

from matplotlib import pyplot as plt
from numpy.polynomial.polynomial import polyline


# geometry.py

# ==================================================
# === C L A S S E S ===
# ==================================================

class CoordinateSystem:
    polylines = []
    beziercurves= []
    points = []
    t = 0.5

    def __init__(self):
        self.points = []
        self.polylines = []

    def addPoint(self,point:Point):
        self.points.append(point)

    def addPolyline(self, polyline:Polyline):
        self.polylines.append(polyline)

    def addBezierCurve(self, beziercurve:BezierCurve):
        self.beziercurves.append(beziercurve)

    def getActiveBezierCurve(self):
        return self.beziercurves[-1]

    def createPolyline(self,filename:str):
        poly = Polyline()
        poly.readFile(filename)
        self.addPolyline(poly)

    def getActivePolyline(self):
        return self.polylines[-1] # retuns last polyline

    def getActivePolylineFace(self):
        return self.polylines[-1].faces[0]

class BezierCurve:

    def __init__(self, polyline:Polyline):
        
        self.polyline = polyline
        # Decastel jauch
        self.decastel_help_points = []
        self.decastel_points = []
        # bernstein
        self.bernstein_help_points= []
        self.bernstein_points = []
        # t
        self.t_min = -1.0
        self.t_max = 2.0

    def ableitung_decastel(self,ax):
        # letzte stage holen
        stage = self.decastel_help_points[-2]
        print(f"bingbung {len(stage)}")
        firstpoint = stage[0]
        lastpoint = stage[1]
        tangente = sub_geoObjects(lastpoint, firstpoint)
        curvepoint = self.decastel_help_points[-1][0]
        endpoint = add_geoObjects(curvepoint,tangente)
        ax.plot(
            [curvepoint.x, endpoint.x],
            [curvepoint.y, endpoint.y],
            color="red",
            linestyle="-",)


    def eval_bernstein_point(self, t: float) -> Point:
        n = len(self.polyline.points) - 1
        x = 0.0
        y = 0.0
        for i, point in enumerate(self.polyline.points):
            faktor = self.bernsteinpolynom(n, i, t)
            x += point.x * faktor
            y += point.y * faktor
        return Point(x, y)

    def ableitung_bernstein(self, t: float = 0.5):
        points = self.polyline.points
        n = len(points) - 1
        if n < 1:
            print("error, min 2 punkte")

        diff_vectors = [
            sub_geoObjects(points[i + 1], points[i])
            for i in range(n)
        ]

        vel_x = 0.0
        vel_y = 0.0
        for i, diff in enumerate(diff_vectors):
            faktor = self.bernsteinpolynom(n - 1, i, t)
            vel_x += diff.x * faktor
            vel_y += diff.y * faktor

        velocity = Vector(n * vel_x, n * vel_y)

        start_point = self.eval_bernstein_point(t)
        end_point = Point(start_point.x + velocity.x, start_point.y + velocity.y)

        return start_point, velocity, end_point




    def bezierMitBersteinpolynom(self, steps=0.1):
        self.bernstein_points = []
        self.bernstein_help_points = []
        # For each Punkt, eigene Unterliste: [[], [], ...]
        self.bernstein_help_points = [[] for _ in self.polyline.points]

        n = len(self.polyline.points) - 1
        t = 0
        # Go Through T (counter for steps/time)
        while t <= 1 + 1e-9:

            new_point_x = 0
            new_point_y = 0
            n = len(self.polyline.points) -1

            # Go Through Points (adds each points influence to the current point/step)
            for (i, point) in enumerate(self.polyline.points):

                faktor = self.bernsteinpolynom(n, i, t)

                new_point_x += point.x * faktor
                new_point_y += point.y * faktor

                # append step/t ; faktor/influence, to the corresponding list of the point
                self.bernstein_help_points[i].append((t,faktor))

            new_point = Point(new_point_x, new_point_y)


            self.bernstein_points.append(new_point)

            t += steps



    def bernsteinpolynom(self, n, i, t):
        return self.binomialkoeffizient(n,i) * (t**i) * ((1-t)**(n-i))



    def binomialkoeffizient(self,n,i):
        # (n!)/(i!*(n-i)!)
        return math.comb(n,i)


    def calcCastelPoint(self,a:Point, b:Point, t:float):
        # -1 < t < 2
        true_t = max(self.t_min,(min(self.t_max,t)))

        x = (1 - true_t) * a.x + true_t * b.x
        y = (1 - true_t) * a.y + true_t * b.y
        return Point(x,y)
        """
        # Via Vector 
        vec = sub_geoObjects(b,a)
        vec_len = skalar_multiplication(vec,true_t)
        new_point = add_geoObjects(a,vec_len)
        return new_point
        """

    def draw_point_list(self,ax,point_list,color="green",size=1,):
        last_point = None
        for point in point_list:
            #print(point)
            point.draw(ax, color=color, size=size)

            if last_point is not None:
                # Linie zwischen letztem und aktuellem Punkt ziehen:
                ax.plot(
                    [last_point.x, point.x],
                    [last_point.y, point.y],
                    color=color,
                    linestyle="-",
                )
            last_point = point

    def draw_point_list_with_inner(self,ax,point_list,color="green",size=1):

        for points in point_list:
            last_point = None
            for p in points:
                x = p[0]
                y = p[1]
                point = Point(x,y)
                point.draw(ax, color=color, size=size)

                if last_point is not None:
                    # Linie zwischen letztem und aktuellem Punkt ziehen:
                    ax.plot(
                        [last_point.x, point.x],
                        [last_point.y, point.y],
                        color="pink",
                        linestyle="-",
                    )
                last_point = point


    def draw_decastel_points(self,ax,color,size=1):
        self.draw_point_list(ax,self.decastel_points,color=color,size=size)

    def draw_bernstein_points(self,ax,color,size=1):
        self.draw_point_list(ax, self.bernstein_points, color=color, size=size)

    def draw_bernstein_help_points(self,color,ax=None,size=1):

        if ax is not None:
            self.draw_point_list_with_inner(ax,self.bernstein_help_points,color=color,size=size)
            ax.set_xlabel("t")
            ax.set_ylabel("Gewicht")

    def draw(self,
             ax,
             ax_bernstein=None,
             color_decastel="green",
             color_bernstein="orange",
             color_bernstein_help = "pink",
             size=1,
             draw_decastel=True,
             draw_bernstein=True):

        if draw_decastel:
            self.draw_decastel_points(ax,color=color_decastel,size=size)

        if draw_bernstein:
            self.draw_bernstein_points(ax,color=color_bernstein,size=size)

        self.draw_bernstein_help_points(color_bernstein_help,ax=ax_bernstein,size=size)


    def draw_castel(self, ax, t: float, size=8, color="green"):
        # Merke dir die aktuellen Kurvenpunkte
        backup_decastel_points = list(self.decastel_points)

        # deCasteljau berechnet self.decastel_help_points neu
        self.deCasteljau(t)

        # Stelle die ursprünglichen Kurvenpunkte wieder her, damit keine Extra-Punkte in der Kurve landen!
        self.decastel_points = backup_decastel_points

        for (i,stage) in enumerate(self.decastel_help_points):
            last_point = None

            if i > 0:
                stage_old = self.decastel_help_points[i-1][0]
                stage_new = self.decastel_help_points[i][0]
                ax.plot(
                    [stage_old.x, stage_new.x],
                    [stage_old.y, stage_new.y],
                    color=color,
                    linestyle="-",
                )
                stage_old = self.decastel_help_points[i - 1][-1]
                stage_new = self.decastel_help_points[i][-1]
                ax.plot(
                    [stage_old.x, stage_new.x],
                    [stage_old.y, stage_new.y],
                    color=color,
                    linestyle="-",
                )

            for point in stage:

                point.draw(ax, color=color, size=size)
                if last_point is not None:
                    # Linie zwischen letztem und aktuellem Punkt ziehen:
                    ax.plot(
                        [last_point.x, point.x],
                        [last_point.y, point.y],
                        color=color,
                        linestyle="-",
                    )
                last_point = point



    def bezierMitdeCasteljau(self, steps=0.1):
        self.decastel_points = []
        t = self.t_min

        while t <= self.t_max + 1e-9:
            self.deCasteljau(t)
            t += steps

    def deCasteljau(self, t:float):
        deCastelPoints = [list(self.polyline.points)]
        #print(deCastelPoints)

        while len(deCastelPoints[-1]) > 1:
            current_points = deCastelPoints[-1]
            next_points = []

            for i in range(len(current_points) - 1): # 0 ... len-1
                current_point = current_points[i]
                next_point = current_points[i+1]

                next_points.append(self.calcCastelPoint(current_point, next_point, t))
                # i - i+1
            deCastelPoints.append(next_points)
        self.decastel_help_points = deCastelPoints
        #print(self.decastel_help_points)
        self.decastel_points.append((deCastelPoints[-1][-1]))




class GeometricObject:
    def __init__(self,x:float,y:float,z:int):
        self.x = x
        self.y = y
        self.z = z

    def __str__(self) -> str:
        return (
            f" {type(self).__name__} X: {self.x} Y: {self.y} Z: {self.z}"
        )

class Vector(GeometricObject):
    def __init__(self, x: float, y: float):
        super().__init__(x, y, 0)

class Point(GeometricObject):
    def __init__(self, x: float, y:float):
        super().__init__(x, y, 1)

    def draw(self, ax, color="red", marker="o", size=8):
        """Zeichnet den Punkt direkt auf das übergebene Axes-Objekt."""
        ax.plot(self.x, self.y, marker=marker, color=color, markersize=size)

class Polyline:

    def __init__(self):
        self.points = []


    def readFile(self, filename):
        with open(filename) as f:
            for line in f:
                if line.split()[0] == "v":
                    x = float(line.split()[1])
                    y = float(line.split()[2])
                    self.points.append(Point(x, y))
                #if line.split()[0] == "f":
                #    self.faces.append(self.create_face(line.split()[1:]))# cut from 1-end

        

    def __str__(self) -> str:
        # printed points list
        points_str = " [".join(str(p)+"]" for p in self.points)

        return (
            f"=== POLYLINE ==="
            f"Points: [{points_str}\n"
            f"================"
        )

    def lastPointIndex(self):
        return int(len(self.points)-1)


    def addPoint(self,index:int,point:Point):
        """Fuegt einen vorhandenen Punkt anhand des Index in den Polygonzug ein.

            Args:
                index: where to insert point
                point: Point
            """
        self.points.insert(index,point)

    def addPointWithCoords(self,index:float,x:float,y:int):
        """Erstellt einen neuen Punkt und fuegt ihn anhand des Index in den Polygonzug ein.
        Args:
            index: where to insert point
            x: x value
            y: y value
        """
        self.points.insert(index,Point(x,y))

    def removePoint(self, index):
        """Löscht einen Punkt aus dem Polygonzug
        Args:
             index: index where to remove point
        """
        self.points.pop(index)

    def movePointWithVector(self,index:int,vector:Vector):
        """Addiert einen Vector auf den durch Index angegebenen Punkt
                Args:
                    index: where to insert point
                    vector: to adding Vector
        """
        self.points[index] = add_geoObjects(self.points[index],vector)

    def movePointWithCoords(self, index:int, x:float, y:float):
        """Erstellt einen Vektor und addiert ihn durch den anhand des Index angegebenen Punktes
        Args:
             index: which point to add values too
             x: x value to add to the point of index
             y: y value to add to the point of index
        """
        self.points[index] = add_geoObjects(self.points[index],Vector(x,y))

    def setPointWithCoords(self,index:int,x:float,y:float):
        """Setzt die Koordinaten des Punktes neu.
        Args:
             index: which point to set
             x: new x value
             y: new y value
        """
        self.setPointWithPoint(index,Point(x,y))

    def setPointWithPoint(self,index:int,point:Point):
        """Überschreibt die Koordinaten des Punktes neu.
        Args:
             index: which point to set
             point: new Point
        """
        self.points[index] = point

    def draw(self, ax, color="red", marker="o", size=8):

        #for f in self.faces:

        last_point = None
        for point in self.points:
            # index
            current_point = point
            current_point.draw(ax, color=color, marker=marker, size=size)
            if last_point is not None:
                # Linie zwischen letztem und aktuellem Punkt ziehen:
                ax.plot(
                    [last_point.x, current_point.x],
                    [last_point.y, current_point.y],
                    color=color,
                    linestyle="-",
                )
            last_point = current_point


def lenght_geoObject(obj: GeometricObject):
    """"
    Args:
        obj: GeometricObject
    Returns:
        length of vector
    """
    return sqrt(obj.x ** 2 + obj.y ** 2 + obj.z ** 2)

def add_geoObjects(a: GeometricObject, b: GeometricObject):
    """Addiert zwei geometrische Objekte anhand ihrer Koordinaten.

    Args:
        a: first Geometric Object.
        b: second Geometric Object.

    Returns:
        Geometric Object
    """
    x = a.x + b.x
    y = a.y + b.y
    z = a.z + b.z
    return pointVector(x,y,z)

def sub_geoObjects(a: GeometricObject, b: GeometricObject) -> GeometricObject | None:
    """Subtrahiert zwei geometrische Objekte anhand ihrer Koordinaten.
    Args:
        A: Geometric Object
        B: Geometric Object

    Returns:
        Geometric Object
    """
    x = a.x - b.x
    y = a.y - b.y
    z = a.z - b.z
    return pointVector(x,y,z)

def skalar_multiplication(a:Vector,value:float):
    """Multipliziert einen Vektor mit einem Skalar
    Args:
        a: Vector
        value: float
    Returns:
        Geometric Object multiplied by value
    """
    x = a.x * value
    y = a.y * value
    z = a.z * value
    return pointVector(x,y,z)

def skalar_product(a:Vector, b:Vector):
    """Multipliziert zwei Vektoren zu einem Skalar
    Args:
        a: first Vector Object
        b: second Vector Object
    Returns:
        float:(x+y+z)
    """
    x = a.x * b.x
    y = a.y * b.y
    z = a.z * b.z

    return x + y + z

def pointVector(x,y,z):
    """ Prüft anhand der z-Koordinate, ob es sich um einen gültigen Punkt oder Vektor handelt.
    Args:
        x: float
        y: float
        z: float

    Returns:
        Vector or Point Object

    """
    if (z == 0):
        return Vector(x, y)
    if (z == 1):
        return Point(x, y)
    else:
        print("Ungültige Berechnung aber jolo")
        return Point(x, y) #todo beten
        #raise ValueError(f"z-Koordinate hat den Wert: {z}")