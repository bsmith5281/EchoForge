import random
import json

class EchoUnit:
    def __init__(self, name, hp, atk, spd, special):
        self.name = name
        self.max_hp = hp
        self.hp = hp
        self.atk = atk
        self.spd = spd
        self.special = special  # e.g., 'fire', 'poison', None
        self.stunned = False    # <-- this line is required

    def is_alive(self):
        return self.hp > 0


class Legion:
    def __init__(self, units):
        self.units = units
        self.alive_units = [u for u in units if u.is_alive()]
    
    def get_alive_units(self):
        self.alive_units = [u for u in self.units if u.is_alive()]
        return self.alive_units


def apply_special(attacker, target, base_damage):
    """Modify damage or apply extra effects based on attacker.special."""
    damage = base_damage

    # Fire: small burn bonus vs non-fire units
    if attacker.special == "fire" and target.special != "fire":
        damage *= 1.2  # +20% damage

    # Shield: flat damage reduction when this unit is the target
    if target.special == "shield":
        damage *= 0.8  # -20% damage taken

    # Breaker: chance to stun the target for next turn
    if attacker.special == "stun":
        # moderate chance to apply stun
        import random
        if random.random() < 0.35:
            target.stunned = True

    return damage



def resolve_combat(legion1, legion2, turns=20):
    log = []
    for turn in range(turns):
        attackers1 = sorted(legion1.get_alive_units(), key=lambda u: u.spd, reverse=True)
        attackers2 = sorted(legion2.get_alive_units(), key=lambda u: u.spd, reverse=True)

                # Legion 1 attacks
        for att in attackers1:
            if not att.is_alive():
                continue
            if att.stunned:
                # Skip this turn, then clear stun
                att.stunned = False
                log.append(f"{att.name} is stunned and skips their turn!")
                continue

            if not legion2.get_alive_units():
                break
            target = random.choice(legion2.get_alive_units())
            base_damage = att.atk * random.uniform(0.8, 1.2)
            damage = apply_special(att, target, base_damage)
            target.hp -= damage
            log.append(f"{att.name} hits {target.name} for {damage:.1f} ({target.hp:.1f} HP left)")

            # Healer special: small self-heal when attacking
            if att.special == "heal" and att.is_alive():
                heal_amount = att.max_hp * 0.05
                att.hp = min(att.max_hp, att.hp + heal_amount)
                log.append(f"{att.name} heals self for {heal_amount:.1f} ({att.hp:.1f} HP now)")

            # Swarm special: chance to get a small extra hit
            if att.special == "swarm" and legion2.get_alive_units():
                if random.random() < 0.4:  # was 0.3
                    extra_target = random.choice(legion2.get_alive_units())
                    extra_damage = att.atk * 0.5
                    extra_damage = apply_special(att, extra_target, extra_damage)
                    extra_target.hp -= extra_damage
                    log.append(
                        f"{att.name}'s swarm strikes {extra_target.name} for {extra_damage:.1f} ({extra_target.hp:.1f} HP left)"
                    )

                # Legion 2 attacks (mirror)
        for att in attackers2:
            if not att.is_alive():
                continue
            if att.stunned:
                att.stunned = False
                log.append(f"{att.name} is stunned and skips their turn!")
                continue

            if not legion1.get_alive_units():
                break
            target = random.choice(legion1.get_alive_units())
            base_damage = att.atk * random.uniform(0.8, 1.2)
            damage = apply_special(att, target, base_damage)
            target.hp -= damage
            log.append(f"{att.name} hits {target.name} for {damage:.1f} ({target.hp:.1f} HP left)")

            if att.special == "heal" and att.is_alive():
                heal_amount = att.max_hp * 0.05
                att.hp = min(att.max_hp, att.hp + heal_amount)
                log.append(f"{att.name} heals self for {heal_amount:.1f} ({att.hp:.1f} HP now)")

            if att.special == "swarm" and legion1.get_alive_units():
                if random.random() < 0.6:  # mirror chance
                    extra_target = random.choice(legion1.get_alive_units())
                    extra_damage = att.atk * 0.5
                    extra_damage = apply_special(att, extra_target, extra_damage)
                    extra_target.hp -= extra_damage
                    log.append(
                        f"{att.name}'s swarm strikes {extra_target.name} for {extra_damage:.1f} ({extra_target.hp:.1f} HP left)"
                    )

        if not legion1.get_alive_units():
            log.append("Legion 2 wins!")
            return 2, log
        if not legion2.get_alive_units():
            log.append("Legion 1 wins!")
            return 1, log

    hp1 = sum(u.hp for u in legion1.get_alive_units())
    hp2 = sum(u.hp for u in legion2.get_alive_units())
    if hp1 > hp2:
        log.append("Legion 1 wins by remaining HP!")
        return 1, log
    else:
        log.append("Legion 2 wins by remaining HP!")
        return 2, log


def run_many_battles(n=1000):
    wins1 = 0
    wins2 = 0
    for i in range(n):
        # Legion 1
        unit1 = EchoUnit("Tankor", 145, 12, 4, "shield")   # middle HP/ATK
        unit2 = EchoUnit("DPSor", 74, 46, 11, "fire")
        legion_a = Legion([unit1, unit2])

        # Legion 2
        unit3 = EchoUnit("Swarmie", 140, 29, 15, "swarm")
        unit4 = EchoUnit("Healer", 170, 9, 7, "heal")
        legion_b = Legion([unit3, unit4])

        winner, _ = resolve_combat(legion_a, legion_b)
        if winner == 1:
            wins1 += 1
        else:
            wins2 += 1

    print(f"Legion 1 wins: {wins1}, Legion 2 wins: {wins2}")



def quick_battle_demo():
    # Uses your current default legions
    unit1 = EchoUnit("Tankor", 155, 13, 4, "shield")
    unit2 = EchoUnit("DPSor", 78, 49, 11, "fire")
    legion_a = Legion([unit1, unit2])

    unit3 = EchoUnit("Swarmie", 130, 27, 15, "swarm")
    unit4 = EchoUnit("Healer", 160, 8, 7, "heal")
    legion_b = Legion([unit3, unit4])

    winner, log = resolve_combat(legion_a, legion_b)
    print("\n--- Quick Battle Result ---")
    print(f"Winner: Legion {winner}")
    print("Last 15 log lines:")
    for line in log[-15:]:
        print(" ", line)


def menu_run_many():
    try:
        n = int(input("How many battles to run? (e.g., 100): ").strip())
    except ValueError:
        print("Invalid number, defaulting to 100.")
        n = 100
    run_many_battles(n)


def main_menu():
    while True:
        print("\n=== EchoForge Battle Simulator ===")
        print("1) Quick battle demo (default legions)")
        print("2) Run many battles (default legions)")
        print("3) Exit")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            quick_battle_demo()
        elif choice == "2":
            menu_run_many()
        elif choice == "3":
            print("Goodbye.")
            break
        else:
            print("Invalid choice, try again.")


if __name__ == "__main__":
    main_menu()

