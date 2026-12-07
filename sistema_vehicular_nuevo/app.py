
import streamlit as st
import pandas as pd
from datetime import date, timedelta

from modelos import (
    Propietario,
    Vehiculo,
    Chofer,
    Ruta,
    OperacionDiaria
)

from servicios import (
    registrar_propietario,
    listar_propietarios,
    actualizar_propietario,
    eliminar_propietario,

    registrar_vehiculo,
    listar_vehiculos,
    actualizar_vehiculo,
    eliminar_vehiculo,

    registrar_chofer,
    listar_choferes,
    actualizar_chofer,
    eliminar_chofer,

    registrar_ruta,
    listar_rutas,
    actualizar_ruta,
    eliminar_ruta,

    registrar_operacion,
    listar_operaciones,
    buscar_operaciones_por_fecha,
    eliminar_operacion
)


# =========================================================
# CONFIGURACIÓN GENERAL
# =========================================================

st.set_page_config(
    page_title="Sistema de Gestión Vehicular",
    page_icon="🚐",
    layout="wide",
    initial_sidebar_state="expanded"
)

COMISION = 0.15

st.markdown("""
<style>
    .stApp {
        background-color: #f5f7fb;
    }

    section[data-testid="stSidebar"] {
        background-color: #10243a;
    }

    section[data-testid="stSidebar"] * {
        color: white !important;
    }

    div[data-testid="stMetric"] {
        background-color: white;
        border: 1px solid #e4eaf1;
        padding: 16px;
        border-radius: 12px;
    }

    .titulo-principal {
        color: #17324d;
        font-size: 30px;
        font-weight: 800;
    }

    .subtitulo {
        color: #64748b;
        font-size: 15px;
    }

    div.stButton > button {
        border-radius: 8px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)


# =========================================================
# FUNCIONES AUXILIARES
# =========================================================

def mostrar_titulo(titulo, descripcion=""):
    st.markdown(f'<div class="titulo-principal">{titulo}</div>',
                unsafe_allow_html=True)
    if descripcion:
        st.markdown(
            f'<div class="subtitulo">{descripcion}</div>',
            unsafe_allow_html=True
        )
    st.write("")


def convertir_df(datos):
    if datos is None:
        return pd.DataFrame()

    if isinstance(datos, pd.DataFrame):
        return datos.copy()

    return pd.DataFrame(datos)


def obtener_nombre(registro):
    return (
        registro.get("nombres", "") + " " +
        registro.get("apellidos", "")
    ).strip()


def dinero(valor):
    try:
        return f"S/ {float(valor):,.2f}"
    except (TypeError, ValueError):
        return "S/ 0.00"


def cargar_datos():
    propietarios = convertir_df(listar_propietarios())
    vehiculos = convertir_df(listar_vehiculos())
    choferes = convertir_df(listar_choferes())
    rutas = convertir_df(listar_rutas())
    operaciones = convertir_df(listar_operaciones())

    return propietarios, vehiculos, choferes, rutas, operaciones


def mostrar_tabla(datos):
    df = convertir_df(datos)

    if df.empty:
        st.info("Todavía no hay registros.")
    else:
        st.dataframe(df, use_container_width=True, hide_index=True)


def filtrar_fechas(df, inicio, fin):
    if df.empty or "fecha" not in df.columns:
        return df

    df = df.copy()
    df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce").dt.date

    return df[
        (df["fecha"] >= inicio) &
        (df["fecha"] <= fin)
    ]


def preparar_operaciones(df):
    if df.empty:
        return df

    df = df.copy()

    for columna in ["vueltas", "tarifa", "total_recaudado"]:
        if columna not in df.columns:
            df[columna] = 0

        df[columna] = pd.to_numeric(
            df[columna], errors="coerce"
        ).fillna(0)

    df["comision"] = df["total_recaudado"] * COMISION
    df["ingreso_empresa"] = (
        df["total_recaudado"] - df["comision"]
    )

    if "fecha" in df.columns:
        df["fecha"] = pd.to_datetime(
            df["fecha"], errors="coerce"
        ).dt.date

    return df


def nombre_chofer(dni, choferes):
    if choferes.empty or "dni" not in choferes.columns:
        return str(dni)

    encontrado = choferes[
        choferes["dni"].astype(str) == str(dni)
    ]

    if encontrado.empty:
        return str(dni)

    return obtener_nombre(encontrado.iloc[0].to_dict())


def nombre_ruta(id_ruta, rutas):
    if rutas.empty or "id_ruta" not in rutas.columns:
        return str(id_ruta)

    encontrado = rutas[
        rutas["id_ruta"].astype(str) == str(id_ruta)
    ]

    if encontrado.empty:
        return str(id_ruta)

    return encontrado.iloc[0].get("nombre", str(id_ruta))


# =========================================================
# CARGA DE INFORMACIÓN
# =========================================================

try:
    propietarios, vehiculos, choferes, rutas, operaciones = cargar_datos()
    operaciones = preparar_operaciones(operaciones)

except Exception as error:
    st.error("No se pudo conectar con la base de datos.")
    st.exception(error)
    st.stop()


# =========================================================
# MENÚ LATERAL
# =========================================================

st.sidebar.markdown("## 🚐 SISTEMA VEHICULAR")
st.sidebar.caption("Administración y control de transporte")
st.sidebar.divider()

seccion = st.sidebar.radio(
    "MENÚ PRINCIPAL",
    [
        "Inicio",
        "Propietarios",
        "Vehículos",
        "Choferes",
        "Rutas",
        "Administrar registros",
        "Registrar recaudación diaria",
        "Historial de operaciones",
        "Reportes generales",
        "Producción por chofer",
        "Producción por vehículo",
        "Rendimiento por ruta",
        "Pagos y comisiones",
        "Configuración"
    ]
)

st.sidebar.divider()
st.sidebar.caption("Sistema de Gestión Vehicular")


# =========================================================
# INICIO
# =========================================================

if seccion == "Inicio":

    mostrar_titulo(
        "Panel principal",
        "Resumen general de la empresa de transporte"
    )

    total_propietarios = len(propietarios)
    total_vehiculos = len(vehiculos)
    total_choferes = len(choferes)
    total_rutas = len(rutas)

    hoy = date.today()

    operaciones_hoy = operaciones[
        operaciones["fecha"] == hoy
    ] if not operaciones.empty else pd.DataFrame()

    ingresos_hoy = (
        operaciones_hoy["total_recaudado"].sum()
        if not operaciones_hoy.empty else 0
    )

    comisiones_hoy = (
        operaciones_hoy["comision"].sum()
        if not operaciones_hoy.empty else 0
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Propietarios", total_propietarios)
    c2.metric("Vehículos", total_vehiculos)
    c3.metric("Choferes", total_choferes)
    c4.metric("Rutas", total_rutas)

    st.divider()

    st.subheader("Resumen de recaudación de hoy")

    c1, c2, c3 = st.columns(3)

    c1.metric("Ingresos reales", dinero(ingresos_hoy))
    c2.metric("Comisiones (15%)", dinero(comisiones_hoy))
    c3.metric(
        "Ingreso de la empresa",
        dinero(ingresos_hoy - comisiones_hoy)
    )

    st.divider()

    st.subheader("Últimas operaciones")

    if not operaciones.empty:
        ultimas = operaciones.sort_values(
            "fecha", ascending=False
        ).head(8)

        mostrar_tabla(ultimas)
    else:
        st.info("Todavía no hay operaciones registradas.")


# =========================================================
# PROPIETARIOS
# =========================================================

elif seccion == "Propietarios":

    mostrar_titulo("Gestión de propietarios", "Registro de propietarios de vehículos")

    tab1, tab2 = st.tabs(["Registrar propietario", "Consultar propietarios"])

    with tab1:
        with st.form("form_propietario"):
            dni = st.text_input("DNI", max_chars=8)
            nombres = st.text_input("Nombres")
            apellidos = st.text_input("Apellidos")
            telefono = st.text_input("Teléfono")

            guardar = st.form_submit_button(
                "Guardar propietario",
                use_container_width=True
            )

        if guardar:
            if not dni or not nombres or not apellidos:
                st.warning("Completa el DNI, nombres y apellidos.")
            elif len(dni) != 8 or not dni.isdigit():
                st.warning("El DNI debe tener 8 números.")
            else:
                try:
                    objeto = Propietario(
                        dni, nombres, apellidos, telefono
                    )
                    registrar_propietario(objeto)
                    st.success("Propietario registrado correctamente.")
                    st.rerun()
                except Exception as error:
                    st.error(f"No se pudo registrar: {error}")

    with tab2:
        mostrar_tabla(propietarios)


# =========================================================
# VEHÍCULOS
# =========================================================

elif seccion == "Vehículos":

    mostrar_titulo("Gestión de vehículos", "Registro de unidades de transporte")

    tab1, tab2 = st.tabs(["Registrar vehículo", "Consultar vehículos"])

    with tab1:
        if propietarios.empty:
            st.warning("Primero debes registrar un propietario.")
        else:
            with st.form("form_vehiculo"):
                placa = st.text_input("Placa")
                marca = st.text_input("Marca")
                modelo = st.text_input("Modelo")
                tipo = st.selectbox(
                    "Tipo de vehículo",
                    ["Combi", "Miniván", "Minibús", "Otro"]
                )
                anio = st.number_input(
                    "Año", min_value=1980,
                    max_value=date.today().year + 1,
                    step=1
                )

                opciones_propietarios = {
                    f'{r["dni"]} - {obtener_nombre(r)}': r["dni"]
                    for r in propietarios.to_dict("records")
                }

                propietario_elegido = st.selectbox(
                    "Propietario",
                    list(opciones_propietarios.keys())
                )

                guardar = st.form_submit_button(
                    "Guardar vehículo",
                    use_container_width=True
                )

            if guardar:
                if not placa or not marca or not modelo:
                    st.warning("Completa los datos del vehículo.")
                else:
                    try:
                        objeto = Vehiculo(
                            placa.upper(),
                            marca,
                            modelo,
                            tipo,
                            int(anio),
                            opciones_propietarios[propietario_elegido]
                        )
                        registrar_vehiculo(objeto)
                        st.success("Vehículo registrado correctamente.")
                        st.rerun()
                    except Exception as error:
                        st.error(f"No se pudo registrar: {error}")

    with tab2:
        mostrar_tabla(vehiculos)


# =========================================================
# CHOFERES
# =========================================================

elif seccion == "Choferes":

    mostrar_titulo("Gestión de choferes", "Registro de conductores")

    tab1, tab2 = st.tabs(["Registrar chofer", "Consultar choferes"])

    with tab1:
        with st.form("form_chofer"):
            dni = st.text_input("DNI", max_chars=8)
            nombres = st.text_input("Nombres")
            apellidos = st.text_input("Apellidos")
            telefono = st.text_input("Teléfono")
            licencia = st.text_input("Número de licencia")

            guardar = st.form_submit_button(
                "Guardar chofer",
                use_container_width=True
            )

        if guardar:
            if not dni or not nombres or not apellidos or not licencia:
                st.warning("Completa los datos obligatorios.")
            elif len(dni) != 8 or not dni.isdigit():
                st.warning("El DNI debe tener 8 números.")
            else:
                try:
                    objeto = Chofer(
                        dni, nombres, apellidos, telefono, licencia
                    )
                    registrar_chofer(objeto)
                    st.success("Chofer registrado correctamente.")
                    st.rerun()
                except Exception as error:
                    st.error(f"No se pudo registrar: {error}")

    with tab2:
        mostrar_tabla(choferes)


# =========================================================
# RUTAS
# =========================================================

elif seccion == "Rutas":

    mostrar_titulo("Gestión de rutas", "Administración de recorridos y tarifas")

    tab1, tab2 = st.tabs(["Registrar ruta", "Consultar rutas"])

    with tab1:
        with st.form("form_ruta"):
            nombre = st.text_input("Nombre de la ruta")
            punto_partida = st.text_input("Punto de partida")
            destino = st.text_input("Destino")
            tarifa = st.number_input(
                "Tarifa de referencia (S/)",
                min_value=0.0,
                step=0.50
            )

            guardar = st.form_submit_button(
                "Guardar ruta",
                use_container_width=True
            )

        if guardar:
            if not nombre or not punto_partida or not destino:
                st.warning("Completa todos los datos.")
            elif tarifa <= 0:
                st.warning("La tarifa debe ser mayor que cero.")
            else:
                try:
                    objeto = Ruta(
                        nombre, punto_partida, destino, tarifa
                    )
                    registrar_ruta(objeto)
                    st.success("Ruta registrada correctamente.")
                    st.rerun()
                except Exception as error:
                    st.error(f"No se pudo registrar: {error}")

    with tab2:
        mostrar_tabla(rutas)


# =========================================================
# ADMINISTRAR REGISTROS
# =========================================================

elif seccion == "Administrar registros":

    mostrar_titulo(
        "Administrar registros",
        "Busca, actualiza o elimina información registrada"
    )

    tipo_registro = st.selectbox(
        "Selecciona el tipo de registro",
        ["Propietarios", "Vehículos", "Choferes", "Rutas"]
    )

    if tipo_registro == "Propietarios":
        datos = propietarios
        campo_id = "dni"

    elif tipo_registro == "Vehículos":
        datos = vehiculos
        campo_id = "placa"

    elif tipo_registro == "Choferes":
        datos = choferes
        campo_id = "dni"

    else:
        datos = rutas
        campo_id = "id_ruta"

    if datos.empty:
        st.info("No existen registros para administrar.")
    else:
        mostrar_tabla(datos)

        identificadores = datos[campo_id].astype(str).tolist()

        seleccionado = st.selectbox(
            "Selecciona el registro",
            identificadores
        )

        registro = datos[
            datos[campo_id].astype(str) == str(seleccionado)
        ].iloc[0].to_dict()

        st.divider()

        st.subheader("Actualizar información")

        with st.form("form_actualizar"):

            if tipo_registro == "Propietarios":
                nombres = st.text_input(
                    "Nombres", value=str(registro.get("nombres", ""))
                )
                apellidos = st.text_input(
                    "Apellidos", value=str(registro.get("apellidos", ""))
                )
                telefono = st.text_input(
                    "Teléfono", value=str(registro.get("telefono", ""))
                )

            elif tipo_registro == "Vehículos":
                marca = st.text_input(
                    "Marca", value=str(registro.get("marca", ""))
                )
                modelo = st.text_input(
                    "Modelo", value=str(registro.get("modelo", ""))
                )
                tipo = st.text_input(
                    "Tipo", value=str(registro.get("tipo", ""))
                )
                anio = st.number_input(
                    "Año", min_value=1980,
                    max_value=date.today().year + 1,
                    value=int(registro.get("anio") or date.today().year)
                )

            elif tipo_registro == "Choferes":
                nombres = st.text_input(
                    "Nombres", value=str(registro.get("nombres", ""))
                )
                apellidos = st.text_input(
                    "Apellidos", value=str(registro.get("apellidos", ""))
                )
                telefono = st.text_input(
                    "Teléfono", value=str(registro.get("telefono", ""))
                )
                licencia = st.text_input(
                    "Licencia", value=str(registro.get("licencia", ""))
                )

            else:
                nombre = st.text_input(
                    "Nombre", value=str(registro.get("nombre", ""))
                )
                punto_partida = st.text_input(
                    "Punto de partida",
                    value=str(registro.get("punto_partida", ""))
                )
                destino = st.text_input(
                    "Destino", value=str(registro.get("destino", ""))
                )
                tarifa = st.number_input(
                    "Tarifa",
                    min_value=0.0,
                    value=float(registro.get("tarifa") or 0)
                )

            actualizar = st.form_submit_button(
                "Guardar cambios",
                use_container_width=True
            )

        if actualizar:
            try:
                if tipo_registro == "Propietarios":
                    actualizar_propietario(
                        seleccionado, nombres, apellidos, telefono
                    )

                elif tipo_registro == "Vehículos":
                    actualizar_vehiculo(
                        seleccionado, marca, modelo, tipo, int(anio)
                    )

                elif tipo_registro == "Choferes":
                    actualizar_chofer(
                        seleccionado, nombres, apellidos,
                        telefono, licencia
                    )

                else:
                    actualizar_ruta(
                        seleccionado, nombre,
                        punto_partida, destino, tarifa
                    )

                st.success("Registro actualizado correctamente.")
                st.rerun()

            except Exception as error:
                st.error(f"No se pudo actualizar: {error}")

        st.divider()
        st.subheader("Eliminar registro")

        st.warning(
            "No elimines registros que tengan operaciones o vehículos "
            "relacionados. El historial debe conservarse."
        )

        confirmar = st.checkbox(
            "Confirmo que deseo eliminar este registro."
        )

        if st.button("Eliminar registro", type="primary"):
            if not confirmar:
                st.warning("Primero confirma la eliminación.")
            else:
                try:
                    if tipo_registro == "Propietarios":
                        resultado = eliminar_propietario(seleccionado)
                    elif tipo_registro == "Vehículos":
                        resultado = eliminar_vehiculo(seleccionado)
                    elif tipo_registro == "Choferes":
                        resultado = eliminar_chofer(seleccionado)
                    else:
                        resultado = eliminar_ruta(seleccionado)

                    if resultado:
                        st.success("Registro eliminado.")
                        st.rerun()
                    else:
                        st.error(
                            "No se pudo eliminar. Puede tener registros relacionados."
                        )

                except Exception as error:
                    st.error(
                        "No se pudo eliminar. Comprueba si existen "
                        f"operaciones relacionadas. Detalle: {error}"
                    )


# =========================================================
# REGISTRAR RECAUDACIÓN DIARIA
# =========================================================

elif seccion == "Registrar recaudación diaria":

    mostrar_titulo(
        "Registrar recaudación diaria",
        "Registra los viajes realizados y el dinero realmente recaudado"
    )

    if vehiculos.empty or choferes.empty or rutas.empty:
        st.warning(
            "Para registrar una operación necesitas tener al menos "
            "un vehículo, un chofer y una ruta registrados."
        )

    else:
        opciones_vehiculos = {
            f'{r["placa"]} - {r.get("marca", "")} {r.get("modelo", "")}':
            r["placa"]
            for r in vehiculos.to_dict("records")
        }

        opciones_choferes = {
            f'{r["dni"]} - {obtener_nombre(r)}':
            r["dni"]
            for r in choferes.to_dict("records")
        }

        opciones_rutas = {
            f'{r["nombre"]} - S/ {float(r["tarifa"]):.2f}':
            r["id_ruta"]
            for r in rutas.to_dict("records")
        }

        st.subheader("Datos de la operación")

        vehiculo_elegido = st.selectbox(
            "Vehículo",
            list(opciones_vehiculos.keys())
        )

        chofer_elegido = st.selectbox(
            "Chofer",
            list(opciones_choferes.keys())
        )

        ruta_elegida = st.selectbox(
            "Ruta",
            list(opciones_rutas.keys())
        )

        fecha_operacion = st.date_input(
            "Fecha de operación",
            value=date.today()
        )

        vueltas = st.number_input(
            "Cantidad de vueltas o viajes",
            min_value=1,
            step=1
        )

        ruta_seleccionada = rutas[
            rutas["id_ruta"].astype(str) ==
            str(opciones_rutas[ruta_elegida])
        ].iloc[0]

        tarifa_referencia = float(ruta_seleccionada["tarifa"])
        esperado = vueltas * tarifa_referencia

        st.divider()
        st.subheader("Control de recaudación")

        c1, c2 = st.columns(2)

        c1.metric(
            "Recaudación estimada",
            dinero(esperado)
        )

        c2.metric(
            "Comisión del chofer",
            "15%"
        )

        st.caption(
            "La recaudación estimada es solo una referencia. "
            "Debes ingresar el dinero que realmente se recibió."
        )

        real = st.number_input(
            "Dinero realmente recaudado (S/)",
            min_value=0.0,
            value=float(esperado),
            step=1.0,
            key="recaudacion_real"
        )

        comision = real * COMISION
        ingreso_empresa = real - comision

        c1, c2, c3 = st.columns(3)

        c1.metric("Recaudación real", dinero(real))
        c2.metric("Comisión (15%)", dinero(comision))
        c3.metric("Ingreso de la empresa", dinero(ingreso_empresa))

        st.divider()

        registrado_por = st.text_input(
            "Registrado por",
            placeholder="Nombre de quien registra la operación"
        )

        confirmar = st.checkbox(
            "Confirmo que el monto ingresado corresponde al dinero realmente recaudado."
        )

        if st.button(
            "Guardar operación diaria",
            type="primary",
            use_container_width=True
        ):
            if real <= 0:
                st.warning("Ingresa una recaudación mayor que cero.")
            elif not confirmar:
                st.warning(
                    "Debes confirmar la recaudación real antes de guardar."
                )
            else:
                try:
                    objeto = OperacionDiaria(
                        opciones_vehiculos[vehiculo_elegido],
                        opciones_choferes[chofer_elegido],
                        opciones_rutas[ruta_elegida],
                        fecha_operacion,
                        int(vueltas),
                        tarifa_referencia,
                        real,
                        registrado_por=registrado_por
                    )

                    registrar_operacion(objeto)

                    st.success(
                        "Operación guardada correctamente. "
                        "Se registró la recaudación real."
                    )
                    st.rerun()

                except Exception as error:
                    st.error(f"No se pudo guardar la operación: {error}")


# =========================================================
# HISTORIAL DE OPERACIONES
# =========================================================

elif seccion == "Historial de operaciones":

    mostrar_titulo(
        "Historial de operaciones",
        "Consulta las recaudaciones registradas"
    )

    if operaciones.empty:
        st.info("Todavía no hay operaciones registradas.")

    else:
        minimo = min(operaciones["fecha"].dropna())
        maximo = max(operaciones["fecha"].dropna())

        c1, c2 = st.columns(2)

        inicio = c1.date_input(
            "Desde",
            value=minimo,
            key="hist_inicio"
        )

        fin = c2.date_input(
            "Hasta",
            value=maximo,
            key="hist_fin"
        )

        df = filtrar_fechas(operaciones, inicio, fin)

        if "dni_chofer" in df.columns and not choferes.empty:
            lista_choferes = ["Todos"] + sorted(
                df["dni_chofer"].dropna().astype(str).unique().tolist()
            )
            filtro_chofer = st.selectbox(
                "Filtrar por chofer",
                lista_choferes
            )
            if filtro_chofer != "Todos":
                df = df[
                    df["dni_chofer"].astype(str) == filtro_chofer
                ]

        if "placa" in df.columns:
            lista_placas = ["Todos"] + sorted(
                df["placa"].dropna().astype(str).unique().tolist()
            )
            filtro_placa = st.selectbox(
                "Filtrar por vehículo",
                lista_placas
            )
            if filtro_placa != "Todos":
                df = df[df["placa"].astype(str) == filtro_placa]

        if "id_ruta" in df.columns:
            lista_rutas = ["Todas"] + sorted(
                df["id_ruta"].dropna().astype(str).unique().tolist()
            )
            filtro_ruta = st.selectbox(
                "Filtrar por ruta",
                lista_rutas
            )
            if filtro_ruta != "Todas":
                df = df[
                    df["id_ruta"].astype(str) == filtro_ruta
                ]

        st.divider()

        mostrar_tabla(df)

        st.metric(
            "Total recaudado en el filtro",
            dinero(df["total_recaudado"].sum())
        )

        if not df.empty:
            csv = df.to_csv(index=False).encode("utf-8-sig")
            st.download_button(
                "Descargar historial en CSV",
                data=csv,
                file_name="historial_operaciones.csv",
                mime="text/csv"
            )


# =========================================================
# REPORTES GENERALES
# =========================================================

elif seccion == "Reportes generales":

    mostrar_titulo(
        "Reportes generales",
        "Análisis de ingresos, viajes y rendimiento del negocio"
    )

    if operaciones.empty:
        st.info("No hay operaciones suficientes para generar reportes.")

    else:
        minimo = min(operaciones["fecha"].dropna())
        maximo = max(operaciones["fecha"].dropna())

        c1, c2 = st.columns(2)

        inicio = c1.date_input(
            "Fecha inicial",
            value=minimo,
            key="general_inicio"
        )

        fin = c2.date_input(
            "Fecha final",
            value=maximo,
            key="general_fin"
        )

        df = filtrar_fechas(operaciones, inicio, fin)

        total = df["total_recaudado"].sum()
        comisiones = df["comision"].sum()
        empresa = df["ingreso_empresa"].sum()
        viajes = df["vueltas"].sum()

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Recaudación real", dinero(total))
        c2.metric("Comisiones", dinero(comisiones))
        c3.metric("Empresa", dinero(empresa))
        c4.metric("Viajes realizados", int(viajes))

        st.divider()

        st.subheader("Ingresos por día")

        diario = (
            df.groupby("fecha", as_index=False)
            .agg(
                recaudacion=("total_recaudado", "sum"),
                comisiones=("comision", "sum"),
                empresa=("ingreso_empresa", "sum"),
                viajes=("vueltas", "sum")
            )
            .sort_values("fecha")
        )

        st.dataframe(diario, use_container_width=True, hide_index=True)

        if not diario.empty:
            st.line_chart(
                diario.set_index("fecha")[
                    ["recaudacion", "comisiones", "empresa"]
                ]
            )

        st.divider()

        st.subheader("Vehículos con mayor producción")

        if "placa" in df.columns:
            produccion = (
                df.groupby("placa", as_index=False)
                .agg(
                    recaudacion=("total_recaudado", "sum"),
                    viajes=("vueltas", "sum")
                )
                .sort_values("recaudacion", ascending=False)
            )

            mostrar_tabla(produccion)

            if not produccion.empty:
                st.success(
                    f"Vehículo con mayor recaudación: "
                    f"{produccion.iloc[0]['placa']} "
                    f"({dinero(produccion.iloc[0]['recaudacion'])})"
                )

        st.divider()

        st.subheader("Rutas con mayor producción")

        if "id_ruta" in df.columns:
            produccion_rutas = (
                df.groupby("id_ruta", as_index=False)
                .agg(
                    recaudacion=("total_recaudado", "sum"),
                    viajes=("vueltas", "sum")
                )
                .sort_values("recaudacion", ascending=False)
            )

            produccion_rutas["ruta"] = produccion_rutas[
                "id_ruta"
            ].apply(lambda x: nombre_ruta(x, rutas))

            mostrar_tabla(produccion_rutas)

        st.download_button(
            "Descargar reporte general",
            data=df.to_csv(index=False).encode("utf-8-sig"),
            file_name="reporte_general.csv",
            mime="text/csv"
        )


# =========================================================
# PRODUCCIÓN POR CHOFER
# =========================================================

elif seccion == "Producción por chofer":

    mostrar_titulo(
        "Producción por chofer",
        "Consulta viajes, ingresos y comisiones de cada conductor"
    )

    if operaciones.empty:
        st.info("No existen operaciones registradas.")

    else:
        df = operaciones.copy()

        resumen = (
            df.groupby("dni_chofer", as_index=False)
            .agg(
                operaciones=("dni_chofer", "count"),
                viajes=("vueltas", "sum"),
                recaudacion=("total_recaudado", "sum"),
                comision=("comision", "sum"),
                ingreso_empresa=("ingreso_empresa", "sum"),
                dias_trabajados=("fecha", "nunique")
            )
        )

        resumen["chofer"] = resumen["dni_chofer"].apply(
            lambda x: nombre_chofer(x, choferes)
        )

        mostrar_tabla(resumen)

        st.download_button(
            "Descargar producción de choferes",
            data=resumen.to_csv(index=False).encode("utf-8-sig"),
            file_name="produccion_choferes.csv",
            mime="text/csv"
        )


# =========================================================
# PRODUCCIÓN POR VEHÍCULO
# =========================================================

elif seccion == "Producción por vehículo":

    mostrar_titulo(
        "Producción por vehículo",
        "Identifica las unidades que generan mayor recaudación"
    )

    if operaciones.empty:
        st.info("No existen operaciones registradas.")

    else:
        resumen = (
            operaciones.groupby("placa", as_index=False)
            .agg(
                operaciones=("placa", "count"),
                viajes=("vueltas", "sum"),
                recaudacion=("total_recaudado", "sum"),
                comision=("comision", "sum"),
                ingreso_empresa=("ingreso_empresa", "sum")
            )
        )

        resumen["promedio_por_viaje"] = (
            resumen["recaudacion"] /
            resumen["viajes"].replace(0, 1)
        )

        mostrar_tabla(
            resumen.sort_values("recaudacion", ascending=False)
        )

        mejor = resumen.sort_values(
            "recaudacion", ascending=False
        ).iloc[0]

        st.success(
            f"Vehículo con mayor recaudación: {mejor['placa']} "
            f"con {dinero(mejor['recaudacion'])}"
        )


# =========================================================
# RENDIMIENTO POR RUTA
# =========================================================

elif seccion == "Rendimiento por ruta":

    mostrar_titulo(
        "Rendimiento por ruta",
        "Compara los ingresos reales de cada recorrido"
    )

    if operaciones.empty:
        st.info("No existen operaciones registradas.")

    else:
        resumen = (
            operaciones.groupby("id_ruta", as_index=False)
            .agg(
                viajes=("vueltas", "sum"),
                operaciones=("id_ruta", "count"),
                recaudacion=("total_recaudado", "sum"),
                comision=("comision", "sum"),
                ingreso_empresa=("ingreso_empresa", "sum"),
                tarifa_referencia=("tarifa", "mean")
            )
        )

        resumen["ruta"] = resumen["id_ruta"].apply(
            lambda x: nombre_ruta(x, rutas)
        )

        resumen["promedio_real_por_viaje"] = (
            resumen["recaudacion"] /
            resumen["viajes"].replace(0, 1)
        )

        mostrar_tabla(
            resumen.sort_values("recaudacion", ascending=False)
        )

        if not resumen.empty:
            mejor = resumen.sort_values(
                "recaudacion", ascending=False
            ).iloc[0]

            st.success(
                f"Ruta con mayor recaudación: {mejor['ruta']} "
                f"({dinero(mejor['recaudacion'])})"
            )


# =========================================================
# PAGOS Y COMISIONES
# =========================================================

elif seccion == "Pagos y comisiones":

    mostrar_titulo(
        "Pagos y comisiones",
        "Cálculo del 15% correspondiente a cada chofer"
    )

    if operaciones.empty:
        st.info("No existen operaciones registradas.")

    else:
        resumen = (
            operaciones.groupby("dni_chofer", as_index=False)
            .agg(
                viajes=("vueltas", "sum"),
                recaudacion_real=("total_recaudado", "sum"),
                comision_por_pagar=("comision", "sum"),
                ingreso_empresa=("ingreso_empresa", "sum")
            )
        )

        resumen["chofer"] = resumen["dni_chofer"].apply(
            lambda x: nombre_chofer(x, choferes)
        )

        mostrar_tabla(resumen)

        st.metric(
            "Total de comisiones por pagar",
            dinero(resumen["comision_por_pagar"].sum())
        )

        st.download_button(
            "Descargar pagos y comisiones",
            data=resumen.to_csv(index=False).encode("utf-8-sig"),
            file_name="pagos_comisiones.csv",
            mime="text/csv"
        )


# =========================================================
# CONFIGURACIÓN
# =========================================================

elif seccion == "Configuración":

    mostrar_titulo(
        "Configuración",
        "Información general del sistema"
    )

    st.subheader("Datos del sistema")

    st.write("**Sistema:** Gestión Vehicular")
    st.write("**Actividad:** Transporte de pasajeros")
    st.write("**Base de datos:** Supabase")
    st.write("**Interfaz:** Streamlit")
    st.write("**Comisión de chofer:** 15% de la recaudación real")

    st.divider()

    st.subheader("Tablas utilizadas")

    st.write("""
    - propietarios
    - vehiculos
    - choferes
    - rutas
    - operaciones
    """)

    st.info(
        "La recaudación estimada sirve como referencia. "
        "Los reportes y las comisiones se calculan utilizando "
        "el dinero realmente recaudado y confirmado."
    )
