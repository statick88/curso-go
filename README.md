# Curso de Go

Libro de Diego Saavedra para aprender Go con un caso de compras: calcular un recibo, probar un descuento y validar entradas de terminal. El piloto abarca tres unidades; cada lección va seguida de su laboratorio. Los posibles módulos posteriores no forman parte de esta edición.

Para estudiar, empieza por la [preparación del entorno](setup.qmd). Para mantener el libro, ejecuta los siguientes pasos desde la raíz del repositorio.

## Verificar los ejemplos y el libro

Con Go 1.22 o posterior y Python 3:

```sh
(cd ejemplos && go test ./... && go vet ./...)
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

## Generar y revisar la edición completa

Usa Quarto con soporte para Typst. Si el ejecutable no está en `PATH`, define `QUARTO_PATH` con su ruta absoluta; por defecto se usa `quarto`.

```sh
"${QUARTO_PATH:-quarto}" render
# Comprueba las fuentes y los archivos generados antes de publicar.
python3 -m unittest discover -s tests -p 'test_*.py' -v
python3 -m http.server 8000 --bind 127.0.0.1 --directory docs
```

Abre <http://127.0.0.1:8000/>. Sigue una lección hasta su laboratorio y abre una solución con el teclado. Comprueba las descargas `curso-go.pdf` y `curso-go.epub`, sus soluciones y el acceso a `ejemplos/go.mod` y a los archivos `.go`. Detén el servidor con `Ctrl+C`.

Si tienes Playwright CLI y un navegador configurados, abre primero la portada del servidor local y ejecuta `playwright-cli run-code --filename=tests/browser_checks.js` en esa misma sesión. La comprobación recorre los 11 capítulos, seis controles por teclado, búsqueda, ambos temas, pantallas de 375 y 320 píxeles y cinco descargas. Guarda capturas en `.tools/`; crea esa carpeta antes de ejecutarla. El script usa la URL abierta como raíz, por lo que también sirve para la portada publicada bajo `/curso-go/`. Un navegador fuera de la ruta predeterminada requiere la opción `open --config` de Playwright; esta configuración es local, no una dependencia del libro.

## Publicar en GitHub Pages

1. Genera todos los formatos juntos antes de publicar. Una generación solo de HTML puede retirar de `docs/` las descargas sin conexión.
2. Incluye la carpeta `docs/` completa, también `docs/.nojekyll`, junto con las fuentes en la rama `main`.
3. En la configuración de Pages, selecciona publicación desde una rama, `main` y `/docs`. No se necesita un flujo de compilación remoto.
4. Verifica la portada y ambas descargas en <https://statick88.github.io/curso-go/>.

Consulta la [licencia educativa](license.qmd) antes de redistribuir el material.
