var comp = app.project.items[1];
for (var j = 1; j <= comp.numLayers; j++) {
    var L = comp.layers[j];
    if (L.name === "BG") L.enabled = false;
}
app.project.save(new File("D:/<projects>/projects/puppet-dance/out/puppet2_nobg.ecproj"));
writeLn("bg off, layers=" + comp.numLayers);
"ok";
