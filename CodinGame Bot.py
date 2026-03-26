import sys
import math

'''
STRATEGY: 
Bombing: Put bombs the highest-production enemy factory in earlier stage
Defense: Protect my factory from enemy cyborgs
Increase attack ability
Group Attack: maximize my attack ability to defeat enemy factories 
'''

MAX_BOMBS = 2
bombs_left = MAX_BOMBS
bomb_targets = set()

factory_count = int(input())
link_count = int(input())
distances = [[0] * factory_count for _ in range(factory_count)]

for _ in range(link_count):
    f1, f2, dist = map(int, input().split())
    distances[f1][f2] = dist
    distances[f2][f1] = dist

def estimate_incoming_threats(factory_id, troops):
    return sum(t['cyborgs'] for t in troops if t['target'] == factory_id and t['owner'] != 1)

def find_priority_targets(factories):
    # Return list of high-value enemy or neutral factories sorted by desirability
    targets = []
    for fid, f in factories.items():
        if f['owner'] != 1:
            score = f['production'] * 10 - f['cyborgs']
            targets.append((score, fid))
    targets.sort(reverse=True)
    return [fid for _, fid in targets]

while True:
    entity_count = int(input())
    factories = {}
    troops = []
    enemy_factories = []

    for _ in range(entity_count):
        parts = input().split()
        entity_id = int(parts[0])
        entity_type = parts[1]
        arg1 = int(parts[2])
        arg2 = int(parts[3])
        arg3 = int(parts[4])
        arg4 = int(parts[5])
        arg5 = int(parts[6])

        if entity_type == "FACTORY":
            factories[entity_id] = {
                'owner': arg1,
                'cyborgs': arg2,
                'production': arg3
            }
            if arg1 == -1 or arg1 == 2:
                enemy_factories.append((arg3, entity_id))
        elif entity_type == "TROOP":
            troops.append({
                'owner': arg1,
                'source': arg2,
                'target': arg3,
                'cyborgs': arg4,
                'eta': arg5
            })

    actions = []
    messages = []

    # 1. Bomb top production enemy factory early
    if bombs_left > 0 and enemy_factories:
        enemy_factories.sort(reverse=True)
        target_id = enemy_factories[0][1]
        my_factories = [fid for fid, f in factories.items() if f['owner'] == 1]
        if my_factories:
            closest = min(my_factories, key=lambda x: distances[x][target_id])
            if target_id not in bomb_targets:
                actions.append(f"BOMB {closest} {target_id}")
                messages.append(f"Bomb {target_id}")
                bombs_left -= 1
                bomb_targets.add(target_id)

    # 2. INCREASE ATTACK ABILITY
    for my_id, my_factory in factories.items():
        if my_factory['owner'] != 1:
            continue
        my_cyborgs = my_factory['cyborgs']
        prod = my_factory['production']
        incoming = estimate_incoming_threats(my_id, troops)

        # Safe to upgrade production
        if prod < 3 and my_cyborgs >= 15 and incoming == 0:
            actions.append(f"INC {my_id}")
            factories[my_id]['cyborgs'] -= 10  # Reserve for upgrade
            messages.append(f"INC {my_id}")

    # 3. DEFENSE — Reinforce under-attack factories
    for my_id, my_factory in factories.items():
        if my_factory['owner'] != 1:
            continue
        my_cyborgs = my_factory['cyborgs']
        incoming = estimate_incoming_threats(my_id, troops)
        if incoming > my_cyborgs:
            allies = [fid for fid, f in factories.items() if f['owner'] == 1 and fid != my_id]
            for fid in sorted(allies, key=lambda fid: distances[fid][my_id]):
                available = factories[fid]['cyborgs'] - 10
                if available > 0:
                    send = min(available, incoming - my_cyborgs + 5)
                    actions.append(f"MOVE {fid} {my_id} {send}")
                    factories[fid]['cyborgs'] -= send
                    factories[my_id]['cyborgs'] += send
                    messages.append(f"Reinforce {my_id} from {fid}")
                    if factories[my_id]['cyborgs'] >= incoming:
                        break

    # 4. GROUP ATTACK
    targets = find_priority_targets(factories)
    my_factories = [fid for fid, f in factories.items() if f['owner'] == 1]

    for target_id in targets:
        target = factories[target_id]
        required_force = target['cyborgs'] + 5  # buffer for production growth
        contributors = []
        total_available = 0

        # Collect donors sorted by distance
        for fid in sorted(my_factories, key=lambda fid: distances[fid][target_id]):
            available = factories[fid]['cyborgs'] - 10
            if available > 0:
                contributors.append((fid, available))
                total_available += available
            if total_available >= required_force:
                break

        # Execute group attack if enough cyborgs
        if total_available >= required_force:
            for fid, available in contributors:
                send = min(available, required_force)
                actions.append(f"MOVE {fid} {target_id} {send}")
                factories[fid]['cyborgs'] -= send
                required_force -= send
                messages.append(f"GroupAtk {target_id} from {fid} ({send})")
            break  # Only attack one target per turn

    if not actions:
        actions.append("WAIT")
        messages.append("WAIT")

    print(";".join(actions) + f";MSG {'Joseph Kang | '.join(messages)}")


