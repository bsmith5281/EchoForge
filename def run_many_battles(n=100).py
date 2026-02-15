def run_many_battles(n=100):
    wins1 = 0
    wins2 = 0
    for i in range(n):
        # Legion 1: Tankor, DPSor, Breaker
        unit1 = EchoUnit("Tankor", 155, 13, 4, "shield")
        unit2 = EchoUnit("DPSor", 78, 49, 11, "fire")
        unit3 = EchoUnit("Breaker1", 120, 18, 12, "stun")
        legion_a = Legion([unit1, unit2, unit3])

        # Legion 2: Swarmie, Healer, Breaker
        unit4 = EchoUnit("Swarmie", 130, 27, 15, "swarm")
        unit5 = EchoUnit("Healer", 160, 8, 7, "heal")
        unit6 = EchoUnit("Breaker2", 120, 18, 12, "stun")
        legion_b = Legion([unit4, unit5, unit6])

        winner, _ = resolve_combat(legion_a, legion_b)
        if winner == 1:
            wins1 += 1
        else:
            wins2 += 1

    print(f"Legion 1 wins: {wins1}, Legion 2 wins: {wins2}")
