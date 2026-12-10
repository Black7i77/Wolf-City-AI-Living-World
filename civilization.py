"""Wolf City v0.6: deterministic, demand-driven construction policy.
Uses v0.5's existing world kinds, block IDs, clock and persistence.
"""
from collections import Counter
import random

STYLES = {
    'house': ('Coastal residential', 'Garden residential', 'Urban residential'),
    'shop': ('Waterfront retail', 'Neighbourhood market', 'Modern retail'),
    'office': ('Modern business', 'Civic business', 'Glass district'),
    'tower': ('Skyline modern', 'Harbour high-rise', 'Urban landmark'),
    'park': ('Garden plaza', 'Green corridor', 'Neighbourhood park'),
    'church': ('Community heritage', 'Coastal heritage'),
}

def demand(world):
    counts = Counter(b['kind'] for b in world.blocks)
    n = max(1, len(world.people))
    return {
        'house': (n - 4 * counts['house']) / n,
        'shop': (n - 14 * counts['shop']) / n,
        'office': (n - 14 * (counts['office'] + counts['tower'])) / n,
        'park': (n - 18 * counts['park']) / n,
    }

def begin_build(world, at, build_seconds=60):
    grid = world.grid()
    frontier = sorted({(x+dx, y+dy) for x,y in grid
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))
        if x+dx <= 3 and (x+dx,y+dy) not in grid})
    if not frontier:
        return
    rng = random.Random(f'wolf-v06:{world.steps}:{len(grid)}:{int(at)}')
    pressure = demand(world)
    # Avoid treating negative pressure as a construction ban. A mixed city can
    # still diversify even after its main service needs are met.
    scores = {k: max(-.3, v) + rng.uniform(0,.28) for k,v in pressure.items()}
    kind = max(scores, key=scores.get)
    if kind == 'office' and len(world.people) >= 180 and rng.random() < .38:
        kind = 'tower'
    preferred = {'house':('park','house'), 'shop':('house','office'),
                 'office':('shop','office','tower'), 'tower':('office','tower'),
                 'park':('house','tower')}[kind]
    def site(p):
        x,y = p
        neighbors = [world.blocks[grid[q]]['kind'] for q in
            ((x-1,y),(x+1,y),(x,y-1),(x,y+1)) if q in grid]
        return (len(neighbors)*.30 + sum(k in preferred for k in neighbors)*.45
                - .09*max(abs(x+1),abs(y-2)) + rng.uniform(0,.65))
    x,y = max(frontier, key=site)
    style = rng.choice(STYLES[kind])
    need = 'office' if kind == 'tower' else kind
    label = {'house':'housing','shop':'retail','office':'employment','park':'green space'}[need]
    reason = f'{label.capitalize()} demand {max(0,pressure[need])*100:.0f}%' if pressure[need]>0 else f'Diversify {label}'
    world.add_block(x,y,kind,ready=at+build_seconds)
    block = world.blocks[-1]
    block['architecture'] = style
    block['decision'] = reason
    block['planned_at'] = at
    world.log(f'AI plan: {kind} ({x}, {y}) — {reason}.')
