import json
d=json.load(open("commands.json",encoding="utf-8"))
ids=['select.subject','layer.removeBackground','file.export.layersToFiles','layer.quickExportAsPng','file.export.quickExport','layer.exportAs','layer.new.layerFromBackground','layer.matting.colorDecontaminate']
m={x['id']:x for x in d}
for i in ids:
    x=m.get(i)
    if not x:
        print('---',i,'MISSING'); continue
    print('---',i)
    print('  label=',x.get('label'),' menu=',x.get('menu'),' needsDocument=',x.get('needsDocument'),' enabled=',x.get('enabled'),' disabledReason=',x.get('disabledReason'))
    print('  params=',x.get('params'))
