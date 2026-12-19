from .models import Actor, Faction, Node, Region, World

def demo_world(seed=42):
    return World(seed=seed,
      regions={'r1': Region('r1', 'Ashvale', controller='free'),
               'r2': Region('r2', 'Marshreach', controller='raiders')},
      nodes={'n1': Node('n1', 'r1', 'Crossroads', ['n2']),
             'n2': Node('n2', 'r2', 'Ferry', ['n1'])},
      factions={'free': Faction('free', 'Free Cities'), 'raiders': Faction('raiders', 'Raiders')},
      actors={'guard': Actor('guard', 'Guard', 'free', 'n1', 'patrol', inventory=5),
              'trader': Actor('trader', 'Trader', 'free', 'n1', 'caravan', inventory=10),
              'bandit': Actor('bandit', 'Bandit', 'raiders', 'n1', 'civilian')})
