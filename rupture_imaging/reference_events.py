"""Search bounds for the nine development earthquakes, in kilometres from the selected origin.

Bounds bracket the expected rupture with room to detect near-field sidelobes.
They are common across arrays for an event. Scientific plots identify any
maximum on an edge. Each tuple is (west, east, south, north, spacing, last second).
"""

CASES = {
    "palu": ("Palu, Indonesia", (-100, 100, -160, 72, 2, 65)),
    "wenchuan": ("Wenchuan, China", (-100, 328, -100, 328, 2, 125)),
    "maule": ("Maule, Chile", (-192, 208, -264, 424, 2, 170)),
    "tohoku": ("Tohoku, Japan", (-208, 176, -304, 224, 2, 180)),
    "sumatra-2004": ("Sumatra–Andaman", (-800, 200, -144, 1480, 4, 520)),
    "indian-ocean": ("Wharton Basin, Indian Ocean", (-320, 320, -280, 280, 4, 185)),
    "illapel": ("Illapel, Chile", (-144, 144, -128, 272, 2, 120)),
    "turkiye": ("Elbistan, Türkiye", (-180, 180, -96, 96, 2, 75)),
    "myanmar": ("Mandalay, Myanmar", (-144, 144, -440, 144, 2, 130)),
}
