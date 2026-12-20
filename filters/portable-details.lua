-- En el sitio se conserva el control nativo del navegador.
if not (FORMAT == 'typst' or FORMAT:match('^epub')) then
  return {}
end

-- En las descargas se conserva el enunciado de cada solución y su contenido.
function RawBlock(bloque)
  if bloque.format ~= 'html' then return nil end
  local etiqueta = bloque.text:match('^%s*(.-)%s*$')
  if etiqueta == '<details>' or etiqueta == '</details>' or
     etiqueta == '<summary>' or etiqueta == '</summary>' then
    return {}
  end
  local rotulo = etiqueta:match('^<summary>(.-)</summary>$')
  if rotulo then
    local texto = pandoc.read(rotulo, 'html').blocks
    return pandoc.Para({pandoc.Strong(pandoc.utils.blocks_to_inlines(texto))})
  end
end
