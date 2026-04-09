# Conversor de oficio/memorando a tabla

Aplicación web simple para cargar un documento (texto o `.docx`) y convertir su contenido en una tabla.

## Cómo usar

1. Abre `index.html` en tu navegador.
2. Sube un archivo (`.txt`, `.md`, `.doc`, `.docx`) o pega el texto manualmente.
3. Haz clic en **Convertir a tabla**.
4. Descarga el resultado en CSV si lo necesitas.

## Lógica de conversión

- Si una línea tiene formato `Campo: Valor`, se separa automáticamente en columnas.
- Si una línea no tiene `:`, se agrega como fila de texto libre.

## Nota

- La lectura de `.docx` usa la librería Mammoth cargada por CDN.
- Para archivos `.doc`, el navegador suele leer texto plano solo si el contenido es compatible.
