import streamlit as st
import pandas as pd
from datetime import date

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
    eliminar_operacion,
    calcular_recaudacion
)


# ==========================================
# CONFIGURACION GENERAL
# ==========================================

st.set_page_config(
    page_title="Sistema de Gestión Vehicular",
    page_icon="🚐",
    layout="wide"
)

st.markdown("""
<style>
    .stApp {
        background: #f5f7fb;
    }
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1450px;
    }
    .main-title {
        font-size: 32px;
        font-weight: 800;
        color: #12304a;
        letter-spacing: -0.5px;
        margin-bottom: 0.2rem;
    }
    .subtitle {
        color: #64748b;
        font-size: 15px;
    }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #102b46 0%, #174b62 100%);
    }
    [data-testid="stSidebar"] * {
        color: #f8fafc;
    }
    [data-testid="stSidebar"] hr {
        border-color: rgba(255,255,255,0.2);
    }
    div[data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        padding: 16px;
        border-radius: 14px;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }
    div.stButton > button[kind="primary"] {
        background: #087e8b;
        border: 0;
        border-radius: 10px;
        font-weight: 700;
        min-height: 44px;
    }
    div.stButton > button[kind="primary"]:hover {
        background: #066873;
        border: 0;
    }
    div[data-testid="stDataFrame"] {
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        overflow: hidden;
    }
    h1, h2, h3 {
        color: #17324d;
    }
</style>
""", unsafe_allow_html=True)


# ==========================================
# FUNCIONES AUXILIARES
# ==========================================

def mostrar_tabla(datos):
    if datos:
        st.dataframe(
            pd.DataFrame(datos),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Todavía no hay registros disponibles.")


def mostrar_error(error):
    st.error(f"No se pudo completar la operación: {error}")


def obtener_opciones(datos, campo):
    return [registro[campo] for registro in datos]


# ==========================================
# BARRA LATERAL
# ==========================================

with st.sidebar:
    st.title("🚐 GESTIÓN VEHICULAR")
    st.caption("Sistema de administración de combis")
    st.divider()

    opcion = st.radio(
        "MENÚ PRINCIPAL",
        [
            "Inicio",
            "Registrar propietario",
            "Registrar vehículo",
            "Registrar chofer",
            "Registrar ruta",
            "Registrar operación diaria",
            "Consultar registros",
            "Actualizar registros",
            "Eliminar registros",
            "Historial de operaciones",
            "Reporte de recaudación"
        ]
    )

    st.divider()
    st.caption("Sistema conectado a Supabase")


# ==========================================
# INICIO
# ==========================================

if opcion == "Inicio":

    st.markdown(
        '<p class="main-title">SISTEMA DE GESTIÓN VEHICULAR 🚐</p>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<p class="subtitle">Panel principal de administración de transporte</p>',
        unsafe_allow_html=True
    )

    st.divider()

    try:
        propietarios = listar_propietarios()
        vehiculos = listar_vehiculos()
        choferes = listar_choferes()
        rutas = listar_rutas()
        operaciones = listar_operaciones()

        col1, col2, col3 = st.columns(3)

        col1.metric("Propietarios", len(propietarios))
        col2.metric("Vehículos", len(vehiculos))
        col3.metric("Choferes", len(choferes))

        col4, col5 = st.columns(2)

        col4.metric("Rutas registradas", len(rutas))
        col5.metric("Operaciones registradas", len(operaciones))

        st.divider()
        st.subheader("Bienvenido al sistema")

        st.write(
            "Desde este panel puedes administrar propietarios, "
            "vehículos, choferes, rutas y operaciones diarias."
        )

        st.info(
            "Selecciona una opción del menú lateral para comenzar."
        )

    except Exception as error:
        mostrar_error(error)


# ==========================================
# REGISTRAR PROPIETARIO
# ==========================================

elif opcion == "Registrar propietario":

    st.title("👤 Registrar propietario")
    st.write("Ingrese los datos del nuevo propietario.")

    with st.form("form_propietario"):

        dni = st.text_input("DNI")
        nombres = st.text_input("Nombres")
        apellidos = st.text_input("Apellidos")
        telefono = st.text_input("Teléfono")

        guardar = st.form_submit_button(
            "Registrar propietario",
            use_container_width=True
        )

        if guardar:
            if not all([dni, nombres, apellidos, telefono]):
                st.warning("Complete todos los campos.")
            elif not dni.isdigit() or len(dni) != 8:
                st.warning("El DNI debe contener 8 números.")
            else:
                try:
                    propietario = Propietario(
                        dni, nombres, apellidos, telefono
                    )

                    registrar_propietario(propietario)
                    st.success("Propietario registrado correctamente.")

                except Exception as error:
                    mostrar_error(error)


# ==========================================
# REGISTRAR VEHICULO
# ==========================================

elif opcion == "Registrar vehículo":

    st.title("🚐 Registrar vehículo")
    st.write("Ingrese los datos del vehículo.")

    try:
        propietarios = listar_propietarios()

        if not propietarios:
            st.warning(
                "Primero debe registrar un propietario."
            )
        else:
            with st.form("form_vehiculo"):

                placa = st.text_input("Placa")
                marca = st.text_input("Marca")
                modelo = st.text_input("Modelo")

                tipo = st.selectbox(
                    "Tipo de vehículo",
                    ["Combi", "Minibús", "Bus", "Otro"]
                )

                anio = st.number_input(
                    "Año de fabricación",
                    min_value=1950,
                    max_value=2100,
                    value=2020,
                    step=1
                )

                propietarios_dict = {
                    f"{p['dni']} - {p['nombres']} {p['apellidos']}": p["dni"]
                    for p in propietarios
                }

                propietario_seleccionado = st.selectbox(
                    "Propietario",
                    list(propietarios_dict.keys())
                )

                guardar = st.form_submit_button(
                    "Registrar vehículo",
                    use_container_width=True
                )

                if guardar:
                    if not placa or not marca or not modelo:
                        st.warning("Complete todos los campos.")
                    else:
                        vehiculo = Vehiculo(
                            placa.upper(),
                            marca,
                            modelo,
                            tipo,
                            int(anio),
                            propietarios_dict[propietario_seleccionado]
                        )

                        registrar_vehiculo(vehiculo)
                        st.success("Vehículo registrado correctamente.")

    except Exception as error:
        mostrar_error(error)


# ==========================================
# REGISTRAR CHOFER
# ==========================================

elif opcion == "Registrar chofer":

    st.title("👤 Registrar chofer")
    st.write("Ingrese los datos del conductor.")

    with st.form("form_chofer"):

        dni = st.text_input("DNI")
        nombres = st.text_input("Nombres")
        apellidos = st.text_input("Apellidos")
        telefono = st.text_input("Teléfono")
        licencia = st.text_input("Número de licencia")

        guardar = st.form_submit_button(
            "Registrar chofer",
            use_container_width=True
        )

        if guardar:
            if not all([dni, nombres, apellidos, telefono, licencia]):
                st.warning("Complete todos los campos.")
            elif not dni.isdigit() or len(dni) != 8:
                st.warning("El DNI debe contener 8 números.")
            else:
                try:
                    chofer = Chofer(
                        dni, nombres, apellidos, telefono, licencia
                    )

                    registrar_chofer(chofer)
                    st.success("Chofer registrado correctamente.")

                except Exception as error:
                    mostrar_error(error)


# ==========================================
# REGISTRAR RUTA
# ==========================================

elif opcion == "Registrar ruta":

    st.title("🛣️ Registrar ruta")
    st.write("Ingrese la información de la ruta.")

    with st.form("form_ruta"):

        nombre = st.text_input("Nombre de la ruta")
        punto_partida = st.text_input("Punto de partida")
        destino = st.text_input("Destino")
        tarifa = st.number_input(
            "Tarifa por vuelta (S/)",
            min_value=0.0,
            step=0.5
        )

        guardar = st.form_submit_button(
            "Registrar ruta",
            use_container_width=True
        )

        if guardar:
            if not nombre or not punto_partida or not destino:
                st.warning("Complete todos los campos.")
            elif tarifa <= 0:
                st.warning("La tarifa debe ser mayor que cero.")
            else:
                try:
                    ruta = Ruta(
                        nombre,
                        punto_partida,
                        destino,
                        tarifa
                    )

                    registrar_ruta(ruta)
                    st.success("Ruta registrada correctamente.")

                except Exception as error:
                    mostrar_error(error)


# ==========================================
# REGISTRAR OPERACION DIARIA
# ==========================================

elif opcion == "Registrar operación diaria":

    st.title("📋 Registrar operación diaria")
    st.caption("Registre las vueltas realizadas y el dinero realmente recaudado.")

    try:
        vehiculos = listar_vehiculos()
        choferes = listar_choferes()
        rutas = listar_rutas()

        if not vehiculos or not choferes or not rutas:
            st.warning(
                "Antes de registrar una operación, debe tener al menos "
                "un vehículo, un chofer y una ruta registrados."
            )
        else:
            vehiculos_dict = {
                f'{v["placa"]}': v["placa"] for v in vehiculos
            }
            choferes_dict = {
                f'{c["dni"]} - {c["nombres"]} {c["apellidos"]}': c["dni"]
                for c in choferes
            }
            rutas_dict = {
                f'{r["id_ruta"]} - {r["nombre"]} '
                f'({r["punto_partida"]} → {r["destino"]})': r["id_ruta"]
                for r in rutas
            }

            st.subheader("1. Datos de la operación")
            col1, col2 = st.columns(2)

            with col1:
                placa_label = st.selectbox(
                    "Vehículo / placa",
                    list(vehiculos_dict.keys()),
                    key="operacion_placa"
                )
                chofer_label = st.selectbox(
                    "Chofer responsable",
                    list(choferes_dict.keys()),
                    key="operacion_chofer"
                )

            with col2:
                ruta_label = st.selectbox(
                    "Ruta realizada",
                    list(rutas_dict.keys()),
                    key="operacion_ruta"
                )
                fecha_operacion = st.date_input(
                    "Fecha de operación",
                    value=date.today(),
                    key="operacion_fecha"
                )

            ruta_id = rutas_dict[ruta_label]
            ruta_seleccionada = next(
                r for r in rutas if r["id_ruta"] == ruta_id
            )
            tarifa_por_vuelta = float(ruta_seleccionada["tarifa"])

            st.subheader("2. Vueltas y recaudación")
            col3, col4 = st.columns(2)

            with col3:
                vueltas = st.number_input(
                    "Cantidad de vueltas realizadas",
                    min_value=1,
                    value=1,
                    step=1,
                    key="operacion_vueltas"
                )

            total_esperado = float(vueltas) * tarifa_por_vuelta

            with col4:
                st.metric(
                    "Tarifa registrada por vuelta",
                    f"S/ {tarifa_por_vuelta:,.2f}"
                )

            st.info(
                f"**Cálculo automático:** {int(vueltas)} vuelta(s) × "
                f"S/ {tarifa_por_vuelta:,.2f} = **S/ {total_esperado:,.2f}**. "
                "El cálculo se actualiza al cambiar las vueltas."
            )

            usar_tarifa_calculada = st.checkbox(
                "Confirmo que se recaudó el monto calculado",
                value=True,
                key="operacion_confirmar_tarifa"
            )

            if usar_tarifa_calculada:
                total_recaudado = total_esperado
                st.success(
                    f"Monto que se guardará: S/ {total_recaudado:,.2f}"
                )
            else:
                st.warning(
                    "El monto real fue diferente. Escriba cuánto dinero "
                    "se recaudó en total durante estas vueltas."
                )
                total_recaudado = st.number_input(
                    "Monto realmente recaudado (S/)",
                    min_value=0.0,
                    value=float(total_esperado),
                    step=1.0,
                    key=f"operacion_monto_real_{ruta_id}_{int(vueltas)}"
                )
                diferencia = total_recaudado - total_esperado
                st.metric(
                    "Diferencia frente al cálculo",
                    f"S/ {diferencia:,.2f}"
                )

            st.subheader("3. Responsable del registro")
            registrado_por = st.text_input(
                "Nombre de quien registra esta operación",
                placeholder="Ejemplo: Administrador o encargado"
            )

            st.divider()
            if st.button(
                "💾 Registrar operación diaria",
                type="primary",
                use_container_width=True
            ):
                if not registrado_por.strip():
                    st.warning("Escriba el nombre de quien registra la operación.")
                elif total_recaudado < 0:
                    st.warning("El monto recaudado no puede ser negativo.")
                else:
                    operacion = OperacionDiaria(
                        placa=vehiculos_dict[placa_label],
                        dni_chofer=choferes_dict[chofer_label],
                        id_ruta=ruta_id,
                        fecha=fecha_operacion,
                        vueltas=int(vueltas),
                        tarifa=tarifa_por_vuelta,
                        total_recaudado=float(total_recaudado),
                        registrado_por=registrado_por.strip()
                    )
                    registrar_operacion(operacion)
                    st.success(
                        "Operación registrada correctamente. "
                        f"Se guardó una recaudación de S/ {total_recaudado:,.2f}."
                    )

    except Exception as error:
        mostrar_error(error)
 # ==========================================
# CONSULTAR REGISTROS
# ==========================================

elif opcion == "Consultar registros":

    st.title("🔎 Consultar registros")

    tipo = st.selectbox(
        "Seleccione qué desea consultar",
        [
            "Propietarios",
            "Vehículos",
            "Choferes",
            "Rutas"
        ]
    )

    try:
        if tipo == "Propietarios":
            mostrar_tabla(listar_propietarios())

        elif tipo == "Vehículos":
            mostrar_tabla(listar_vehiculos())

        elif tipo == "Choferes":
            mostrar_tabla(listar_choferes())

        elif tipo == "Rutas":
            mostrar_tabla(listar_rutas())

    except Exception as error:
        mostrar_error(error)


# ==========================================
# ACTUALIZAR REGISTROS
# ==========================================

elif opcion == "Actualizar registros":

    st.title("✏️ Actualizar registros")

    tipo = st.selectbox(
        "Seleccione el tipo de registro",
        ["Propietario", "Vehículo", "Chofer", "Ruta"]
    )

    try:

        if tipo == "Propietario":

            datos = listar_propietarios()

            if not datos:
                st.info("No hay propietarios registrados.")
            else:
                dni = st.selectbox(
                    "Seleccione el DNI",
                    obtener_opciones(datos, "dni")
                )

                actual = next(p for p in datos if p["dni"] == dni)

                with st.form("actualizar_propietario"):
                    nombres = st.text_input(
                        "Nombres", value=actual["nombres"]
                    )
                    apellidos = st.text_input(
                        "Apellidos", value=actual["apellidos"]
                    )
                    telefono = st.text_input(
                        "Teléfono", value=actual["telefono"]
                    )

                    guardar = st.form_submit_button("Guardar cambios")

                    if guardar:
                        actualizar_propietario(
                            dni, nombres, apellidos, telefono
                        )
                        st.success("Propietario actualizado.")

        elif tipo == "Vehículo":

            datos = listar_vehiculos()

            if not datos:
                st.info("No hay vehículos registrados.")
            else:
                placa = st.selectbox(
                    "Seleccione la placa",
                    obtener_opciones(datos, "placa")
                )

                actual = next(v for v in datos if v["placa"] == placa)

                with st.form("actualizar_vehiculo"):
                    marca = st.text_input("Marca", value=actual["marca"])
                    modelo = st.text_input("Modelo", value=actual["modelo"])
                    tipo_vehiculo = st.text_input(
                        "Tipo", value=actual["tipo"]
                    )
                    anio = st.number_input(
                        "Año",
                        min_value=1950,
                        max_value=2100,
                        value=int(actual["anio"])
                    )

                    guardar = st.form_submit_button("Guardar cambios")

                    if guardar:
                        actualizar_vehiculo(
                            placa, marca, modelo,
                            tipo_vehiculo, int(anio)
                        )
                        st.success("Vehículo actualizado.")

        elif tipo == "Chofer":

            datos = listar_choferes()

            if not datos:
                st.info("No hay choferes registrados.")
            else:
                dni = st.selectbox(
                    "Seleccione el DNI",
                    obtener_opciones(datos, "dni")
                )

                actual = next(c for c in datos if c["dni"] == dni)

                with st.form("actualizar_chofer"):
                    nombres = st.text_input(
                        "Nombres", value=actual["nombres"]
                    )
                    apellidos = st.text_input(
                        "Apellidos", value=actual["apellidos"]
                    )
                    telefono = st.text_input(
                        "Teléfono", value=actual["telefono"]
                    )
                    licencia = st.text_input(
                        "Licencia", value=actual["licencia"]
                    )

                    guardar = st.form_submit_button("Guardar cambios")

                    if guardar:
                        actualizar_chofer(
                            dni, nombres, apellidos,
                            telefono, licencia
                        )
                        st.success("Chofer actualizado.")

        elif tipo == "Ruta":

            datos = listar_rutas()

            if not datos:
                st.info("No hay rutas registradas.")
            else:
                ids = obtener_opciones(datos, "id_ruta")
                id_ruta = st.selectbox("Seleccione la ruta", ids)

                actual = next(
                    r for r in datos if r["id_ruta"] == id_ruta
                )

                with st.form("actualizar_ruta"):
                    nombre = st.text_input(
                        "Nombre", value=actual["nombre"]
                    )
                    partida = st.text_input(
                        "Punto de partida",
                        value=actual["punto_partida"]
                    )
                    destino = st.text_input(
                        "Destino", value=actual["destino"]
                    )
                    tarifa = st.number_input(
                        "Tarifa",
                        min_value=0.0,
                        value=float(actual["tarifa"])
                    )

                    guardar = st.form_submit_button("Guardar cambios")

                    if guardar:
                        actualizar_ruta(
                            id_ruta, nombre, partida, destino, tarifa
                        )
                        st.success("Ruta actualizada.")

    except Exception as error:
        mostrar_error(error)


# ==========================================
# ELIMINAR REGISTROS
# ==========================================

elif opcion == "Eliminar registros":

    st.title("🗑️ Eliminar registros")

    st.warning(
        "Atención: esta acción elimina información de la base de datos."
    )

    tipo = st.selectbox(
        "Seleccione el tipo de registro",
        [
            "Propietario",
            "Vehículo",
            "Chofer",
            "Ruta",
            "Operación"
        ]
    )

    try:

        if tipo == "Propietario":
            datos = listar_propietarios()

            if datos:
                dni = st.selectbox(
                    "DNI del propietario",
                    obtener_opciones(datos, "dni")
                )

                if st.button("Eliminar propietario"):
                    if eliminar_propietario(dni):
                        st.success("Propietario eliminado.")
                    else:
                        st.warning("No se encontró el propietario.")
            else:
                st.info("No hay propietarios registrados.")

        elif tipo == "Vehículo":
            datos = listar_vehiculos()

            if datos:
                placa = st.selectbox(
                    "Placa del vehículo",
                    obtener_opciones(datos, "placa")
                )

                if st.button("Eliminar vehículo"):
                    if eliminar_vehiculo(placa):
                        st.success("Vehículo eliminado.")
                    else:
                        st.warning("No se encontró el vehículo.")
            else:
                st.info("No hay vehículos registrados.")

        elif tipo == "Chofer":
            datos = listar_choferes()

            if datos:
                dni = st.selectbox(
                    "DNI del chofer",
                    obtener_opciones(datos, "dni")
                )

                if st.button("Eliminar chofer"):
                    if eliminar_chofer(dni):
                        st.success("Chofer eliminado.")
                    else:
                        st.warning("No se encontró el chofer.")
            else:
                st.info("No hay choferes registrados.")

        elif tipo == "Ruta":
            datos = listar_rutas()

            if datos:
                id_ruta = st.selectbox(
                    "ID de la ruta",
                    obtener_opciones(datos, "id_ruta")
                )

                if st.button("Eliminar ruta"):
                    if eliminar_ruta(id_ruta):
                        st.success("Ruta eliminada.")
                    else:
                        st.warning("No se encontró la ruta.")
            else:
                st.info("No hay rutas registradas.")

        elif tipo == "Operación":
            datos = listar_operaciones()

            if datos:
                ids = obtener_opciones(datos, "id_operacion")
                id_operacion = st.selectbox(
                    "ID de la operación",
                    ids
                )

                if st.button("Eliminar operación"):
                    if eliminar_operacion(id_operacion):
                        st.success("Operación eliminada.")
                    else:
                        st.warning("No se encontró la operación.")
            else:
                st.info("No hay operaciones registradas.")

    except Exception as error:
        mostrar_error(error)


# ==========================================
# HISTORIAL DE OPERACIONES
# ==========================================

elif opcion == "Historial de operaciones":

    st.title("📚 Historial de operaciones")
    st.caption("Consulte las operaciones registradas en la base de datos.")

    try:
        operaciones = listar_operaciones()
        if operaciones:
            df_historial = pd.DataFrame(operaciones)
            columnas = [
                c for c in [
                    "id_operacion", "fecha", "placa", "dni_chofer",
                    "id_ruta", "vueltas", "tarifa", "total_recaudado",
                    "registrado_por"
                ] if c in df_historial.columns
            ]
            st.dataframe(
                df_historial[columnas],
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("Todavía no hay operaciones registradas.")

    except Exception as error:
        mostrar_error(error)
        
 # ==========================================
# REPORTE DE RECAUDACION
# ==========================================

elif opcion == "Reporte de recaudación":

    PORCENTAJE_CHOFER = 0.15

    st.title("📊 Reportes de recaudación")
    st.caption(
        "Resumen diario de ingresos, trabajo por chofer y rendimiento de rutas."
    )

    fecha_reporte = st.date_input(
        "Seleccione el día que desea consultar",
        value=date.today(),
        key="fecha_reporte"
    )

    try:
        todas_operaciones = listar_operaciones()
        choferes = listar_choferes()
        rutas = listar_rutas()

        operaciones_dia = [
            op for op in todas_operaciones
            if str(op.get("fecha", ""))[:10] == str(fecha_reporte)
        ]

        if not operaciones_dia:
            st.info("No hay operaciones registradas para esta fecha.")
        else:
            total_recaudado = sum(
                float(op.get("total_recaudado") or 0)
                for op in operaciones_dia
            )
            total_vueltas = sum(
                int(op.get("vueltas") or 0)
                for op in operaciones_dia
            )
            comision_total = total_recaudado * PORCENTAJE_CHOFER
            cantidad_choferes = len({
                op.get("dni_chofer") for op in operaciones_dia
            })
            promedio_por_vuelta = (
                total_recaudado / total_vueltas if total_vueltas else 0
            )

            st.subheader("Resumen del día")
            c1, c2, c3 = st.columns(3)
            c1.metric("Recaudación total", f"S/ {total_recaudado:,.2f}")
            c2.metric("Vueltas realizadas", f"{total_vueltas:,}")
            c3.metric("Choferes con actividad", cantidad_choferes)

            c4, c5, c6 = st.columns(3)
            c4.metric(
                "Comisión total de choferes (15%)",
                f"S/ {comision_total:,.2f}"
            )
            c5.metric(
                "Promedio recaudado por vuelta",
                f"S/ {promedio_por_vuelta:,.2f}"
            )
            c6.metric("Operaciones registradas", len(operaciones_dia))

            st.caption(
                "La comisión se calcula aplicando el 15% al dinero realmente "
                "recaudado en cada operación, no al monto esperado."
            )

            # Reporte agrupado por chofer.
            nombres_choferes = {
                c["dni"]: f'{c.get("nombres", "")} {c.get("apellidos", "")}'.strip()
                for c in choferes
            }
            resumen_choferes = {}

            for op in operaciones_dia:
                dni = op.get("dni_chofer", "Sin DNI")

                if dni not in resumen_choferes:
                    resumen_choferes[dni] = {
                        "Chofer": nombres_choferes.get(
                            dni, "Chofer no encontrado"
                        ),
                        "DNI": dni,
                        "Vueltas": 0,
                        "Recaudación (S/)": 0.0,
                    }

                resumen_choferes[dni]["Vueltas"] += int(
                    op.get("vueltas") or 0
                )
                resumen_choferes[dni]["Recaudación (S/)"] += float(
                    op.get("total_recaudado") or 0
                )

            filas_choferes = []

            for fila in resumen_choferes.values():
                recaudacion = fila["Recaudación (S/)"]

                filas_choferes.append({
                    **fila,
                    "Comisión 15% (S/)": round(
                        recaudacion * PORCENTAJE_CHOFER, 2
                    )
                })

            st.subheader("Recaudación y comisión por chofer")
            st.dataframe(
                pd.DataFrame(filas_choferes).sort_values(
                    by="Recaudación (S/)", ascending=False
                ),
                use_container_width=True,
                hide_index=True
            )

            # Rendimiento por ruta.
            nombres_rutas = {
                r["id_ruta"]: (
                    f'{r.get("nombre", "")} '
                    f'({r.get("punto_partida", "")} → {r.get("destino", "")})'
                )
                for r in rutas
            }
            resumen_rutas = {}

            for op in operaciones_dia:
                rid = op.get("id_ruta")

                if rid not in resumen_rutas:
                    resumen_rutas[rid] = {
                        "Ruta": nombres_rutas.get(rid, f"Ruta {rid}"),
                        "Vueltas": 0,
                        "Recaudación (S/)": 0.0
                    }

                resumen_rutas[rid]["Vueltas"] += int(
                    op.get("vueltas") or 0
                )
                resumen_rutas[rid]["Recaudación (S/)"] += float(
                    op.get("total_recaudado") or 0
                )

            st.subheader("Rendimiento por ruta")
            df_rutas = pd.DataFrame(list(resumen_rutas.values()))

            st.dataframe(
                df_rutas.sort_values(
                    by="Recaudación (S/)", ascending=False
                ),
                use_container_width=True,
                hide_index=True
            )

            mejor_ruta = df_rutas.sort_values(
                by="Recaudación (S/)", ascending=False
            ).iloc[0]

            st.success(
                f"Ruta con mayor recaudación del día: **{mejor_ruta['Ruta']}** "
                f"con **S/ {mejor_ruta['Recaudación (S/)']:,.2f}**."
            )

            # Detalle de las operaciones del día.
            st.subheader("Detalle de operaciones del día")
            filas_detalle = []

            for op in operaciones_dia:
                dni = op.get("dni_chofer")

                filas_detalle.append({
                    "ID": op.get("id_operacion"),
                    "Fecha": op.get("fecha"),
                    "Vehículo": op.get("placa"),
                    "Chofer": nombres_choferes.get(dni, dni),
                    "Ruta": nombres_rutas.get(
                        op.get("id_ruta"), f'Ruta {op.get("id_ruta")}'
                    ),
                    "Vueltas": op.get("vueltas"),
                    "Tarifa/vuelta (S/)": op.get("tarifa"),
                    "Recaudado (S/)": op.get("total_recaudado"),
                    "Comisión 15% (S/)": round(
                        float(op.get("total_recaudado") or 0)
                        * PORCENTAJE_CHOFER, 2
                    ),
                    "Registrado por": op.get("registrado_por") or "No disponible"
                })

            st.dataframe(
                pd.DataFrame(filas_detalle),
                use_container_width=True,
                hide_index=True
            )

    except Exception as error:
        mostrar_error(error)
                  
