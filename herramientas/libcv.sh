# lib.sh prefijo ancho alto tactil calidad paso...   (abre manejo libre)
p=$1;w=$2;h=$3;t=$4;c=$5;shift 5
python3 play.py chk/$p $w $h $t "const s=\$('oC');s.value='$c';s.dispatchEvent(new Event('change'));M.sel.modo='libre';M.sel.desde='cv';M.sel.veh=2;M.sel.clase=1;M.correr();for(let i=0;i<1800&&M.estado()!='carrera';i++)await new Promise(r=>setTimeout(r,100));await W(2);for(let i=0;i<30;i++)await new Promise(r=>setTimeout(r,300));return [M.estado(),R().x,R().z]" "$@"
