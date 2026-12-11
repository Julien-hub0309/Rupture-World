"""Interface graphique Fin-Pixel Médiéval-Fantastique inspirée de Frostpunk pour Void Punk."""

from __future__ import annotations
import math
import random
import time
import tkinter as tk
from module.gameplay import LAWS_POOL, TASKS, Game, Law


PALETTE = {
    "bg_dark": "#090c12",
    "panel_bg": "#121721",
    "panel_alt": "#19202e",
    "panel_hover": "#222b3d",
    "border_gold": "#d4af37",
    "border_gold_dim": "#8c6d23",
    "border_iron": "#3b4659",
    "text_ivory": "#f4ebd9",
    "text_muted": "#94a3b8",
    "hope_blue": "#38bdf8",
    "hope_deep": "#0284c7",
    "discontent_red": "#ef4444",
    "discontent_deep": "#991b1b",
    "heat_0": "#60a5fa",
    "heat_1": "#fbbf24",
    "heat_2": "#f97316",
    "heat_3": "#ef4444",
    "arcane_cyan": "#22d3ee",
    "arcane_purple": "#c084fc",
    "time_amber": "#facc15",
    "snow_base": "#162030",
    "snow_mid": "#1f2d42",
    "snow_light": "#2d3f59",
    "snow_crest": "#cbd5e1",
    "btn_bg": "#1f2937",
    "btn_hover": "#334155",
}


class FinePixelRenderer:
    """Moteur de rendu Fin-Pixel (précision 1px) pour le bastion médiéval-fantastique."""

    def __init__(self, canvas: tk.Canvas, game: Game) -> None:
        self.canvas = canvas
        self.game = game
        self.tick = 0
        self.stars: list[tuple[int, int, str, int]] = [
            (
                random.randint(10, 820),
                random.randint(8, 155),
                random.choice(["#e2e8f0", "#bae6fd", "#fef08a", "#94a3b8"]),
                random.choice([1, 1, 2]),
            )
            for _ in range(65)
        ]
        self.snowflakes: list[list[float]] = [
            [
                random.uniform(0, 840),
                random.uniform(0, 480),
                random.uniform(0.6, 2.2),
                random.choice([1, 1, 2]),
                random.uniform(0, 6.28),
            ]
            for _ in range(110)
        ]
        self.embers: list[list[float]] = [
            [random.uniform(-18, 18), random.uniform(0, 55), random.uniform(0.6, 1.5)]
            for _ in range(18)
        ]

    def _px(self, x: int, y: int, w: int, h: int, fill: str, outline: str = "") -> None:
        self.canvas.create_rectangle(x, y, x + w, y + h, fill=fill, outline=outline)

    def _draw_sky_and_horizon(self, w: int, h: int, horizon_y: int) -> None:
        sky_bands = ["#060911", "#090e1a", "#0d1424", "#111b2e", "#16233b"]
        band_h = max(1, horizon_y // len(sky_bands) + 1)
        for idx, col in enumerate(sky_bands):
            y0 = idx * band_h
            y1 = min(horizon_y, (idx + 1) * band_h)
            if y1 > y0:
                self._px(0, y0, w, y1 - y0, col)

        for idx, (sx, sy, col, sz) in enumerate(self.stars):
            if sy < horizon_y - 12 and (self.tick + idx) % 14 != 0:
                self._px(sx % w, sy, sz, sz, col)

        mx, my = w - 105, 36
        self.canvas.create_oval(mx - 22, my - 22, mx + 22, my + 22, outline="#1e3a5f", width=1)
        self.canvas.create_oval(mx - 14, my - 14, mx + 14, my + 14, fill="#e2e8f0", outline="#cbd5e1", width=1)
        self.canvas.create_oval(mx - 8, my - 16, mx + 16, my + 10, fill="#0d1424", outline="")
        self._px(mx - 10, my - 2, 2, 2, "#94a3b8")
        self._px(mx - 6, my + 5, 3, 2, "#94a3b8")

        far_peaks = [(0, 52, 170), (140, 68, 220), (330, 58, 200), (500, 74, 240), (690, 55, 190)]
        for px, height, span in far_peaks:
            pts = [px, horizon_y, px + span // 2, horizon_y - height, px + span, horizon_y]
            self.canvas.create_polygon(pts, fill="#162136", outline="#24344f", width=1)
            snow_pts = [
                px + span // 2,
                horizon_y - height,
                px + span // 2 - span // 6,
                horizon_y - int(height * 0.58),
                px + span // 2 + 4,
                horizon_y - int(height * 0.65),
                px + span // 2 + span // 5,
                horizon_y - int(height * 0.55),
            ]
            self.canvas.create_polygon(snow_pts, fill="#94a3b8", outline="")

        self._px(0, horizon_y - 4, w, 6, "#25354d")
        for x in range(0, w, 16):
            crest_h = 2 + ((x * 13) % 5)
            self._px(x, horizon_y - 4 - crest_h, 12, crest_h, "#475569")
            self._px(x + 1, horizon_y - 4 - crest_h, 10, 1, "#cbd5e1")

    def _draw_crater_ground(self, w: int, h: int, horizon_y: int, cx: int, cy: int) -> None:
        self._px(0, horizon_y, w, h - horizon_y, PALETTE["snow_base"])

        for rx, ry, col in [(245, 138, "#1b273b"), (185, 104, "#223047"), (125, 72, "#283852")]:
            self.canvas.create_oval(cx - rx, cy - ry, cx + rx, cy + ry, fill=col, outline="#334663", width=1)

        angles = [-2.45, -0.68, 2.45, 0.68, -1.57, 1.57, 0.0]
        for ang in angles:
            for dist in range(42, 195, 10):
                px = int(cx + math.cos(ang) * dist)
                py = int(cy + math.sin(ang) * (dist * 0.58))
                self._px(px - 3, py - 2, 6, 3, "#334155")
                self._px(px - 2, py - 2, 4, 1, "#64748b")

        for i in range(0, w, 28):
            for j in range(horizon_y + 10, h - 10, 26):
                if abs(i - cx) < 95 and abs(j - cy) < 60:
                    continue
                shift = (i * 11 + j * 7) % 13
                self._px(i + shift, j, 10, 2, PALETTE["snow_light"])
                self._px(i + shift + 2, j - 1, 6, 1, "#475569")

    def _draw_heat_zones(self, cx: int, cy: int) -> None:
        heat = self.game.heating_level
        pulse = math.sin(self.tick * 0.22) * 3.0
        zones = {
            0: [],
            1: [("#1d4ed8", "#38bdf8", 102)],
            2: [("#1d4ed8", "#38bdf8", 158), ("#c2410c", "#fb923c", 108)],
            3: [("#1d4ed8", "#38bdf8", 215), ("#c2410c", "#fb923c", 155), ("#b91c1c", "#f87171", 102)],
        }
        for outer_c, inner_c, base_r in zones.get(heat, []):
            rx = int(base_r + pulse)
            ry = int((base_r + pulse) * 0.58)
            self.canvas.create_oval(cx - rx, cy - ry, cx + rx, cy + ry, outline=outer_c, width=2, dash=(4, 3))
            self.canvas.create_oval(
                cx - rx + 2, cy - ry + 1, cx + rx - 2, cy + ry - 1, outline=inner_c, width=1, dash=(2, 6)
            )

    def _draw_arcane_core(self, cx: int, cy: int) -> None:
        heat = self.game.heating_level
        core_palettes = {
            0: ("#1e3a8a", "#38bdf8", "#bae6fd"),
            1: ("#92400e", "#f59e0b", "#fef08a"),
            2: ("#9a3412", "#f97316", "#fed7aa"),
            3: ("#7f1d1d", "#ef4444", "#fecaca"),
        }
        c_dark, c_mid, c_bright = core_palettes.get(heat, core_palettes[1])

        self.canvas.create_oval(cx - 38, cy + 12, cx + 38, cy + 32, fill="#090d16", outline="")
        self._px(cx - 32, cy + 6, 64, 16, "#1e293b", "#0f172a")
        self._px(cx - 30, cy + 6, 60, 2, "#64748b")
        for step_x in range(-26, 26, 8):
            self._px(cx + step_x, cy + 9, 4, 10, "#334155")
            self._px(cx + step_x + 1, cy + 10, 2, 8, "#0f172a")

        self._px(cx - 22, cy - 22, 44, 28, "#334155", "#0f172a")
        self._px(cx - 20, cy - 22, 4, 26, "#475569")
        self._px(cx + 16, cy - 22, 4, 26, "#1e293b")

        self._px(cx - 26, cy - 12, 5, 22, "#92400e", "#451a03")
        self._px(cx + 21, cy - 12, 5, 22, "#92400e", "#451a03")
        self._px(cx - 25, cy - 11, 2, 20, PALETTE["border_gold"])
        self._px(cx + 22, cy - 11, 2, 20, PALETTE["border_gold"])

        self._px(cx - 12, cy - 17, 24, 18, "#090d16", PALETTE["border_gold_dim"])
        flicker = (self.tick % 4) - 1
        self._px(cx - 10, cy - 15, 20, 14, c_dark)
        self._px(cx - 7, cy - 13 + (flicker // 2), 14, 10, c_mid)
        self._px(cx - 3, cy - 10, 6, 5, c_bright)

        for gx in range(cx - 8, cx + 10, 4):
            self._px(gx, cy - 17, 1, 18, "#475569")

        self._px(cx - 16, cy - 30, 32, 8, "#475569", "#0f172a")
        self._px(cx - 14, cy - 30, 28, 2, "#94a3b8")
        self._px(cx - 10, cy - 42, 20, 12, "#334155", "#0f172a")
        bob = int(round(math.sin(self.tick * 0.3) * 2))
        self._px(cx - 4, cy - 56 + bob, 8, 10, c_mid, c_bright)
        self._px(cx - 2, cy - 58 + bob, 4, 14, c_bright)

        if heat > 0:
            for emb in self.embers:
                emb[1] += emb[2] * (0.8 + heat * 0.35)
                if emb[1] > 52:
                    emb[1] = 0
                    emb[0] = random.uniform(-16, 16)
                ex = int(cx + emb[0] + math.sin((self.tick + emb[1]) * 0.2) * 3)
                ey = int(cy - 54 - emb[1])
                self._px(ex, ey, 2, 2, c_bright if emb[1] < 24 else c_mid)

        self._px(cx - 64, cy + 25, 128, 15, "#0d1117", PALETTE["border_gold_dim"])
        self.canvas.create_text(
            cx,
            cy + 32,
            text=f"CŒUR ARCANIQUE · NIV {heat}/3",
            fill=PALETTE["border_gold"],
            font=("Consolas", 8, "bold"),
        )

    def _draw_building_sprite(self, key: str, bx: int, by: int) -> None:
        b = self.game.buildings.get(key)
        if b is None or not b.owned:
            return

        self.canvas.create_oval(bx - 26, by + 10, bx + 26, by + 22, fill="#090d16", outline="")

        styles = {
            "Charbon": ("#334155", "#1e293b", "#f59e0b", "MINE"),
            "Bois": ("#5c3a21", "#3e2723", "#22c55e", "SCIERIE"),
            "Acier": ("#475569", "#1e293b", "#ef4444", "FONDERIE"),
            "Nourriture": ("#4d3b2b", "#292524", "#eab308", "CHASSE"),
            "Bastion_Garde": ("#3b4b6b", "#1e293b", "#38bdf8", "BASTION"),
            "Sanctuaire_Mana": ("#4c1d95", "#2e1065", "#c084fc", "SANCTUAIRE"),
            "Balise_Refuge": ("#374151", "#111827", "#22d3ee", "BALISE"),
        }
        wall_main, wall_shadow, accent, short_name = styles.get(key, ("#475569", "#1e293b", "#f59e0b", key[:8]))

        self._px(bx - 20, by - 8, 40, 22, wall_main, "#0f172a")
        self._px(bx + 8, by - 8, 12, 22, wall_shadow)
        for py in range(by - 7, by + 13, 4):
            self._px(bx - 20, py, 3, 2, "#64748b")
            self._px(bx + 17, py, 3, 2, "#475569")

        for step in range(6):
            rw = 46 - step * 6
            rx = bx - rw // 2
            ry = by - 10 - step * 2
            self._px(rx, ry, rw, 2, accent if step < 4 else "#64748b")
            self._px(rx, ry - 1, rw, 1, "#e2e8f0")

        self._px(bx - 4, by + 2, 8, 12, "#1c1917", "#090d16")
        self._px(bx - 3, by + 3, 6, 1, PALETTE["border_gold_dim"])
        win_col = "#fef08a" if (self.tick + bx) % 18 != 0 else "#f59e0b"
        self._px(bx - 14, by - 2, 6, 6, win_col, "#0f172a")
        self._px(bx + 8, by - 2, 6, 6, win_col, "#0f172a")
        self._px(bx - 11, by - 2, 1, 6, "#1e293b")
        self._px(bx + 11, by - 2, 1, 6, "#1e293b")

        if key in ("Charbon", "Acier"):
            self._px(bx + 11, by - 24, 6, 10, "#334155", "#0f172a")
            smoke_y = by - 28 - (self.tick % 8)
            self._px(bx + 12, smoke_y, 4, 3, "#94a3b8")
        elif key in ("Sanctuaire_Mana", "Balise_Refuge"):
            bob = int(math.sin(self.tick * 0.35) * 2)
            self._px(bx - 2, by - 27 + bob, 5, 6, accent, "#ffffff")

        tag = f"{short_name} Nv.{b.level}"
        tag_w = len(tag) * 6 + 8
        self._px(bx - tag_w // 2, by + 16, tag_w, 13, "#0d1117", PALETTE["border_iron"])
        self.canvas.create_text(bx, by + 22, text=tag, fill=PALETTE["text_ivory"], font=("Consolas", 7, "bold"))

    def _draw_fine_unit_sprite(self, unit, ux: int, uy: int, idx: int) -> None:
        bob = int(round(math.sin(self.tick * 0.28 + idx) * 1.2)) if unit.is_alive else 0
        y = uy + bob

        self.canvas.create_oval(ux - 9, uy + 8, ux + 9, uy + 14, fill="#090d16", outline="")

        role_style = {
            "Garde Urbain": ("#2563eb", "#94a3b8", "#e2e8f0", "shield"),
            "Officier": ("#ca8a04", "#1e293b", "#fef08a", "cape"),
            "Sorcière": ("#7e22ce", "#3b0764", "#22d3ee", "hat"),
            "Moine": ("#ea580c", "#7c2d12", "#fde047", "hood"),
            "Harponneur": ("#059669", "#064e3b", "#d97706", "spear"),
        }
        body_c, trim_c, accent_c, gear = role_style.get(unit.role, ("#64748b", "#334155", "#f8fafc", "none"))
        if not unit.is_alive:
            body_c, trim_c, accent_c = "#475569", "#1e293b", "#ef4444"

        self._px(ux - 4, y + 4, 3, 6, "#1e293b")
        self._px(ux + 1, y + 4, 3, 6, "#1e293b")

        if gear in ("cape", "hat"):
            self._px(ux - 6, y - 5, 12, 10, trim_c)

        self._px(ux - 5, y - 6, 10, 10, body_c, "#0f172a")
        self._px(ux - 5, y - 1, 10, 2, trim_c)
        self._px(ux - 1, y - 1, 2, 2, PALETTE["border_gold"])

        skin = "#fed7aa" if unit.is_alive else "#94a3b8"
        self._px(ux - 4, y - 13, 8, 7, skin, "#0f172a")
        self._px(ux - 2, y - 10, 1, 1, "#0f172a")
        self._px(ux + 2, y - 10, 1, 1, "#0f172a")

        if gear == "shield":
            self._px(ux - 5, y - 15, 10, 3, accent_c)
            self._px(ux - 9, y - 6, 4, 9, "#cbd5e1", "#1e293b")
            self._px(ux - 8, y - 4, 2, 5, "#3b82f6")
        elif gear == "hat":
            self._px(ux - 6, y - 14, 12, 2, trim_c)
            self._px(ux - 4, y - 17, 8, 3, body_c)
            self._px(ux - 2, y - 20, 4, 3, body_c)
            self._px(ux + 6, y - 13, 2, 21, "#78350f")
            self._px(ux + 5, y - 15, 4, 3, accent_c)
        elif gear == "cape":
            self._px(ux - 6, y - 15, 12, 3, "#1e293b")
            self._px(ux - 4, y - 16, 8, 1, accent_c)
        elif gear == "hood":
            self._px(ux - 5, y - 14, 10, 4, trim_c)
            self._px(ux + 6, y - 4, 3, 3, accent_c)
        elif gear == "spear":
            self._px(ux - 5, y - 14, 10, 3, trim_c)
            self._px(ux + 6, y - 16, 1, 25, "#92400e")
            self._px(ux + 5, y - 18, 3, 3, "#e2e8f0")

        pv_r = max(0.0, min(1.0, unit.pv / max(1, unit.max_pv)))
        mn_r = max(0.0, min(1.0, unit.mana / max(1, unit.max_mana)))
        self._px(ux - 12, y - 25, 24, 3, "#090d16")
        self._px(ux - 12, y - 25, int(24 * pv_r), 3, "#22c55e" if not unit.sick else "#eab308")
        self._px(ux - 12, y - 21, 24, 2, "#090d16")
        self._px(ux - 12, y - 21, int(24 * mn_r), 2, "#38bdf8")

        self.canvas.create_text(
            ux,
            uy + 19,
            text=unit.name,
            fill="#fca5a5" if unit.sick else PALETTE["text_ivory"],
            font=("Consolas", 7, "bold"),
        )

    def _draw_snowstorm(self, w: int, h: int) -> None:
        speed_mult = 0.25 if self.game.time_speed == 0 else (1.0 if self.game.time_speed == 1 else 2.2)
        wind = (0.7 + max(0, (14 - self.game.temperature) * 0.08)) * speed_mult
        fall = (1.0 + max(0, (14 - self.game.temperature) * 0.11)) * speed_mult
        for flake in self.snowflakes:
            flake[4] += 0.15 * speed_mult
            flake[0] = (flake[0] + flake[2] * wind + math.sin(flake[4]) * 0.5) % w
            flake[1] = (flake[1] + flake[2] * fall) % h
            sz = int(flake[3])
            self._px(int(flake[0]), int(flake[1]), sz, sz, "#e2e8f0" if sz == 2 else "#94a3b8")

    def draw_scene(self) -> None:
        if self.game.time_speed > 0 or self.tick == 0:
            self.tick += 1 if self.game.time_speed <= 1 else 2
        self.canvas.delete("all")
        w = max(680, self.canvas.winfo_width())
        h = max(400, self.canvas.winfo_height())
        horizon_y = int(h * 0.30)
        cx, cy = w // 2, int(h * 0.58)

        self._draw_sky_and_horizon(w, h, horizon_y)
        self._draw_crater_ground(w, h, horizon_y, cx, cy)
        self._draw_heat_zones(cx, cy)

        building_slots = {
            "Charbon": (cx - 195, cy - 42),
            "Bois": (cx + 195, cy - 42),
            "Acier": (cx - 185, cy + 72),
            "Nourriture": (cx + 185, cy + 72),
            "Bastion_Garde": (cx - 105, cy - 92),
            "Sanctuaire_Mana": (cx + 105, cy - 92),
            "Balise_Refuge": (cx, cy + 96),
        }
        for b_key, (bx, by) in sorted(building_slots.items(), key=lambda item: item[1][1]):
            self._draw_building_sprite(b_key, bx, by)

        self._draw_arcane_core(cx, cy)

        total_u = max(1, len(self.game.units))
        for idx, unit in enumerate(self.game.units):
            angle = (2 * math.pi * idx / total_u) - math.pi / 2
            ux = int(cx + math.cos(angle) * 86)
            uy = int(cy + math.sin(angle) * 52)
            self._draw_fine_unit_sprite(unit, ux, uy, idx)

        self._draw_snowstorm(w, h)


class Display:
    """Interface graphique complète (style Frostpunk Fin-Pixel) avec système de temps."""

    def __init__(self, game: Game, enable_gui: bool = True) -> None:
        self.game = game
        self.enable_gui = enable_gui
        self.root: tk.Tk | None = None
        self.renderer: FinePixelRenderer | None = None
        self.unit_vars: list[tk.StringVar] = []
        self._anim_after_id: str | None = None
        self._last_frame_ts: float = time.monotonic()
        self._resolving_day: bool = False

        if self.enable_gui:
            try:
                self._build_gui()
            except Exception as exc:
                print(f"[Info] Interface graphique indisponible ({exc}), bascule en mode console.")
                self.root = None

    def _build_gui(self) -> None:
        self.root = tk.Tk()
        self.root.title("VOID PUNK — Bastion Arcanique (Frostpunk Fin-Pixel Edition)")
        self.root.geometry("1280x820")
        self.root.minsize(1120, 740)
        self.root.configure(bg=PALETTE["bg_dark"])

        # === BARRE SUPÉRIEURE ===
        top_bar = tk.Frame(
            self.root,
            bg=PALETTE["panel_bg"],
            highlightbackground=PALETTE["border_gold"],
            highlightthickness=2,
            padx=12,
            pady=8,
        )
        top_bar.pack(fill="x", padx=10, pady=(10, 6))

        self.lbl_day = tk.Label(
            top_bar, text="JOUR 1/15", font=("Consolas", 13, "bold"), fg=PALETTE["border_gold"], bg=PALETTE["panel_bg"]
        )
        self.lbl_day.pack(side="left", padx=(0, 10))

        time_box = tk.Frame(top_bar, bg=PALETTE["panel_bg"])
        time_box.pack(side="left", padx=(0, 10))
        self.lbl_day_progress = tk.Label(
            time_box,
            text="TEMPS : 0% (1x)",
            font=("Consolas", 9, "bold"),
            fg=PALETTE["time_amber"],
            bg=PALETTE["panel_bg"],
        )
        self.lbl_day_progress.pack(anchor="w")
        self.time_canvas = tk.Canvas(
            time_box, width=130, height=10, bg="#090c12", highlightthickness=1, highlightbackground="#334155"
        )
        self.time_canvas.pack(anchor="w")

        self.speed_buttons: dict[int, tk.Button] = {}
        for sp_val, sp_label in [(0, "II PAUSE"), (1, "> 1x"), (3, ">> 3x")]:
            btn = tk.Button(
                top_bar,
                text=sp_label,
                font=("Consolas", 9, "bold"),
                bg=PALETTE["btn_bg"],
                fg=PALETTE["text_ivory"],
                activebackground=PALETTE["btn_hover"],
                relief="ridge",
                bd=2,
                padx=6,
                command=lambda s=sp_val: self._on_set_time_speed(s),
            )
            btn.pack(side="left", padx=2)
            self.speed_buttons[sp_val] = btn

        self.lbl_temp = tk.Label(
            top_bar, text="TEMP: 14°C", font=("Consolas", 11, "bold"), fg=PALETTE["arcane_cyan"], bg=PALETTE["panel_bg"]
        )
        self.lbl_temp.pack(side="left", padx=(10, 10))

        self.lbl_heat = tk.Label(
            top_bar, text="CŒUR: 2/3", font=("Consolas", 11, "bold"), fg=PALETTE["heat_2"], bg=PALETTE["panel_bg"]
        )
        self.lbl_heat.pack(side="left", padx=(0, 10))

        self.lbl_arrival = tk.Label(
            top_bar,
            text="ARRIVÉE: 35%",
            font=("Consolas", 10, "bold"),
            fg=PALETTE["arcane_purple"],
            bg=PALETTE["panel_bg"],
        )
        self.lbl_arrival.pack(side="left", padx=(0, 10))

        self.lbl_resources = tk.Label(
            top_bar,
            text="",
            font=("Consolas", 10, "bold"),
            fg=PALETTE["text_ivory"],
            bg=PALETTE["panel_bg"],
        )
        self.lbl_resources.pack(side="right")

        # === ZONE CENTRALE ===
        center_frame = tk.Frame(self.root, bg=PALETTE["bg_dark"])
        center_frame.pack(fill="both", expand=True, padx=10, pady=4)

        left_col = tk.Frame(center_frame, bg=PALETTE["bg_dark"])
        left_col.pack(side="left", fill="both", expand=True, padx=(0, 8))

        canvas_frame = tk.Frame(
            left_col,
            bg=PALETTE["panel_bg"],
            highlightbackground=PALETTE["border_iron"],
            highlightthickness=2,
        )
        canvas_frame.pack(fill="both", expand=True)

        self.scene_canvas = tk.Canvas(canvas_frame, bg="#090c12", highlightthickness=0, height=430)
        self.scene_canvas.pack(fill="both", expand=True)
        self.renderer = FinePixelRenderer(self.scene_canvas, self.game)

        ctrl_bar = tk.Frame(
            left_col,
            bg=PALETTE["panel_bg"],
            highlightbackground=PALETTE["border_gold"],
            highlightthickness=1,
            padx=10,
            pady=8,
        )
        ctrl_bar.pack(fill="x", pady=(6, 0))

        tk.Label(
            ctrl_bar,
            text="CHAUFFAGE :",
            font=("Consolas", 9, "bold"),
            fg=PALETTE["border_gold"],
            bg=PALETTE["panel_bg"],
        ).pack(side="left", padx=(0, 6))

        self.heat_buttons: list[tk.Button] = []
        heat_labels = ["0: Éteint", "1: Faible", "2: Moyen", "3: Max"]
        for lvl, txt in enumerate(heat_labels):
            btn = tk.Button(
                ctrl_bar,
                text=txt,
                font=("Consolas", 8, "bold"),
                bg=PALETTE["btn_bg"],
                fg=PALETTE["text_ivory"],
                activebackground=PALETTE["btn_hover"],
                relief="ridge",
                bd=2,
                command=lambda l=lvl: self._on_set_heat(l),
            )
            btn.pack(side="left", padx=2)
            self.heat_buttons.append(btn)

        tk.Button(
            ctrl_bar,
            text="BÂTIMENTS",
            font=("Consolas", 9, "bold"),
            bg="#2e1d47",
            fg=PALETTE["arcane_purple"],
            relief="ridge",
            bd=2,
            command=lambda: self._run_paused_modal(self._open_buildings_modal),
        ).pack(side="right", padx=3)

        tk.Button(
            ctrl_bar,
            text="BOUTIQUE",
            font=("Consolas", 9, "bold"),
            bg="#3b2f1e",
            fg=PALETTE["border_gold"],
            relief="ridge",
            bd=2,
            command=lambda: self._run_paused_modal(self._open_shop_modal),
        ).pack(side="right", padx=3)

        tk.Button(
            ctrl_bar,
            text="POTIONS / BUFFS",
            font=("Consolas", 9, "bold"),
            bg="#163547",
            fg=PALETTE["arcane_cyan"],
            relief="ridge",
            bd=2,
            command=lambda: self._run_paused_modal(self._open_consumable_modal),
        ).pack(side="right", padx=3)

        log_frame = tk.Frame(
            left_col,
            bg=PALETTE["panel_bg"],
            highlightbackground=PALETTE["border_iron"],
            highlightthickness=1,
            padx=8,
            pady=6,
        )
        log_frame.pack(fill="x", pady=(6, 0))

        tk.Label(
            log_frame,
            text="CHRONIQUES DU BASTION & PASSIFS ACTIFS",
            font=("Consolas", 9, "bold"),
            fg=PALETTE["border_gold"],
            bg=PALETTE["panel_bg"],
        ).pack(anchor="w")

        self.log_text = tk.Text(
            log_frame,
            height=6,
            bg="#090c12",
            fg=PALETTE["text_ivory"],
            font=("Consolas", 9),
            relief="flat",
            state="disabled",
            wrap="word",
        )
        self.log_text.pack(fill="x", pady=(4, 0))

        right_col = tk.Frame(
            center_frame,
            width=440,
            bg=PALETTE["panel_bg"],
            highlightbackground=PALETTE["border_gold"],
            highlightthickness=2,
            padx=10,
            pady=8,
        )
        right_col.pack(side="right", fill="y")
        right_col.pack_propagate(False)

        tk.Label(
            right_col,
            text="GARNISON & ASSIGNATIONS",
            font=("Consolas", 11, "bold"),
            fg=PALETTE["border_gold"],
            bg=PALETTE["panel_bg"],
        ).pack(anchor="w", pady=(0, 6))

        self.units_container = tk.Frame(right_col, bg=PALETTE["panel_bg"])
        self.units_container.pack(fill="both", expand=True)

        # === BARRE INFÉRIEURE ===
        bottom_bar = tk.Frame(
            self.root,
            bg=PALETTE["panel_bg"],
            highlightbackground=PALETTE["border_gold"],
            highlightthickness=2,
            padx=14,
            pady=10,
        )
        bottom_bar.pack(fill="x", padx=10, pady=(6, 10))

        hope_box = tk.Frame(bottom_bar, bg=PALETTE["panel_bg"])
        hope_box.pack(side="left", fill="x", expand=True, padx=(0, 14))
        self.lbl_hope = tk.Label(
            hope_box, text="ESPOIR : 50%", font=("Consolas", 10, "bold"), fg=PALETTE["hope_blue"], bg=PALETTE["panel_bg"]
        )
        self.lbl_hope.pack(anchor="w")
        self.hope_canvas = tk.Canvas(hope_box, height=18, bg="#090c12", highlightthickness=1, highlightbackground="#334155")
        self.hope_canvas.pack(fill="x", pady=(2, 0))

        disc_box = tk.Frame(bottom_bar, bg=PALETTE["panel_bg"])
        disc_box.pack(side="left", fill="x", expand=True, padx=(0, 18))
        self.lbl_disc = tk.Label(
            disc_box,
            text="MÉCONTENTEMENT : 20%",
            font=("Consolas", 10, "bold"),
            fg=PALETTE["discontent_red"],
            bg=PALETTE["panel_bg"],
        )
        self.lbl_disc.pack(anchor="w")
        self.disc_canvas = tk.Canvas(disc_box, height=18, bg="#090c12", highlightthickness=1, highlightbackground="#334155")
        self.disc_canvas.pack(fill="x", pady=(2, 0))

        self.btn_next_day = tk.Button(
            bottom_bar,
            text="FIN DE JOURNÉE >>",
            font=("Consolas", 11, "bold"),
            bg="#7c2d12",
            fg="#fef3c7",
            activebackground="#9a3412",
            activeforeground="#ffffff",
            relief="ridge",
            bd=3,
            padx=16,
            pady=6,
            command=self._on_advance_day,
        )
        self.btn_next_day.pack(side="right")

        self._rebuild_units_panel()
        self.update_display()
        self._last_frame_ts = time.monotonic()
        self._animate_loop()

    def _run_paused_modal(self, modal_fn) -> None:
        if self.root is None:
            return
        prev_speed = self.game.time_speed
        self.game.set_time_speed(0)
        self.update_display()
        try:
            modal_fn()
        finally:
            if prev_speed > 0 and not self._resolving_day:
                self.game.set_time_speed(prev_speed)
            self.update_display()

    def _on_set_time_speed(self, speed: int) -> None:
        if self.game.set_time_speed(speed):
            labels = {
                0: "Temps mis en PAUSE.",
                1: "Vitesse réglée sur TEMPS NORMAL (1x).",
                3: "Vitesse réglée sur AVANCE RAPIDE (3x).",
            }
            self._append_log([labels[speed]])
            self.update_display()

    def _animate_loop(self) -> None:
        if self.root is None or self.renderer is None:
            return
        now = time.monotonic()
        dt = max(0.0, min(0.5, now - self._last_frame_ts))
        self._last_frame_ts = now

        try:
            if not self._resolving_day and self.game.day <= self.game.days:
                day_completed = self.game.advance_time(dt)
                self._update_time_bar()
                if day_completed:
                    self._on_advance_day()
                    return
            self.renderer.draw_scene()
            self._anim_after_id = self.root.after(80, self._animate_loop)
        except Exception:
            pass

    def _update_time_bar(self) -> None:
        if self.root is None:
            return
        prog = max(0.0, min(100.0, self.game.day_progress))
        sp = self.game.time_speed
        sp_txt = "PAUSE" if sp == 0 else f"{sp}x"
        self.lbl_day_progress.configure(text=f"TEMPS : {int(prog)}% ({sp_txt})")
        self.time_canvas.delete("all")
        tw = max(40, self.time_canvas.winfo_width())
        fill_col = "#64748b" if sp == 0 else ("#22d3ee" if sp == 3 else PALETTE["time_amber"])
        self.time_canvas.create_rectangle(0, 0, int(tw * (prog / 100.0)), 10, fill=fill_col, outline="")

    def _append_log(self, lines: list[str]) -> None:
        if self.root is None or not lines:
            return
        self.log_text.configure(state="normal")
        for line in lines:
            self.log_text.insert("end", f"> {line}\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def _rebuild_units_panel(self) -> None:
        if self.root is None:
            return
        for child in self.units_container.winfo_children():
            child.destroy()
        self.unit_vars.clear()

        for idx, unit in enumerate(self.game.units):
            card = tk.Frame(
                self.units_container,
                bg=PALETTE["panel_alt"],
                highlightbackground="#ef4444" if unit.sick else PALETTE["border_iron"],
                highlightthickness=1,
                padx=8,
                pady=5,
            )
            card.pack(fill="x", pady=3)

            status = "MALADE" if unit.sick else ("KO" if not unit.is_alive else "ACTIF")
            header = (
                f"{unit.name} [{unit.role}] — {status}\n"
                f"PV {unit.pv}/{unit.max_pv} | Mana {unit.mana}/{unit.max_mana} | "
                f"FOR:{unit.effective_for()} RES:{unit.effective_res()} INT:{unit.effective_int()} "
                f"DEX:{unit.effective_dex()} AGI:{unit.effective_agi()}"
            )
            tk.Label(
                card,
                text=header,
                justify="left",
                font=("Consolas", 8),
                fg="#fca5a5" if unit.sick else PALETTE["text_ivory"],
                bg=PALETTE["panel_alt"],
            ).pack(anchor="w")

            row = tk.Frame(card, bg=PALETTE["panel_alt"])
            row.pack(fill="x", pady=(3, 0))
            tk.Label(row, text="Tâche :", font=("Consolas", 8, "bold"), fg=PALETTE["text_muted"], bg=PALETTE["panel_alt"]).pack(
                side="left"
            )

            var = tk.StringVar(value=unit.assigned_task)
            self.unit_vars.append(var)
            menu = tk.OptionMenu(
                row,
                var,
                *TASKS,
                command=lambda val, u_idx=idx: self._on_assign_unit(u_idx, val),
            )
            menu.configure(
                font=("Consolas", 8, "bold"),
                bg=PALETTE["btn_bg"],
                fg=PALETTE["text_ivory"],
                highlightthickness=0,
                relief="flat",
            )
            menu.pack(side="right", fill="x", expand=True, padx=(6, 0))

    def _on_assign_unit(self, unit_index: int, task: str) -> None:
        if not self.game.assign_task(unit_index, task):
            self._append_log([f"Assignation impossible pour {self.game.units[unit_index].name}."])
        self.update_display()

    def _on_set_heat(self, level: int) -> None:
        if self.game.set_heating_level(level):
            self._append_log([f"Niveau de chauffage réglé sur {level}/3."])
            self.update_display()

    def _on_advance_day(self) -> None:
        if self.root is None or self._resolving_day:
            return
        self._resolving_day = True
        prev_speed = self.game.time_speed if self.game.time_speed > 0 else 1
        self.game.set_time_speed(0)

        try:
            self.game.logs.clear()
            self.game.apply_building_passives_start_of_day()

            if self.game.day % 3 == 0:
                available = [l for l in LAWS_POOL if l not in self.game.active_laws]
                if available:
                    proposals = random.sample(available, k=min(2, len(available)))
                    chosen_law = self._ask_law_modal(proposals)
                    if chosen_law is not None:
                        self.game.apply_law(chosen_law)

            ev_type, options = self.game.handle_event(choice=None)
            ev_choice = self._ask_event_modal(ev_type, options)
            self.game.handle_event(choice=ev_choice)

            self.game.process_tasks()
            self.game.apply_heating_and_survival()
            self._append_log(self.game.logs)
            self._rebuild_units_panel()
            self.update_display()

            game_over, reason = self.game.is_game_over()
            if game_over:
                self._show_end_modal("CHUTE DU BASTION", reason, victory=False)
                return

            if self.game.day >= self.game.days:
                self._show_end_modal(
                    "SURVIE ACCOMPLIE",
                    f"Victoire ! Le bastion a survécu {self.game.days} jours.\n"
                    f"Espoir final : {self.game.espoir}% | Mécontentement : {self.game.malcontentment}%.",
                    victory=True,
                )
                return

            self.game.advance_day_end()
            self.game.reset_day_progress()
            self.game.set_time_speed(prev_speed)
            self._rebuild_units_panel()
            self.update_display()
        finally:
            self._resolving_day = False
            self._last_frame_ts = time.monotonic()
            if self.root is not None and self.btn_next_day["state"] != "disabled":
                self._anim_after_id = self.root.after(80, self._animate_loop)

    def _ask_law_modal(self, proposals: list[Law]) -> Law | None:
        result: list[Law | None] = [None]
        win = tk.Toplevel(self.root)
        win.title("Livre des Lois — Décret du Bastion")
        win.configure(bg=PALETTE["panel_bg"])
        win.grab_set()

        tk.Label(
            win,
            text=f"JOUR {self.game.day} — PROMULGUER UNE LOI",
            font=("Consolas", 12, "bold"),
            fg=PALETTE["border_gold"],
            bg=PALETTE["panel_bg"],
            pady=10,
        ).pack(padx=16)

        for law in proposals:
            frame = tk.Frame(win, bg=PALETTE["panel_alt"], highlightbackground=PALETTE["border_iron"], highlightthickness=1, padx=10, pady=8)
            frame.pack(fill="x", padx=16, pady=6)
            tk.Label(frame, text=law.title, font=("Consolas", 10, "bold"), fg=PALETTE["border_gold"], bg=PALETTE["panel_alt"]).pack(anchor="w")
            tk.Label(frame, text=law.description, font=("Consolas", 9), fg=PALETTE["text_ivory"], bg=PALETTE["panel_alt"], wraplength=440, justify="left").pack(anchor="w", pady=(2, 6))
            tk.Button(
                frame,
                text="Signer ce décret",
                font=("Consolas", 9, "bold"),
                bg="#3b2f1e",
                fg=PALETTE["border_gold"],
                command=lambda l=law: (result.__setitem__(0, l), win.destroy()),
            ).pack(anchor="e")

        tk.Button(
            win,
            text="Reporter le vote",
            font=("Consolas", 9),
            bg=PALETTE["btn_bg"],
            fg=PALETTE["text_muted"],
            command=win.destroy,
        ).pack(pady=10)

        self.root.wait_window(win)
        return result[0]

    def _ask_event_modal(self, ev_type: str, options: list[str]) -> int:
        choice_holder = [1]
        win = tk.Toplevel(self.root)
        win.title(f"Alerte du Bastion — {ev_type}")
        win.configure(bg=PALETTE["panel_bg"])
        win.grab_set()

        tk.Label(
            win,
            text=f"ÉVÉNEMENT : {ev_type.upper()}",
            font=("Consolas", 12, "bold"),
            fg=PALETTE["arcane_cyan"],
            bg=PALETTE["panel_bg"],
            pady=10,
        ).pack(padx=18)

        for idx, opt in enumerate(options, start=1):
            tk.Button(
                win,
                text=f"{idx}. {opt}",
                font=("Consolas", 9, "bold"),
                bg=PALETTE["btn_bg"],
                fg=PALETTE["text_ivory"],
                wraplength=460,
                justify="left",
                padx=12,
                pady=8,
                command=lambda c=idx: (choice_holder.__setitem__(0, c), win.destroy()),
            ).pack(fill="x", padx=18, pady=5)

        self.root.wait_window(win)
        return choice_holder[0]

    def _open_buildings_modal(self) -> None:
        if self.root is None:
            return
        win = tk.Toplevel(self.root)
        win.title("Forge & Architecture — Achat, Amélioration et Passifs")
        win.geometry("780x580")
        win.configure(bg=PALETTE["panel_bg"])
        win.grab_set()

        info_var = tk.StringVar()

        def refresh_buildings() -> None:
            chance_pct = int(round(self.game.get_arrival_chance() * 100))
            info_var.set(
                f"Or : {self.game.player.money} | Améliorations : {self.game.upgrades_count} | "
                f"Probabilité d'arrivée d'un allié : {chance_pct} %"
            )
            for w in container.winfo_children():
                w.destroy()

            for key, b in self.game.buildings.items():
                card = tk.Frame(
                    container,
                    bg=PALETTE["panel_alt"],
                    highlightbackground=PALETTE["border_gold"] if b.owned else PALETTE["border_iron"],
                    highlightthickness=1,
                    padx=10,
                    pady=7,
                )
                card.pack(fill="x", pady=4)

                left = tk.Frame(card, bg=PALETTE["panel_alt"])
                left.pack(side="left", fill="x", expand=True)

                state_txt = f"Niv. {b.level}/{b.max_level}" if b.owned else "NON CONSTRUIT"
                prod_txt = f" | Prod/travailleur : {b.output_per_worker()}" if b.resource_type else ""
                arr_bonus_pct = int(round(b.get_arrival_bonus() * 100)) if b.owned else int(round(b.arrival_chance_bonus * 100))

                tk.Label(
                    left,
                    text=f"{b.name} [{state_txt}]{prod_txt}",
                    font=("Consolas", 10, "bold"),
                    fg=PALETTE["border_gold"] if b.owned else PALETTE["text_muted"],
                    bg=PALETTE["panel_alt"],
                ).pack(anchor="w")

                tk.Label(
                    left,
                    text=f"Passif : {b.describe_passive()}  |  Bonus arrivée : +{arr_bonus_pct} %",
                    font=("Consolas", 9),
                    fg=PALETTE["arcane_cyan"],
                    bg=PALETTE["panel_alt"],
                ).pack(anchor="w")

                right = tk.Frame(card, bg=PALETTE["panel_alt"])
                right.pack(side="right")

                if not b.owned:
                    res_str = ", ".join(f"{k}:{v}" for k, v in b.buy_cost_resources.items())
                    cost_str = f"{b.buy_cost_money} Or" + (f" + {res_str}" if res_str else "")
                    tk.Button(
                        right,
                        text=f"Acheter ({cost_str})",
                        font=("Consolas", 8, "bold"),
                        bg="#1d3b2a",
                        fg="#86efac",
                        command=lambda k=key: (
                            self._append_log([self.game.buy_building(k)[1]]),
                            refresh_buildings(),
                            self.update_display(),
                        ),
                    ).pack()
                elif b.level < b.max_level:
                    m_cost, r_cost = b.get_upgrade_cost()
                    r_str = ", ".join(f"{k}:{v}" for k, v in r_cost.items())
                    up_str = f"{m_cost} Or" + (f" + {r_str}" if r_str else "")
                    tk.Button(
                        right,
                        text=f"Améliorer ({up_str})",
                        font=("Consolas", 8, "bold"),
                        bg="#3b2f1e",
                        fg=PALETTE["border_gold"],
                        command=lambda k=key: (
                            self._append_log([self.game.upgrade_building(k)[1]]),
                            refresh_buildings(),
                            self.update_display(),
                        ),
                    ).pack()
                else:
                    tk.Label(right, text="MAX", font=("Consolas", 9, "bold"), fg="#22c55e", bg=PALETTE["panel_alt"]).pack()

        tk.Label(
            win,
            textvariable=info_var,
            font=("Consolas", 10, "bold"),
            fg=PALETTE["border_gold"],
            bg=PALETTE["panel_bg"],
            pady=10,
        ).pack(padx=12)

        container = tk.Frame(win, bg=PALETTE["panel_bg"], padx=12, pady=4)
        container.pack(fill="both", expand=True)
        refresh_buildings()
        self.root.wait_window(win)

    def _open_consumable_modal(self) -> None:
        if self.root is None:
            return
        win = tk.Toplevel(self.root)
        win.title("Apothicaire — Potions & Parchemins")
        win.configure(bg=PALETTE["panel_bg"])
        win.grab_set()

        tk.Label(
            win,
            text="UTILISER UN CONSOMMABLE SUR UNE UNITÉ",
            font=("Consolas", 11, "bold"),
            fg=PALETTE["arcane_cyan"],
            bg=PALETTE["panel_bg"],
            pady=8,
        ).pack(padx=14)

        available = [(k, v) for k, v in self.game.player.consumables.items() if v > 0]
        if not available:
            tk.Label(win, text="Inventaire vide.", font=("Consolas", 10), fg=PALETTE["text_muted"], bg=PALETTE["panel_bg"]).pack(pady=14, padx=20)
            self.root.wait_window(win)
            return

        selected_item = tk.StringVar(value=available[0][0])
        selected_unit = tk.IntVar(value=0)

        for name, qty in available:
            item = self.game.catalog[name]
            tk.Radiobutton(
                win,
                text=f"{name} (x{qty}) [{item.rarity}] — {item.description}",
                variable=selected_item,
                value=name,
                font=("Consolas", 9),
                fg=PALETTE["text_ivory"],
                bg=PALETTE["panel_bg"],
                selectcolor=PALETTE["panel_alt"],
            ).pack(anchor="w", padx=16, pady=2)

        tk.Label(win, text="Cible :", font=("Consolas", 10, "bold"), fg=PALETTE["border_gold"], bg=PALETTE["panel_bg"]).pack(anchor="w", padx=16, pady=(10, 4))
        for idx, u in enumerate(self.game.units):
            tk.Radiobutton(
                win,
                text=f"{u.name} ({u.role}) — PV {u.pv}/{u.max_pv} | Mana {u.mana}/{u.max_mana}",
                variable=selected_unit,
                value=idx,
                font=("Consolas", 9),
                fg=PALETTE["text_ivory"],
                bg=PALETTE["panel_bg"],
                selectcolor=PALETTE["panel_alt"],
            ).pack(anchor="w", padx=16, pady=2)

        def apply_now() -> None:
            i_name = selected_item.get()
            u_idx = selected_unit.get()
            if self.game.player.consumables.get(i_name, 0) > 0:
                msg = self.game.catalog[i_name].apply_to(self.game.units[u_idx])
                self.game.player.consumables[i_name] -= 1
                if self.game.player.consumables[i_name] == 0:
                    del self.game.player.consumables[i_name]
                self._append_log([msg])
                self._rebuild_units_panel()
                self.update_display()
            win.destroy()

        tk.Button(
            win,
            text="Appliquer",
            font=("Consolas", 10, "bold"),
            bg="#163547",
            fg=PALETTE["arcane_cyan"],
            padx=14,
            pady=5,
            command=apply_now,
        ).pack(pady=12)
        self.root.wait_window(win)

    def _open_shop_modal(self) -> None:
        if self.root is None:
            return
        win = tk.Toplevel(self.root)
        win.title("Comptoir Marchand — Commerce & Reliques")
        win.configure(bg=PALETTE["panel_bg"])
        win.grab_set()

        header_var = tk.StringVar()

        def refresh_shop() -> None:
            header_var.set(f"Prospérité : {self.game.prosperity} | Crédits : {self.game.player.money} | Revente : 80 %")
            for w in body.winfo_children():
                w.destroy()

            tk.Label(body, text="Consommables :", font=("Consolas", 10, "bold"), fg=PALETTE["border_gold"], bg=PALETTE["panel_bg"]).pack(anchor="w")
            for name, item in self.game.catalog.items():
                buy_p = self.game.shop.get_consumable_buy_price(name, self.game.prosperity)
                sell_p = self.game.shop.get_consumable_sell_price(name, self.game.prosperity)
                owned = self.game.player.consumables.get(name, 0)
                stock = self.game.shop.stock.get(name, 0)
                row = tk.Frame(body, bg=PALETTE["panel_alt"], pady=3, padx=6)
                row.pack(fill="x", pady=2)
                tk.Label(
                    row,
                    text=f"{name} [{item.rarity}] (Stock:{stock} | Sac:{owned})",
                    font=("Consolas", 9),
                    fg=PALETTE["text_ivory"],
                    bg=PALETTE["panel_alt"],
                ).pack(side="left")
                tk.Button(
                    row,
                    text=f"Vendre +{sell_p}",
                    font=("Consolas", 8),
                    bg="#3f1d1d",
                    fg="#fca5a5",
                    command=lambda n=name: (self._append_log([self.game.shop.sell_consumable(n, self.game.player, self.game.prosperity)[1]]), refresh_shop(), self.update_display()),
                ).pack(side="right", padx=2)
                tk.Button(
                    row,
                    text=f"Acheter -{buy_p}",
                    font=("Consolas", 8),
                    bg="#1d3b2a",
                    fg="#86efac",
                    command=lambda n=name: (self._append_log([self.game.shop.buy_consumable(n, self.game.player, self.game.prosperity)[1]]), refresh_shop(), self.update_display()),
                ).pack(side="right", padx=2)

            tk.Label(body, text="Ressources (lots de 5) :", font=("Consolas", 10, "bold"), fg=PALETTE["border_gold"], bg=PALETTE["panel_bg"]).pack(anchor="w", pady=(8, 0))
            for r_name, res in self.game.resources.items():
                buy_5 = res.get_price(self.game.prosperity) * 5
                sell_5 = max(1, int(round(res.get_price(self.game.prosperity) * 0.8))) * 5
                row = tk.Frame(body, bg=PALETTE["panel_alt"], pady=3, padx=6)
                row.pack(fill="x", pady=2)
                tk.Label(
                    row,
                    text=f"{r_name} (Stock camp : {res.amount})",
                    font=("Consolas", 9),
                    fg=PALETTE["text_ivory"],
                    bg=PALETTE["panel_alt"],
                ).pack(side="left")
                tk.Button(
                    row,
                    text=f"Vendre 5 (+{sell_5})",
                    font=("Consolas", 8),
                    bg="#3f1d1d",
                    fg="#fca5a5",
                    command=lambda rn=r_name: (self._append_log([self.game.shop.sell_resource(rn, 5, self.game.resources, self.game.player, self.game.prosperity)[1]]), refresh_shop(), self.update_display()),
                ).pack(side="right", padx=2)
                tk.Button(
                    row,
                    text=f"Acheter 5 (-{buy_5})",
                    font=("Consolas", 8),
                    bg="#1d3b2a",
                    fg="#86efac",
                    command=lambda rn=r_name: (self._append_log([self.game.shop.buy_resource(rn, 5, self.game.resources, self.game.player, self.game.prosperity)[1]]), refresh_shop(), self.update_display()),
                ).pack(side="right", padx=2)

            if self.game.player.relics:
                tk.Label(body, text="Reliques majeures :", font=("Consolas", 10, "bold"), fg=PALETTE["border_gold"], bg=PALETTE["panel_bg"]).pack(anchor="w", pady=(8, 0))
                for rel_name, (rarity, base_v) in list(self.game.player.relics.items()):
                    sp = self.game.shop.get_relic_sell_price(base_v, rarity, self.game.prosperity)
                    row = tk.Frame(body, bg=PALETTE["panel_alt"], pady=3, padx=6)
                    row.pack(fill="x", pady=2)
                    tk.Label(row, text=f"{rel_name} [{rarity}]", font=("Consolas", 9), fg=PALETTE["arcane_cyan"], bg=PALETTE["panel_alt"]).pack(side="left")
                    tk.Button(
                        row,
                        text=f"Vendre +{sp}",
                        font=("Consolas", 8),
                        bg="#3f1d1d",
                        fg="#fca5a5",
                        command=lambda rn=rel_name: (self._append_log([self.game.shop.sell_relic(rn, self.game.player, self.game.prosperity)[1]]), refresh_shop(), self.update_display()),
                    ).pack(side="right")

        tk.Label(win, textvariable=header_var, font=("Consolas", 11, "bold"), fg=PALETTE["border_gold"], bg=PALETTE["panel_bg"], pady=8).pack(padx=14)
        body = tk.Frame(win, bg=PALETTE["panel_bg"], padx=14, pady=6)
        body.pack(fill="both", expand=True)
        refresh_shop()
        self.root.wait_window(win)

    def _show_end_modal(self, title: str, message: str, victory: bool) -> None:
        if self.root is None:
            return
        self.game.set_time_speed(0)
        self.btn_next_day.configure(state="disabled")
        win = tk.Toplevel(self.root)
        win.title(title)
        win.configure(bg=PALETTE["panel_bg"])
        win.grab_set()
        tk.Label(
            win,
            text=title,
            font=("Consolas", 14, "bold"),
            fg="#22c55e" if victory else "#ef4444",
            bg=PALETTE["panel_bg"],
            pady=12,
        ).pack(padx=24)
        tk.Label(win, text=message, font=("Consolas", 10), fg=PALETTE["text_ivory"], bg=PALETTE["panel_bg"], justify="center").pack(padx=24, pady=8)
        tk.Button(win, text="Quitter le jeu", font=("Consolas", 10, "bold"), command=self.root.destroy).pack(pady=14)

    def print_daily_summary(self) -> None:
        g = self.game
        print("\n" + "=" * 72)
        print(f"JOUR {g.day}/{g.days} | Temp: {g.temperature}°C | Chauffage: {g.heating_level}/{g.max_heating_level}")
        print(f"Espoir: {g.espoir}% | Mécontentement: {g.malcontentment}% | Crédits: {g.player.money}")
        print("Stocks:", " | ".join(f"{r.name}: {r.amount}" for r in g.resources.values()))
        print("=" * 72)
        self.update_display()

    def update_display(self) -> None:
        if self.root is None:
            return
        g = self.game
        self.lbl_day.configure(text=f"JOUR {g.day}/{g.days}")
        self.lbl_temp.configure(text=f"TEMP: {g.temperature}°C")
        heat_cols = [PALETTE["heat_0"], PALETTE["heat_1"], PALETTE["heat_2"], PALETTE["heat_3"]]
        self.lbl_heat.configure(text=f"CŒUR: {g.heating_level}/3", fg=heat_cols[g.heating_level])

        arr_pct = int(round(g.get_arrival_chance() * 100))
        self.lbl_arrival.configure(text=f"ARRIVÉE: {arr_pct}%")

        for sp_val, btn in self.speed_buttons.items():
            if sp_val == g.time_speed:
                btn.configure(bg=PALETTE["time_amber"], fg="#090c12")
            else:
                btn.configure(bg=PALETTE["btn_bg"], fg=PALETTE["text_ivory"])

        self._update_time_bar()

        res_txt = "  ".join(f"{r.name}:{r.amount}" for r in g.resources.values()) + f"  |  Or:{g.player.money}"
        self.lbl_resources.configure(text=res_txt)

        for lvl, btn in enumerate(self.heat_buttons):
            if lvl == g.heating_level:
                btn.configure(bg=heat_cols[lvl], fg="#090c12")
            else:
                btn.configure(bg=PALETTE["btn_bg"], fg=PALETTE["text_ivory"])

        self.lbl_hope.configure(text=f"ESPOIR : {g.espoir}% (Défaite à 0%)")
        self.hope_canvas.delete("all")
        hw = max(120, self.hope_canvas.winfo_width())
        self.hope_canvas.create_rectangle(0, 0, int(hw * (g.espoir / 100.0)), 18, fill=PALETTE["hope_blue"], outline="")

        self.lbl_disc.configure(text=f"MÉCONTENTEMENT : {g.malcontentment}% (Défaite à 100%)")
        self.disc_canvas.delete("all")
        dw = max(120, self.disc_canvas.winfo_width())
        self.disc_canvas.create_rectangle(0, 0, int(dw * (g.malcontentment / 100.0)), 18, fill=PALETTE["discontent_red"], outline="")

    def run_gui(self) -> None:
        if self.root is not None:
            self._append_log(["Le Cœur Arcanique s'éveille. Utilisez PAUSE / 1x / 3x pour contrôler le temps."])
            self.root.mainloop()