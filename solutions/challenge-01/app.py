import re

CATALOGUE = [('bicycle','BIK'), ('chemistry set','CHM'), ('kite','KIT'), ('puppy','PUP')]
SCORES = {'Ada':92, 'Bo':50, 'Cy':31}

def extract_wishes(ctx, letter):
    text = letter['text'].casefold()
    return dict(child=letter['child'], letterId=letter['letterId'],
                wishes=[code for key,code in CATALOGUE if key in text])

def check_nice_list(ctx, data):
    if data['child'] not in SCORES:
        raise ValueError('Unknown child')
    return dict(data, niceScore=SCORES[data['child']])

def assign_gift(ctx, data):
    match = re.fullmatch(r'L-([0-9]+)',data['letterId'])
    if not match:
        raise ValueError('Invalid letter ID')
    prefix = 'COAL'
    if data['niceScore'] >= 70:
        if not data['wishes']:
            raise ValueError('No matching wish')
        prefix = 'GIFT-' + data['wishes'][0]
    return dict(data, giftCode=prefix+'-'+match[1])

def letter_pipeline(ctx, letter):
    wishes = yield ctx.call_activity(extract_wishes,input=letter)
    scored = yield ctx.call_activity(check_nice_list,input=wishes)
    return (yield ctx.call_activity(assign_gift,input=scored))

workflows = [letter_pipeline]
activities = [extract_wishes,check_nice_list,assign_gift]
