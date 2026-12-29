# vis.sh prefijo ancho alto calidad f1 f2 ...  (fracciones de vuelta)
p=$1;w=$2;h=$3;c=$4;shift 4;a=();for f in "$@";do a+=("await IR($f)");done
python3 play.py chk/$p $w $h 0 "const s=\$('oC');s.value='$c';s.dispatchEvent(new Event('change'));M.sel.circ=1;M.sel.veh=2;M.correr();for(let i=0;i<900&&M.estado()!='carrera';i++)await new Promise(r=>setTimeout(r,100));await W(3);const n=M.rn.info;return [M.estado(),n.memory.geometries]" "${a[@]}" "const n=M.rn.info;n.autoReset=false;n.reset();await W(1);return [n.render.calls,n.render.triangles]"
