# Bot para descargar el boletín de El Peruano

Este repositorio incluye un bot en Python que intenta descargar el boletín oficial de **El Peruano** desde:

- https://diariooficial.elperuano.pe/boletinoficial

## Requisitos

- Python 3.10+

No requiere dependencias externas.

## Uso

Descargar el boletín de ayer (hora de Lima):

```bash
python bot_el_peruano.py
```

Descargar para una fecha específica:

```bash
python bot_el_peruano.py --date 2026-02-26
```

Cambiar carpeta de salida:

```bash
python bot_el_peruano.py --output-dir archivos
```

## Notas

- El bot analiza los enlaces de la web y selecciona el candidato más probable para PDF.
- Si el portal cambia su HTML o bloquea solicitudes automáticas, puede fallar y mostrar un error.
