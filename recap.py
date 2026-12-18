from .models import World

def recap(w: World, since: int=0):
    """Inclusive minute filter; narratives and cause-chain metadata."""
    if type(since) is not int or since < 0:
        raise ValueError('since must be a nonnegative minute')
    events = [e for e in w.chronicle if e.minute >= since]
    by_id = {e.id: e for e in w.chronicle}
    headlines = [{'id': e.id, 'minute': e.minute, 'type': e.kind, 'text': e.summary} for e in events]
    ledger = [{'event_id': e.id, 'changes': e.changes} for e in events if e.changes]
    causes = [{'event_id': e.id, 'cause_id': e.cause_id,
               'because': by_id[e.cause_id].summary if e.cause_id in by_id else None}
              for e in events if e.cause_id]
    return {'since': since, 'through': w.minute, 'headlines': headlines,
            'ledger': ledger, 'causes': causes,
            'summary': f'{len(events)} world events since minute {since}; '
                       f'{sum(e.kind == "battle" for e in events)} battles, '
                       f'{sum(e.kind == "theft" for e in events)} thefts, '
                       f'{sum(e.kind == "faction_response" for e in events)} faction responses.',
            'regions': [{'id': r.id, 'name': r.name, 'controller': r.controller,
                         'danger': r.danger, 'prosperity': r.prosperity}
                        for r in sorted(w.regions.values(), key=lambda x: x.id)]}
