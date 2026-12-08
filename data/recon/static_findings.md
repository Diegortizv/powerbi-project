# Fase 1.1 — Reconocimiento estático del portal COES (Eventos Relevantes)

Fecha del reconocimiento: 2026-12-05. Página: `https://www.coes.org.pe/Portal/Eventos/Relevantes`.

## robots.txt y términos de uso

- `https://www.coes.org.pe/robots.txt` → **HTTP 404** (no existe). No hay directivas que excluyan la sección.
- La página no enlaza términos de uso, aviso legal ni política de datos (el único resultado de "términos" es
  un PDF de *Glosario de Términos* técnico). No hay prohibición explícita del scraping. La información se publica
  abiertamente como parte de la operación del SEIN.
- Conclusión: se puede extraer, con buenas prácticas (1 req/s, User-Agent identificable, caché, sin evadir nada).

## Página principal

- `GET /Portal/Eventos/Relevantes` → 200, `text/html; charset=utf-8`, 466 KB, `X-AspNetMvc-Version: 5.2`.
- **No establece cookies** (cookie jar vacío) y **no hay `__RequestVerificationToken`** en el formulario.
- Scripts externos:

| script | tipo |
|---|---|
| `/Portal/Content/Scripts/jquery.js` | librería (no descargada) |
| `/Portal/Content/Scripts/bootstrap.bundle.min.js` | librería |
| `/Portal/Content/Scripts/popup.js` | plugin bPopup (modal) — descargado, sin AJAX |
| `/Portal/Content/Scripts/master.js` | propio — solo búsqueda del sitio y calendario |
| `/Portal/Content/Scripts/datatable.js`, `datepicker.js`, `jquery.easytabs.min.js`, `slick.js` | librerías |
| `/Portal/Content/Scripts/main.coes.js` | propio — menú/buscador del sitio |
| **`/Portal/Areas/Eventos/Content/Scripts/evento.js`** | **propio — toda la lógica de la sección** |

- Scripts inline: `var siteRoot = "/Portal/"; var urlRoot = "https://www.coes.org.pe";`, modo oscuro y Google Analytics.
  Ninguno toca los datos.

### Campos del formulario `#frmBusqueda`

```html
<select id="cbFamilia" name="IdFamilia">           <!-- 57 opciones: 0=-TODOS-, 8=LINEA DE TRANSMISION, 2=GENERADOR HIDROELÉCTRICO, 1=SUBESTACION ... -->
<select id="cbTipoEmpresa" name="IdTipoEmpresa">   <!-- 0=-TODOS-, 1=TRANSMISION, 2=DISTRIBUCION, 3=GENERACION, 4=USUARIO LIBRE, 5=FALTA DEFINIR -->
<select id="cbEmpresa" name="IdEmpresa">           <!-- 3 783 empresas -->
<input  id="FechaDesde" name="FechaInicio" value="2026-12-04">   <!-- yyyy-mm-dd en el input -->
<input  id="FechaHasta" name="FechaFin"    value="2026-12-05">
<input type="hidden" id="hfVersion"         name="Version"         value="N" />
<input type="hidden" id="hfTurno"           name="Turno"           value="" />
<input type="hidden" id="hfIdTipoEvento"    name="IdTipoEvento"    value="0" />
<input type="hidden" id="hfIndInterrupcion" name="IndInterrupcion" value="-1" />
<input type="hidden" id="hfNroPagina"       name="NroPagina"       value="1" />
```

## evento.js — fragmentos relevantes

```js
var controlador = siteRoot + 'eventos/relevantes/'      // => /Portal/eventos/relevantes/

buscarEvento = function () { pintarPaginado(); mostrarListado(1); }   // botón Buscar (#btnBuscar)

pintarPaginado = function () {
    $.ajax({ type: 'POST', url: controlador + "paginado",
        data: { FechaInicio: GetDateNormalFormat($('#FechaDesde').val()),
                FechaFin:    GetDateNormalFormat($('#FechaHasta').val()),
                IdTipoEvento, Version, Turno, IdTipoEmpresa, IdEmpresa, IdFamilia, IndInterrupcion },
        success: function (evt) { $('#paginado').html(evt); mostrarPaginado(); } });
}

mostrarListado = function (nroPagina) {
    $.ajax({ type: 'POST', url: controlador + "lista",
        data: { ...mismos campos..., NroPagina: nroPagina },
        success: function (evt) { $('#listado').html(evt);
            $('#tabla').dataTable({ "sDom": 't', "ordering": false, "iDisplayLength": 50 }); } });
}

exportar = function () {                                 // botón Exportar (#btnExportar)
    let enlace = controlador + "ExportarEvento?" + $.param(model);   // mismos campos, sin NroPagina
    window.open(enlace, '_blank');
}

pintarBusqueda = function (nroPagina) { mostrarListado(nroPagina); }

verEvento = function (id) {
    $.ajax({ type: 'POST', data: { idEvento: id }, url: controlador + 'detalle',
        success: function (evt) { $('#contenidoEdicion').html(evt); $('#popupEdicion').bPopup(...) } });
}

cargarEmpresas = function () {                           // al cambiar Tipo de Empresa
    $.ajax({ type: 'POST', url: controlador + 'cargarempresas', dataType: 'json',
             data: { idTipoEmpresa: $('#cbTipoEmpresa').val() } });   // => [{Text, Value}, ...]
}

// Convierte formato yyyy-mm-dd a dd/mm/yyyy
GetDateNormalFormat = function (f) { return f.substring(8,10) + "/" + f.substring(5,7) + "/" + f.substring(0,4); }
```

### `cargarPagina` no está en ningún .js

Llega **dentro del HTML parcial que devuelve `paginado`** (script inline), junto con los campos ocultos de estado:

```html
<script> function cargarPagina(id) { $('#hfPaginaActual').val(id); mostrarPaginado(); pintarBusqueda(id); } ... </script>
<input type="hidden" id="hfPaginaActual" value="1" />
<input type="hidden" id="hfNroPaginas"   value="5" />     <!-- ausente cuando hay una sola página -->
<input type="hidden" id="hfNroMostrar"   value="10" />
<a href="JavaScript:cargarPagina(2);">2</a> ...
```

O sea: `cargarPagina(n)` → `pintarBusqueda(n)` → `mostrarListado(n)` → `POST lista` con `NroPagina=n`.

## Resumen de endpoints inferidos

| operación | método | ruta | parámetros | respuesta |
|---|---|---|---|---|
| contar páginas | POST (form) | `/Portal/eventos/relevantes/paginado` | FechaInicio, FechaFin (dd/mm/yyyy), IdTipoEvento=0, Version=N, Turno=, IdTipoEmpresa, IdEmpresa, IdFamilia, IndInterrupcion=-1 | HTML parcial (paginador) |
| buscar / paginar | POST (form) | `/Portal/eventos/relevantes/lista` | los mismos + NroPagina | HTML parcial `<table id="tabla">` |
| detalle | POST (form) | `/Portal/eventos/relevantes/detalle` | idEvento | HTML parcial (Inicio, Final, Asunto, Detalle) |
| exportar | GET (query) | `/Portal/eventos/relevantes/ExportarEvento` | los mismos que paginado | `.xlsx` adjunto (`Eventos.xlsx`) |
| empresas por tipo | POST (form) | `/Portal/eventos/relevantes/cargarempresas` | idTipoEmpresa | JSON `[{Text, Value}]` |

Ni tokens ni cookies de sesión: todos los endpoints responden 200 con un cliente HTTP sin estado.
