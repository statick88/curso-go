"""Verifica la edición local sin ejecutar Quarto ni consultar la red."""
from html.parser import HTMLParser
from pathlib import Path
import re
import shutil
import subprocess
import unittest
from urllib.parse import unquote, urlsplit
import warnings
import xml.etree.ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'
SOLUCIONES = ('La compra agrega 125', 'por eso esperar 16 provoca un fallo',
              'Los cinco rechazos envían el mensaje')


class Pagina(HTMLParser):
    def __init__(self, archivo):
        super().__init__()
        self.ids, self.enlaces, self.siguientes, self.detalles = set(), [], [], []
        self.en_siguiente = self.en_detalle = self.en_rotulo = False
        self.feed(archivo.read_text(encoding='utf-8'))
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            self.ids.add(a['id'])
        if tag == 'div' and 'nav-page-next' in a.get('class', '').split():
            self.en_siguiente = True
        if tag == 'a' and 'href' in a:
            self.enlaces.append(a['href'])
            if self.en_siguiente:
                self.siguientes.append(a['href'])
        if tag == 'details':
            self.en_detalle = True
            self.detalles.append(['', ''])
        if tag == 'summary':
            self.en_rotulo = True

    def handle_data(self, data):
        if self.en_detalle:
            self.detalles[-1][0 if self.en_rotulo else 1] += data

    def handle_endtag(self, tag):
        if tag == 'details':
            self.en_detalle = False
        elif tag == 'summary':
            self.en_rotulo = False
        elif tag == 'div':
            self.en_siguiente = False


@unittest.skipUnless((DOCS / 'index.html').is_file(), 'Todavía no se ha generado docs/index.html')
class Edicion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fuentes = re.findall(r'^\s*- ([\w/-]+\.qmd)$', (ROOT / '_quarto.yml').read_text(), re.M)
        cls.paginas = {DOCS / Path(f).with_suffix('.html'): Pagina(DOCS / Path(f).with_suffix('.html'))
                       for f in fuentes}

    def test_navegacion(self):
        self.assertEqual(len(self.paginas), 11)
        for actual, siguiente in zip(self.paginas, list(self.paginas)[1:]):
            self.assertEqual([(actual.parent / url).resolve() for url in self.paginas[actual].siguientes],
                             [siguiente], actual)

    def test_enlaces_y_anclas(self):
        for pagina, contenido in self.paginas.items():
            for href in contenido.enlaces:
                url = urlsplit(href)
                if url.scheme or url.netloc:
                    continue
                with self.subTest(pagina=pagina.name, href=href):
                    ruta = (pagina.parent / unquote(url.path)).resolve() if url.path else pagina
                    if ruta.is_dir():
                        ruta /= 'index.html'
                    self.assertTrue(ruta.is_relative_to(DOCS) and ruta.is_file(), ruta)
                    if url.fragment and ruta.suffix == '.html':
                        self.assertIn(unquote(url.fragment), self.paginas[ruta].ids)

    def test_pistas_y_soluciones(self):
        labs = [p for ruta, p in self.paginas.items() if ruta.parent.name == 'laboratorios']
        self.assertEqual(len(labs), 3)
        for pagina, solucion in zip(labs, SOLUCIONES):
            pista, respuesta = pagina.detalles
            self.assertTrue(pista[0].strip().startswith('Pista:') and pista[1].strip())
            self.assertTrue(respuesta[0].strip().startswith('Solución razonada:'))
            self.assertIn(solucion, ' '.join(respuesta[1].split()))

    def test_recursos(self):
        self.assertTrue((DOCS / '.nojekyll').is_file())
        for fuente in (ROOT / 'ejemplos').rglob('*'):
            if fuente.is_file():
                self.assertEqual((DOCS / fuente.relative_to(ROOT)).read_bytes(), fuente.read_bytes(), fuente)

    def comprobar_soluciones(self, texto):
        for frase in SOLUCIONES:
            self.assertIn(frase, ' '.join(texto.split()), frase)

    def test_epub(self):
        with ZipFile(DOCS / 'curso-go.epub') as libro:
            self.assertIsNone(libro.testzip())
            textos = []
            for nombre in libro.namelist():
                if nombre.endswith('.xhtml'):
                    raiz = ET.fromstring(libro.read(nombre))
                    self.assertIsNone(raiz.find('.//{*}details'), nombre)
                    textos.extend(raiz.itertext())
            self.comprobar_soluciones(' '.join(textos))

    def test_pdf(self):
        pdf = DOCS / 'curso-go.pdf'
        with pdf.open('rb') as archivo:
            self.assertEqual(archivo.read(4), b'%PDF')
        if shutil.which('pdftotext'):
            self.comprobar_soluciones(subprocess.check_output(['pdftotext', pdf, '-'], text=True))
        else:
            warnings.warn('Cabecera PDF verificada; texto no comprobado porque falta pdftotext.')
