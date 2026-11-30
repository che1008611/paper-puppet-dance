var comp = app.project.items[1];
for (var i = 1; i <= comp.numLayers; i++) {
    var L = comp.layer(i);
    if (L.name == "BG") L.enabled = false;
}
app.project.save(new File("D:/<projects>/projects/puppet-dance/out/puppet3_nobg.ecproj"));
"nobg ok";
