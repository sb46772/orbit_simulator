"""Keplerbahn um die Erde und Schattenzeit für einen Umlauf."""

import argparse
from itertools import groupby
from math import cos, isfinite, pi, radians, sin, sqrt, tau
from pathlib import Path

EARTH_RADIUS_KM = 6378.137
EARTH_MU = 398600.4418  # km³/s²
SUN_COLOR = "#a85d00"
SHADOW_COLOR = "#493aa0"


def dot(left, right):
    return sum(a * b for a, b in zip(left, right))


def orbital_axes(inclination, raan, argument):
    """Einheitsvektoren der Bahnebene im äquatorialen Bezugssystem."""
    ascending = (cos(raan), sin(raan), 0.0)
    transverse = (-sin(raan) * cos(inclination),
                  cos(raan) * cos(inclination), sin(inclination))
    return (
        tuple(cos(argument) * a + sin(argument) * b
              for a, b in zip(ascending, transverse)),
        tuple(-sin(argument) * a + cos(argument) * b
              for a, b in zip(ascending, transverse)),
    )


def orbit_point(mean_anomaly, axis, eccentricity):
    """Löse die Kepler-Gleichung per Bisektion und gib (x, y) in km zurück."""
    low, high = 0.0, tau
    for _ in range(45):
        middle = (low + high) / 2
        if middle - eccentricity * sin(middle) < mean_anomaly:
            low = middle
        else:
            high = middle
    eccentric_anomaly = (low + high) / 2
    return (axis * (cos(eccentric_anomaly) - eccentricity),
            axis * sqrt(1 - eccentricity**2) * sin(eccentric_anomaly))


def in_shadow(point, sun_in_plane):
    """Prüfe, ob der Punkt hinter der Erde im zylindrischen Schatten liegt."""
    parallel = dot(point, sun_in_plane)
    distance_squared = dot(point, point) - parallel**2
    return parallel < 0 and distance_squared < EARTH_RADIUS_KM**2


def simulate(axis, eccentricity, sun_in_plane, steps):
    period = tau * axis * sqrt(axis / EARTH_MU)
    points = [orbit_point(tau * index / steps, axis, eccentricity)
              for index in range(steps)]
    points.append(points[0])
    shadows = [
        in_shadow(orbit_point(tau * (index + 0.5) / steps, axis, eccentricity),
                  sun_in_plane)
        for index in range(steps)
    ]
    return period, points, shadows


def render_svg(points, shadows, apogee, sun_in_plane, period):
    width, height = 800, 700
    center_x, center_y = 400, 333
    scale = 275 / apogee

    def project(x, y):
        return center_x + x * scale, center_y - y * scale

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title">',
        '<title id="title">Erdumlaufbahn mit Sonnenlicht und Erdschatten</title>',
        '<rect width="100%" height="100%" fill="#f7f9fc"/>',
        '<g font-family="system-ui, sans-serif" fill="#192b3c">',
        '<text x="32" y="42" font-size="25" font-weight="600">Erdumlaufbahn</text>',
        f'<circle cx="{center_x}" cy="{center_y}" r="{EARTH_RADIUS_KM * scale:.3f}" '
        'fill="#c9e6f4" stroke="#326987"/>',
        f'<text x="{center_x}" y="{center_y + 5}" text-anchor="middle" '
        'font-size="14">Erde</text>',
    ]
    for shadow, segments in groupby(range(len(shadows)), key=shadows.__getitem__):
        indices = list(segments)
        coordinates = " ".join(
            f"{x:.3f},{y:.3f}"
            for x, y in (project(*point) for point in points[indices[0]:indices[-1] + 2])
        )
        color = SHADOW_COLOR if shadow else SUN_COLOR
        svg.append(f'<polyline points="{coordinates}" fill="none" stroke="{color}" '
                   'stroke-width="3" stroke-linecap="round"/>')

    sun_x, sun_y = sun_in_plane
    if dot(sun_in_plane, sun_in_plane) > 1e-12:
        end_x, end_y = center_x + 65 * sun_x, center_y - 65 * sun_y
        svg.extend([
            '<defs><marker id="arrow" markerWidth="7" markerHeight="7" refX="6" '
            'refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 Z" fill="#192b3c"/>'
            '</marker></defs>',
            f'<line x1="{center_x}" y1="{center_y + 17}" x2="{end_x:.2f}" '
            f'y2="{end_y + 17:.2f}" stroke="#192b3c" marker-end="url(#arrow)"/>',
            '<text x="32" y="74" font-size="14">Pfeil: Richtung zur Sonne in der Bahnebene</text>',
        ])

    shadow_time = period * sum(shadows) / len(shadows)
    for x, color, label, seconds in (
        (32, SUN_COLOR, "Sonnenlicht", period - shadow_time),
        (310, SHADOW_COLOR, "Erdschatten", shadow_time),
    ):
        svg.append(f'<path d="M{x} 646 h25" stroke="{color}" stroke-width="4"/>')
        svg.append(f'<text x="{x + 36}" y="651" font-size="16">'
                   f'{label} · {seconds / 60:.2f} min</text>')
    svg.append(f'<text x="32" y="678" font-size="14">Umlaufzeit: {period / 60:.2f} min</text>')
    svg.append('</g></svg>')
    return "\n".join(svg)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--a-km", type=float, default=6878.137,
                        help="Große Halbachse ab Erdmittelpunkt in km (Standard: 6878.137)")
    parser.add_argument("--e", type=float, default=0.0, help="Exzentrizität (Standard: 0)")
    parser.add_argument("--inclination-deg", type=float, default=0.0,
                        help="Bahnneigung in Grad")
    parser.add_argument("--raan-deg", type=float, default=0.0,
                        help="Rektaszension des aufsteigenden Knotens in Grad")
    parser.add_argument("--arg-perigee-deg", type=float, default=0.0,
                        help="Argument des Perigäums in Grad")
    parser.add_argument("--sun-ra-deg", type=float, default=0.0,
                        help="Rektaszension der Sonne in Grad")
    parser.add_argument("--sun-dec-deg", type=float, default=0.0,
                        help="Deklination der Sonne in Grad")
    parser.add_argument("--steps", type=int, default=7200,
                        help="Zeitintervalle pro Umlauf (Standard: 7200)")
    parser.add_argument("--output", type=Path, default=Path("orbit.svg"),
                        help="Pfad der SVG-Datei (Standard: orbit.svg)")
    args = parser.parse_args()

    angles = (args.inclination_deg, args.raan_deg, args.arg_perigee_deg,
              args.sun_ra_deg, args.sun_dec_deg)
    if not all(isfinite(value) for value in (args.a_km, args.e, *angles)):
        parser.error("Bahnparameter und Sonnenwinkel müssen endlich sein.")
    if not 0 <= args.e < 1:
        parser.error("Die Exzentrizität muss im Intervall [0, 1) liegen.")
    if args.a_km * (1 - args.e) <= EARTH_RADIUS_KM:
        parser.error("Das Perigäum muss über der Erdoberfläche liegen.")
    if not isfinite(tau * args.a_km * sqrt(args.a_km / EARTH_MU)):
        parser.error("Die große Halbachse ist für die Berechnung zu groß.")
    if not 0 <= args.inclination_deg <= 180 or not -90 <= args.sun_dec_deg <= 90:
        parser.error("Bahnneigung: 0 bis 180 Grad. Sonnendeklination: −90 bis 90 Grad.")
    if args.steps < 60:
        parser.error("Mindestens 60 Zeitintervalle erforderlich.")

    inclination, raan, argument, sun_ra, sun_dec = map(radians, angles)
    sun = (cos(sun_dec) * cos(sun_ra), cos(sun_dec) * sin(sun_ra), sin(sun_dec))
    axis_x, axis_y = orbital_axes(inclination, raan, argument)
    sun_in_plane = (dot(sun, axis_x), dot(sun, axis_y))
    period, points, shadows = simulate(args.a_km, args.e, sun_in_plane, args.steps)
    shadow_time = period * sum(shadows) / args.steps
    svg = render_svg(points, shadows, args.a_km * (1 + args.e), sun_in_plane, period)
    try:
        args.output.write_text(svg, encoding="utf-8")
    except OSError as error:
        parser.exit(1, f"SVG-Datei konnte nicht geschrieben werden: {error}\n")

    print(f"Umlaufzeit:  {period / 60:.2f} min")
    print(f"Sonnenlicht: {(period - shadow_time) / 60:.2f} min")
    print(f"Erdschatten: {shadow_time / 60:.2f} min ({sum(shadows) / args.steps:.1%})")
    print(f"Zeitintervall: {period / args.steps:.2f} s")
    print(f"Grafik: {args.output.resolve()}")


if __name__ == "__main__":
    main()
