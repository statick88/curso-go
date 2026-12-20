"""Contratos de lectura y ejemplos del piloto, sin depender de Quarto."""
import os
from pathlib import Path
import re
import subprocess
import unittest

RAIZ = Path(__file__).resolve().parents[1]
LECCIONES = ['01-primeros-pasos', '02-funciones', '03-cli']
LABS = ['01-recibo', '02-pruebas', '03-entradas']


class Curso(unittest.TestCase):
    def test_ejemplos_iniciales(self):
        for unidad, linea in [('u1', 'Subtotal: 4500 centavos'),
                              ('u2', 'Total: 4050 centavos')]:
            with self.subTest(unidad=unidad):
                proceso = subprocess.run(['go', 'run', './' + unidad],
                                         cwd=RAIZ / 'ejemplos', capture_output=True,
                                         text=True, timeout=25)
                self.assertEqual((proceso.returncode, proceso.stdout, proceso.stderr),
                                 (0, linea + '\n', ''))

    def test_ruta_y_enlaces(self):
        rutas = ['setup.qmd']
        for leccion, lab in zip(LECCIONES, LABS):
            rutas.extend([f'lecciones/{leccion}.qmd', f'laboratorios/{lab}.qmd'])
        inicio = (RAIZ / 'index.qmd').read_text(encoding='utf-8')
        posiciones = [inicio.index('(' + ruta + ')') for ruta in rutas]
        self.assertEqual(posiciones, sorted(posiciones))
        for ruta in ['index.qmd', *rutas, 'referencias.qmd']:
            archivo = RAIZ / ruta
            for destino in re.findall(r'\]\(([^)]+)\)', archivo.read_text(encoding='utf-8')):
                if '://' not in destino:
                    with self.subTest(ruta=ruta, destino=destino):
                        self.assertTrue((archivo.parent / destino.split('#')[0]).is_file())

    def test_practicas_portables(self):
        for leccion, lab in zip(LECCIONES, LABS):
            with self.subTest(lab=lab):
                pagina = RAIZ / 'lecciones' / (leccion + '.qmd')
                practica = RAIZ / 'laboratorios' / (lab + '.qmd')
                self.assertIn(os.path.relpath(practica, pagina.parent), pagina.read_text(encoding='utf-8'))
                texto = practica.read_text(encoding='utf-8')
                bloques = re.findall(r'^<details>\n<summary>\n[^\n]+\n</summary>\n.+?^</details>$',
                                     texto, re.MULTILINE | re.DOTALL)
                self.assertEqual(len(bloques), 2)
                for criterio in ['Comportamiento (8)', 'Verificación (6)', 'Explicación (4)', 'Claridad (2)']:
                    self.assertIn(criterio, texto)
