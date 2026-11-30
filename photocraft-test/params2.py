import json
d=json.load(open("commands.json",encoding="utf-8"))
m={x['id']:x for x in d}
for i in ['select.colorRange','select.magicWand','edit.clear','select.refineEdge','select.modify.expand','layer.matting.defringe','select.deselect']:
    x=m.get(i)
    print('---',i, '|', x.get('label') if x else 'MISSING')
    if x: print('   ', x.get('params'))
