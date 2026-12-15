from comun import Cuaderno, ayuda_colab, interactivo, bash, guardar


def solucion_bash(nb, orden: str) -> None:
    """Solución plegada que corre una orden de bash (sin la interpolación de $ y {} que hace IPython con !)."""
    nb.solucion("import subprocess\n\norden = r\'\'\'\n" + orden.strip() + "\n\'\'\'\n"
                "print(subprocess.run(orden, shell=True, executable=\"/bin/bash\", capture_output=True, text=True).stdout)")

nb = Cuaderno("fundamentos/01-linux-linea-comandos.ipynb", "Linux y línea de comandos")

nb.md(r"""
:::{important} Objetivos de aprendizaje
Al terminar este cuaderno podrá:

- moverse por el sistema de archivos con `pwd`, `ls` y `cd`, y distinguir rutas absolutas y relativas;
- crear, copiar, mover y borrar archivos y carpetas desde la terminal;
- descargar datos con `curl` y explorarlos con `head`, `wc`, `grep`, `cut`, `sort` y `uniq`;
- encadenar comandos con tuberías (`|`) y guardar resultados con redirecciones (`>` y `>>`);
- escribir un script de bash con variables, bucles y argumentos, y hacerlo ejecutable.
:::

La **línea de comandos** es la forma de dar órdenes al computador escribiendo texto en lugar de hacer clic. Parece un retroceso, pero es la herramienta diaria de quien trabaja con datos por cuatro razones:

1. **Los servidores no tienen ventanas.** Google Colab, los clústeres de cómputo y las máquinas en la nube corren Linux y se manejan con comandos.
2. **Se automatiza.** Lo que se escribe una vez se puede repetir mil veces en un script.
3. **Es reproducible.** Un comando documenta exactamente qué se hizo; un clic no deja rastro.
4. **Es rápida con archivos grandes.** `grep` o `sort` procesan millones de líneas sin cargarlas en la memoria.

Tres palabras que se confunden: la **terminal** es la ventana; el **shell** es el programa que interpreta lo que usted escribe (aquí, **bash**; en macOS suele ser zsh, casi igual); y **Linux** es el sistema operativo. En Windows se obtiene lo mismo con [WSL](https://learn.microsoft.com/es-es/windows/wsl/install).

**En este cuaderno.** Colab corre sobre Linux (Ubuntu). Una celda que empieza con `%%bash` se ejecuta completa en bash, y una línea que empieza con `!` ejecuta un solo comando.
""")

ayuda_colab(nb)

nb.md(r"""
## 1. Practique sin miedo

Antes de tocar archivos reales, use esta terminal de juguete. Tiene un proyecto con una carpeta de datos y un script. Pulse los ejemplos en orden o escriba sus propios comandos; el árbol de la izquierda muestra dónde está usted (resaltado) y lo que va creando.
""")

interactivo(nb, "terminal")

nb.md(r"""
## 2. Orientarse: dónde estoy y qué hay aquí

Todo comando tiene la forma `comando -opciones argumentos`. Por ejemplo, en `ls -a datos`, `ls` es el comando (*list*), `-a` una opción (mostrar también los archivos ocultos) y `datos` el argumento (qué carpeta listar).

| Comando | Qué hace |
| --- | --- |
| `pwd` | muestra la carpeta actual (*print working directory*) |
| `ls` | lista el contenido; `ls -a` incluye ocultos, `ls -lh` da tamaños legibles |
| `cd carpeta` | entra a una carpeta; `cd ..` sube un nivel; `cd ~` va a la carpeta personal |
| `man ls` o `ls --help` | muestra la ayuda de un comando |

Una **ruta absoluta** empieza en la raíz `/` y vale desde cualquier lugar: `/tmp/taller-linux/datos`. Una **ruta relativa** parte de la carpeta actual: `datos/emergencias.csv`. Dos atajos: `.` es la carpeta actual y `..` la de arriba.

Trabajaremos en `/tmp/taller-linux`, una carpeta temporal. El comando mágico `%cd` de Jupyter cambia la carpeta de todo el cuaderno, para que las celdas siguientes partan de ahí.
""")

nb.code(r"""
%mkdir -p /tmp/taller-linux
%cd /tmp/taller-linux
""")

bash(nb, r"""
pwd
ls -a
""")

nb.md(r"""
## 3. Crear, copiar, mover y borrar

| Comando | Qué hace |
| --- | --- |
| `mkdir -p a/b/c` | crea carpetas (con `-p`, también las intermedias, sin error si existen) |
| `touch archivo` | crea un archivo vacío (o actualiza su fecha) |
| `cp origen destino` | copia; `cp -r` copia carpetas |
| `mv origen destino` | mueve o renombra |
| `rm archivo` | borra; `rm -r carpeta` borra una carpeta y su contenido |

:::{warning} `rm` no tiene papelera
Lo que se borra con `rm` no se puede recuperar. Antes de un `rm -r`, revise con `ls` qué va a borrar, y nunca escriba `rm -rf` con una ruta que no entienda.
:::

Los **comodines** (*wildcards*) abrevian nombres: `*` reemplaza cualquier texto y `?` un solo carácter. `*.csv` son todos los CSV de la carpeta.
""")

bash(nb, r"""
mkdir -p proyecto/datos proyecto/resultados proyecto/scripts
touch proyecto/README.md proyecto/scripts/notas.txt
cp proyecto/README.md proyecto/LEEME.md
mv proyecto/scripts/notas.txt proyecto/scripts/pendientes.txt
rm proyecto/LEEME.md
ls -R proyecto
""")

nb.md(r"""
## 4. Descargar datos con `curl`

`curl` hace peticiones a una dirección web y, con `-o`, guarda la respuesta en un archivo. La API de datos.gov.co entrega CSV si la dirección termina en `.csv`. Pedimos cinco columnas de las emergencias reportadas a la UNGRD en 2025 (`$select`) y un límite alto (`$limit`), porque sin él la API devuelve solo 1 000 filas. La opción `-s` silencia la barra de progreso.

El `\` al final de una línea indica que el comando sigue en la siguiente, y las comillas simples evitan que bash interprete el `$` de `$select` como una variable.
""")

bash(nb, r"""
curl -s 'https://www.datos.gov.co/resource/2343-nuqp.csv?$select=fecha,departamento,municipio,evento,personas&$limit=10000' \
     -o proyecto/datos/emergencias_2025.csv
du -h proyecto/datos/emergencias_2025.csv    # tamaño en disco
""")

nb.md(r"""
## 5. Mirar archivos sin abrirlos

Un archivo de datos puede pesar gigabytes. Estos comandos lo leen por partes:

| Comando | Qué hace |
| --- | --- |
| `head -n 5 archivo` | las primeras 5 líneas |
| `tail -n 5 archivo` | las últimas 5; `tail -n +2` desde la línea 2 (salta el encabezado) |
| `wc -l archivo` | cuenta líneas (`-w` palabras, `-c` bytes) |
| `cat archivo` | muestra todo (solo para archivos pequeños) |
| `less archivo` | lo recorre página por página (`q` para salir; no sirve en Colab) |
""")

bash(nb, r"""
cd proyecto/datos
head -n 4 emergencias_2025.csv
echo "..."
tail -n 2 emergencias_2025.csv
wc -l emergencias_2025.csv
""")

nb.md(r"""
El archivo tiene 6 507 líneas: un encabezado y 6 506 registros. Cada campo viene entre comillas, un detalle que importa en la sección siguiente.

## 6. Filtrar, cortar, ordenar y contar: las tuberías

La idea más poderosa de la terminal es la **tubería** (`|`): la salida de un comando entra como datos al siguiente. Cada comando hace una sola cosa bien, y se combinan como piezas:

| Comando | Qué hace |
| --- | --- |
| `grep patrón` | deja las líneas que contienen el patrón (`-c` cuenta, `-i` ignora mayúsculas, `-v` invierte) |
| `cut -d, -f4` | corta la columna 4 usando la coma como separador |
| `tr -d '"'` | borra un carácter (aquí, las comillas) |
| `sort` | ordena líneas (`-n` numérico, `-r` al revés) |
| `uniq -c` | junta líneas repetidas **consecutivas** y las cuenta (por eso va después de `sort`) |

¿Cuántos reportes hay de cada tipo de evento? Se lee de izquierda a derecha: saltar el encabezado, quitar comillas, quedarse con la columna 4, ordenar, contar repetidos y ordenar por el conteo.
""")

bash(nb, r"""
cd proyecto/datos
tail -n +2 emergencias_2025.csv | tr -d '"' | cut -d, -f4 | sort | uniq -c | sort -nr | head -n 6
""")

bash(nb, r"""
cd proyecto/datos
# ¿Cuántos reportes de Córdoba? ¿Y cuántas inundaciones en Córdoba?
grep -c '"CORDOBA"' emergencias_2025.csv
grep '"CORDOBA"' emergencias_2025.csv | grep -c 'INUNDACION'
""")

nb.md(r"""
### Una trampa: comas dentro de los campos

`cut -d,` supone que cada coma separa columnas. Pero un CSV puede tener comas *dentro* de un campo entre comillas, como `"BOGOTA, D.C."`. Contemos cuántos campos tiene cada línea con `awk`, un pequeño lenguaje para procesar columnas (`-F,` fija el separador y `NF` es el número de campos):
""")

bash(nb, r"""
cd proyecto/datos
awk -F, '{print NF}' emergencias_2025.csv | sort | uniq -c
awk -F, 'NF == 6' emergencias_2025.csv | head -n 2
""")

nb.md(r"""
En 22 líneas la coma de «BOGOTA, D.C.» crea una columna de más, y `cut -f4` toma el municipio partido en lugar del evento. Como aquí todos los campos van entre comillas, se puede usar como separador la secuencia `","`, que nunca aparece dentro de un valor. `awk` también suma: la siguiente orden calcula las personas afectadas por departamento.
""")

bash(nb, r"""
cd proyecto/datos
tail -n +2 emergencias_2025.csv | awk -F'","' '{personas[$2] += $5} END {for (d in personas) print personas[d], d}' \
    | sort -nr | head -n 5
""")

nb.md(r"""
La terminal sirve para mirar y contar rápido. Para un análisis con CSV complejos, conviene pasar a pandas o a SQL (cuaderno 04), que entienden las comillas del formato.

## 7. Redirecciones: guardar resultados

| Símbolo | Qué hace |
| --- | --- |
| `comando > archivo` | escribe la salida en un archivo (lo **reemplaza** si existe) |
| `comando >> archivo` | agrega al final del archivo |
| `comando 2> errores.txt` | guarda los mensajes de error, que van por un canal aparte |
| `comando < archivo` | usa el archivo como entrada |
""")

bash(nb, r"""
cd proyecto
head -n 1 datos/emergencias_2025.csv > resultados/cordoba.csv
grep '"CORDOBA"' datos/emergencias_2025.csv >> resultados/cordoba.csv
wc -l resultados/cordoba.csv
ls datos/no_existe.csv 2> resultados/errores.txt || echo "El error quedó en resultados/errores.txt:"
cat resultados/errores.txt
""")

nb.md(r"""
## 8. Scripts: guardar los comandos para repetirlos

Un **script** es un archivo de texto con comandos. Tres detalles lo vuelven una herramienta:

- La primera línea, el *shebang* `#!/usr/bin/env bash`, dice con qué programa ejecutarlo.
- `set -euo pipefail` lo detiene en el primer error, en lugar de seguir con datos rotos.
- `$1`, `$2`… son los argumentos que recibe; `"$@"` son todos.

El comando `cat > archivo <<'FIN' … FIN` (un *here document*) escribe varias líneas en un archivo; es la forma de crear el script desde el cuaderno.
""")

bash(nb, r"""
cd proyecto
cat > scripts/resumen.sh <<'FIN'
#!/usr/bin/env bash
# Resume las emergencias de uno o varios departamentos.
# Uso: scripts/resumen.sh CORDOBA CHOCO ...
set -euo pipefail
datos="datos/emergencias_2025.csv"

for depto in "$@"; do
    total=$(grep -c "\"$depto\"" "$datos" || true)
    echo "== $depto: $total reportes =="
    grep "\"$depto\"" "$datos" | awk -F'","' '{print $4}' | sort | uniq -c | sort -nr | head -n 3
done
FIN

chmod +x scripts/resumen.sh     # dar permiso de ejecución
./scripts/resumen.sh CORDOBA CHOCO
""")

nb.md(r"""
### Permisos

`chmod +x` dio permiso de ejecución. Con `ls -l` se ven los permisos de cada archivo como una cadena de diez caracteres, por ejemplo:

```text
-rwxr-xr-x  1 usuario  grupo  512 dic 14 10:30 resumen.sh
```

El primer carácter es `-` para archivo y `d` para carpeta. Siguen tres grupos de tres letras: lo que puede hacer el **dueño**, el **grupo** y **los demás**; `r` es leer, `w` escribir y `x` ejecutar. Aquí el dueño puede todo y los demás solo leer y ejecutar.

### Variables de entorno y programas

El shell guarda configuración en **variables de entorno**. La más importante es `PATH`: la lista de carpetas donde busca los programas. `which` dice cuál programa se ejecutará con un nombre.
""")

bash(nb, r"""
echo "PATH tiene $(echo "$PATH" | tr ':' '\n' | wc -l | tr -d ' ') carpetas, separadas por dos puntos"
command -v bash grep      # dónde está cada programa (equivale a which)
export REGION="Caribe"       # crear una variable para este shell y los programas que lance
echo "Región de trabajo: $REGION"
""")

nb.md(r"""
En Colab (Ubuntu) los programas del sistema se instalan con `apt`, por ejemplo `!apt-get install -y tree`, y los paquetes de Python con `!pip install paquete`.

## 9. Ejercicios
""")

nb.ejercicio(1, r"""
¿Cuáles son los 5 municipios con más reportes de **incendio forestal** en 2025? Use `grep`, `awk -F'","'` (el municipio es el campo 3), `sort` y `uniq -c`. Escriba la tubería en una celda `%%bash`.
""", inicio="%%bash\n# Escriba su tubería aquí\n")
solucion_bash(nb, r"""
grep 'INCENDIO FORESTAL' proyecto/datos/emergencias_2025.csv | awk -F'","' '{print $3 " (" $2 ")"}' | sort | uniq -c | sort -nr | head -n 5
""")

nb.ejercicio(2, r"""
Cree la carpeta `proyecto/por_evento` y, con un bucle `for`, escriba en ella un archivo por cada uno de estos eventos: `INUNDACION`, `VENDAVAL` y `SISMO`, con las líneas de ese evento (por ejemplo, `por_evento/INUNDACION.csv`). Al final, muestre cuántas líneas tiene cada archivo con `wc -l`.
""", inicio="%%bash\n# Escriba su código aquí\n")
solucion_bash(nb, r"""
mkdir -p proyecto/por_evento
for e in INUNDACION VENDAVAL SISMO; do
    grep "\"$e\"" proyecto/datos/emergencias_2025.csv > "proyecto/por_evento/$e.csv"
done
wc -l proyecto/por_evento/*.csv
""")

nb.ejercicio(3, r"""
Los reportes tienen fecha. ¿Cuántos hubo en cada mes de 2025? Pista: con `cut -c` se cortan caracteres; la fecha empieza en el carácter 2 de cada línea (el 1 es la comilla) y el mes ocupa los caracteres 2 a 8 (`2025-01`).
""", inicio="%%bash\n# Escriba su tubería aquí\n")
solucion_bash(nb, r"""
tail -n +2 proyecto/datos/emergencias_2025.csv | cut -c 2-8 | sort | uniq -c
""")

nb.md(r"""
## Resumen

| Tarea | Comandos |
| --- | --- |
| orientarse | `pwd`, `ls`, `cd`, `man` |
| manejar archivos | `mkdir -p`, `touch`, `cp`, `mv`, `rm` |
| descargar | `curl -s -o` |
| mirar | `head`, `tail`, `wc -l`, `cat`, `less` |
| filtrar y contar | `grep`, `cut`, `tr`, `sort`, `uniq -c`, `awk` |
| combinar y guardar | `\|`, `>`, `>>`, `2>` |
| automatizar | scripts con `#!/usr/bin/env bash`, `set -euo pipefail`, `for`, `$1`, `chmod +x` |

En el siguiente cuaderno, **Estructuras de datos y algoritmos**, se ve qué pasa dentro de un programa cuando organiza datos como los que acabamos de contar.

## Fuentes

- Shotts, W. (2019). *The Linux Command Line* (2.ª ed.). No Starch Press. <https://linuxcommand.org/tlcl.php>
- The Carpentries. *The Unix Shell*. Software Carpentry. <https://swcarpentry.github.io/shell-novice/>
- MIT CSAIL. *The Missing Semester of Your CS Education*. <https://missing.csail.mit.edu/>
- Free Software Foundation. *GNU Coreutils manual*. <https://www.gnu.org/software/coreutils/manual/>
- UNGRD. *Emergencias UNGRD*. datos.gov.co, conjunto `2343-nuqp`. <https://www.datos.gov.co/d/2343-nuqp>
""")

if __name__ == "__main__":
    guardar(nb)
