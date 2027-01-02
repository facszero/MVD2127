OS_=[(f['properties'].get('name') or '',f['properties'],p) for f in capa('edificios_osm') for p in polis(f['geometry'])]
# ---------- lo que se dibuja aparte no pasa por las fachadas comunes
FUERA=unary_union([p for a,b,p in OS_ if b.get('attraction') or b.get('tourism')=='attraction' or any(k in a for k in('Castillo del','Faro de Punta Carr','Teatro de Verano','Pabellón de la','Edificio MERCOSUR','Parlamento del','Casino Parque','Museo Nacional','Lisa'))]+[Polygon([(128.,-954.5),(141.,-958.),(143.,-970.),(186.,-970.),(188.,-924.),(172.,-920.),(128.,-924.)]),Point(-145,-748).buffer(9),Point(-126,-607).buffer(9),Point(-128,-668).buffer(7)])
FUERA_G={g for g,p_,su,sm,cu,det in AL if FUERA.contains(cu[0][0].representative_point()) or cu[0][0].intersection(FUERA).area>.6*cu[0][0].area}
