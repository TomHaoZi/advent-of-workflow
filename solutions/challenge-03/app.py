from datetime import timedelta
from dapr.ext.workflow import when_any

def score_conduct(ctx,deeds):
    return sum(item['points'] for item in deeds)

def review(ctx,data):
    score = yield ctx.call_activity(score_conduct,input=data['deeds'])
    band = 'nice' if score>60 else 'naughty' if score<40 else 'grey'
    verdict, source = band, 'automatic'
    if band=='grey':
        vote = ctx.wait_for_external_event('verdict')
        timer = ctx.create_timer(timedelta(seconds=10))
        winner = yield when_any([vote,timer])
        if winner == vote:
            verdict,source = vote.get_result()['verdict'],'operator'
            if verdict not in ('nice','naughty'): raise ValueError('Invalid verdict')
        else:
            verdict,source = 'nice','timeout'
    return dict(score=score,band=band,verdict=verdict,decidedBy=source,
                giftBudget=100 if verdict=='nice' else 0)

activities=[score_conduct]
workflows=[review]
