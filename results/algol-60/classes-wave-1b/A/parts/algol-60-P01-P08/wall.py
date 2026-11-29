import json,sys
p='./'+sys.argv[1]
d=json.load(open(p))
for st in d['stages']:
    for a in st['attempts']:
        print(st['stage'],a['attempt'],a.get('limit_s'),a.get('wall_time_s'),a.get('exit'),a.get('max_rss_kb'))
