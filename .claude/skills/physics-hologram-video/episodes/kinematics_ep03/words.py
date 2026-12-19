import json,sys
c,a,b=sys.argv[1],float(sys.argv[2]),float(sys.argv[3])
d=json.load(open(f'/tmp/claude-0/-home-user-AI-Video-Editor/3aea553a-f241-5f32-b6a7-8789b01ce93d/scratchpad/ep03/tr/{c}.json'))
out=[]
for s in d['segments']:
    for w in s['words']:
        if a<=w['s']<=b: out.append(f"{w['s']:.2f}{w['w']}")
print(' '.join(out))
