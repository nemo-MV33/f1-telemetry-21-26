"""trackId -> circuit name. Plain factual lookup table (same ids EA has used
since F1 21), not tied to any copyrighted artwork - safe to ship as text.
"""

TRACK_NAMES = {
    0: "Melbourne", 1: "Paul Ricard", 2: "Shanghai", 3: "Sakhir", 4: "Barcelona",
    5: "Monaco", 6: "Montreal", 7: "Silverstone", 8: "Hockenheim", 9: "Hungaroring",
    10: "Spa-Francorchamps", 11: "Monza", 12: "Marina Bay", 13: "Suzuka", 14: "Yas Marina",
    15: "Austin", 16: "Interlagos", 17: "Red Bull Ring", 18: "Sochi", 19: "Mexico City",
    20: "Baku", 25: "Hanoi", 26: "Zandvoort", 27: "Imola",
    28: "Portimao", 29: "Jeddah", 30: "Miami", 31: "Las Vegas", 32: "Lusail",
    39: "Silverstone (reverse)", 40: "Red Bull Ring (reverse)", 41: "Zandvoort (reverse)",
    42: "Madrid",
}


def track_name(track_id: int) -> str:
    return TRACK_NAMES.get(track_id, f"Track {track_id}")
