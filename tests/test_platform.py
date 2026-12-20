"""Contratos de la plataforma que no dependen de los capítulos generados."""

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class Plataforma(unittest.TestCase):
    def test_ruta_de_lectura(self):
        config = (ROOT / '_quarto.yml').read_text()
        rutas = re.findall(r'^\s*- ([\w/-]+\.qmd)$', config, re.MULTILINE)
        self.assertEqual(rutas, [
            'index.qmd', 'setup.qmd',
            'lecciones/01-primeros-pasos.qmd', 'laboratorios/01-recibo.qmd',
            'lecciones/02-funciones.qmd', 'laboratorios/02-pruebas.qmd',
            'lecciones/03-cli.qmd', 'laboratorios/03-entradas.qmd',
            'referencias.qmd', 'about.qmd', 'license.qmd',
        ])

    def test_recursos_y_descargas(self):
        config = (ROOT / '_quarto.yml').read_text()
        for valor in ('output-dir: docs', 'output-file: curso-go', '.nojekyll',
                      'ejemplos/**', 'typst: default', 'epub: default',
                      'filters/portable-details.lua'):
            with self.subTest(valor=valor):
                self.assertIn(valor, config)
        self.assertTrue((ROOT / '.nojekyll').is_file())

    def test_filtro_conserva_rotulos_fuera_de_html(self):
        filtro = (ROOT / 'filters/portable-details.lua').read_text()
        for marca in ('typst', 'epub', 'RawBlock', '<details>', '</details>',
                      '<summary>', '</summary>', 'pandoc.Para', 'pandoc.Strong'):
            with self.subTest(marca=marca):
                self.assertIn(marca, filtro)
        self.assertNotRegex(filtro, r'function\s+(Para|CodeBlock|Plain)\(')


if __name__ == '__main__':
    unittest.main()
