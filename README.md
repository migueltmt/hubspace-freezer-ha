# Hubspace Freezer para Home Assistant

Añade los controles del congelador que tiene la app Hubspace y que la
integración [Hubspace](https://github.com/jdeath/Hubspace-Homeassistant) no trae:

- **Modo**: congelar o enfriar
- **Temperatura** que pusiste, y cambiarla
- **Super**

Las alertas (temperatura alta, falla del sensor o de la placa) las da la
integración Hubspace.

## Instalar

1. Instala y conecta la integración Hubspace.
2. En **Ajustes → Marketplace**, añade este repositorio como integración.
3. Reinicia Home Assistant.
4. Añade la integración **Hubspace Freezer**. No pide contraseña.

## Límites

- Funciona por la nube de Hubspace, no en local.
- La temperatura es la que pusiste, no la medida adentro.
- Usa partes internas de la integración Hubspace; una actualización de ella
  puede obligar a ajustar esta.

## Créditos

`tests/freezer.json` viene de [Hubspace-Homeassistant](https://github.com/jdeath/Hubspace-Homeassistant), Copyright (c) 2023 jdeath, licencia MIT.
