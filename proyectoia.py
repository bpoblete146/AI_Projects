#!/usr/bin/env python3
"""
compute_path.py

Calcula el recorrido entre un punto A y un punto B:
- distancia euclidiana
- rumbo (grados, 0 = este, 90 = norte)
- tiempo estimado si se proporciona velocidad
- lista de waypoints intermedios (por número de pasos o por separación)

Uso:
    python compute_path.py --start 0,0 --end 10,5 --speed 2 --steps 20
    o sin argumentos: el script pedirá los datos por consola.
"""

import math
import argparse
from typing import Tuple, List
# Manejo de errores: parse_point lanza argparse.ArgumentTypeError; la entrada interactiva se reintenta hasta obtener un punto válido.

def parse_point(s: str) -> Tuple[float, float]:
        try:
                x_str, y_str = s.split(",")
                return float(x_str.strip()), float(y_str.strip())
        except Exception:
                raise argparse.ArgumentTypeError("Punto inválido. Usar formato: x,y")

def distance(a: Tuple[float,float], b: Tuple[float,float]) -> float:
        return math.hypot(b[0]-a[0], b[1]-a[1])

def bearing_degrees(a: Tuple[float,float], b: Tuple[float,float]) -> float:
        # Definimos 0° = Este (x positivo), 90° = Norte (y positivo)
        dx = b[0] - a[0]
        dy = b[1] - a[1]
        rad = math.atan2(dy, dx)
        deg = math.degrees(rad)
        if deg < 0:
                deg += 360
        return deg

def interpolate(a: Tuple[float,float], b: Tuple[float,float], n: int) -> List[Tuple[float,float]]:
        if n <= 1:
                return [a, b]
        pts = []
        for i in range(n+1):
                t = i / n
                x = a[0] + (b[0]-a[0]) * t
                y = a[1] + (b[1]-a[1]) * t
                pts.append((x, y))
        return pts

def interpolate_by_step(a: Tuple[float,float], b: Tuple[float,float], step: float) -> List[Tuple[float,float]]:
        d = distance(a, b)
        if d == 0:
                return [a]
        n = max(1, int(math.ceil(d / step)))
        return interpolate(a, b, n)

def format_point(p: Tuple[float,float]) -> str:
        return f"({p[0]:.4f}, {p[1]:.4f})"

def main():
        parser = argparse.ArgumentParser(description="Calcular recorrido entre dos puntos A y B.")
        parser.add_argument("--start", "-s", type=parse_point, help="Coordenadas de inicio: x,y")
        parser.add_argument("--end", "-e", type=parse_point, help="Coordenadas de fin: x,y")
        parser.add_argument("--speed", "-v", type=float, help="Velocidad (misma unidad de distancia por unidad de tiempo) para estimar tiempo")
        group = parser.add_mutually_exclusive_group()
        group.add_argument("--steps", "-n", type=int, help="Número de pasos/interpolaciones (entero positivo)")
        group.add_argument("--step-size", "-l", type=float, help="Tamaño de paso entre waypoints (misma unidad de distancia)")
        parser.add_argument("--csv", help="Guardar waypoints a archivo CSV (ruta)")
        args = parser.parse_args()

        # Validar flags numéricos antes de continuar
        if args.step_size is not None and args.step_size <= 0:
                parser.error("--step-size debe ser mayor que 0")
        if args.steps is not None and args.steps <= 0:
                parser.error("--steps debe ser mayor que 0")

        # Entrada interactiva: reintentar hasta recibir un punto válido
        if not args.start:
                while True:
                        raw = input("Ingrese punto de inicio (x,y): ").strip()
                        try:
                                args.start = parse_point(raw)
                                break
                        except argparse.ArgumentTypeError as ex:
                                print(f"Entrada inválida: {ex}")
        if not args.end:
                while True:
                        raw = input("Ingrese punto final (x,y): ").strip()
                        try:
                                args.end = parse_point(raw)
                                break
                        except argparse.ArgumentTypeError as ex:
                                print(f"Entrada inválida: {ex}")

        a = args.start
        b = args.end

        d = distance(a, b)
        brg = bearing_degrees(a, b)

        print(f"Inicio: {format_point(a)}")
        print(f"Fin:    {format_point(b)}")
        print(f"Distancia: {d:.4f} unidades")
        print(f"Rumbo: {brg:.2f}° (0° = Este, 90° = Norte)")

        if args.speed and args.speed > 0:
                time = d / args.speed
                print(f"Velocidad: {args.speed:.4f} -> Tiempo estimado: {time:.4f} unidades de tiempo")

        # Waypoints
        if args.steps:
                n = max(1, args.steps)
                pts = interpolate(a, b, n)
        elif args.step_size:
                pts = interpolate_by_step(a, b, max(1e-9, args.step_size))
        else:
                # Default: 10 steps
                pts = interpolate(a, b, 10)

        print(f"Waypoints ({len(pts)}):")
        for i, p in enumerate(pts):
                print(f"  {i}: {format_point(p)}")

        if args.csv:
                try:
                        with open(args.csv, "w", encoding="utf-8") as f:
                                f.write("index,x,y\n")
                                for i, p in enumerate(pts):
                                        f.write(f"{i},{p[0]},{p[1]}\n")
                        print(f"Waypoints guardados en: {args.csv}")
                except Exception as ex:
                        print(f"Error guardando CSV: {ex}")

if __name__ == "__main__":
        main()