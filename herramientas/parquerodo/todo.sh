cd /home/claude/w/rodo;export NUCLEO=/home/claude/mvd2127/herramientas/barrio
[ "$1" = s ] && python3 suelo.py | tail -1
python3 gen_rod.py 2>&1 | grep -v Warn | tail -${2:-3} && python3 pack_rod.py | tail -2
