"""Point d'entrée exécutable du jeu de gestion Void Punk."""

from __future__ import annotations
import random
from module.gameplay import LAWS_POOL, TASKS, Game
from src.display import Display


def ask_int(prompt: str, min_val: int, max_val: int) -> int:
    """Demande un entier compris entre min_val et max_val de façon sécurisée."""
    while True:
        try:
            raw = input(prompt).strip()
            value = int(raw)
            if min_val <= value <= max_val:
                return value
            print(f"Veuillez entrer un nombre entre {min_val} et {max_val}.")
        except ValueError:
            print("Saisie invalide : veuillez entrer un entier.")
        except (EOFError, KeyboardInterrupt):
            print("\nInterruption détectée, valeur par défaut sélectionnée.")
            return min_val


def run_cli_fallback(game: Game, display: Display) -> None:
    """Boucle console de secours si aucun environnement graphique n'est disponible."""
    while game.day <= game.days:
        game.logs.clear()
        display.print_daily_summary()
        if game.day % 3 == 0:
            available = [l for l in LAWS_POOL if l not in game.active_laws]
            if available:
                proposals = random.sample(available, k=min(2, len(available)))
                for idx, law in enumerate(proposals, start=1):
                    print(f"{idx}. {law.title} — {law.description}")
                c = ask_int("Loi (0 aucune) : ", 0, len(proposals))
                if c > 0:
                    game.apply_law(proposals[c - 1])

        ev_type, options = game.handle_event(choice=None)
        print(f"Événement {ev_type} :")
        for idx, opt in enumerate(options, start=1):
            print(f"  {idx}. {opt}")
        game.handle_event(choice=ask_int("Choix : ", 1, len(options)))

        for i, u in enumerate(game.units):
            print(f"{i + 1}. {u.name} ({u.role}) -> tâches : {', '.join(f'{t_i+1}:{t}' for t_i, t in enumerate(TASKS))}")
            t_idx = ask_int(f"Tâche pour {u.name} (1-{len(TASKS)}) : ", 1, len(TASKS))
            game.assign_task(i, TASKS[t_idx - 1])

        lvl = ask_int("Niveau de chauffage (0-3) : ", 0, 3)
        game.set_heating_level(lvl)
        game.process_tasks()
        game.apply_heating_and_survival()
        over, reason = game.is_game_over()
        if over:
            print(reason)
            return
        game.advance_day_end()
    print("Victoire !")


def run_game(days: int = 15, enable_gui: bool = True) -> None:
    game = Game(days=days)
    display = Display(game, enable_gui=enable_gui)
    game.display = display
    if display.root is not None:
        display.run_gui()
    else:
        run_cli_fallback(game, display)


if __name__ == "__main__":
    run_game(days=15, enable_gui=True)