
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
    .main-title {
        font-size: 30px;
        font-weight: bold;
        color: #2563EB;
    }
    .subtitle {
        color: #64748b;
        font-size: 15px;
    }
    div[data-testid="stMetric"] {
        background-color: rgba(128,128,128,0.08);
        padding: 15px;
        border-radius: 10px;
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

    st.title("🧑‍✈️ Registrar chofer")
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
    st.write("Registre el trabajo realizado por el vehículo.")

    try:
        vehiculos = listar_vehiculos()
        choferes = listar_choferes()
        rutas = listar_rutas()

        if not vehiculos or not choferes or not rutas:
            st.warning(
                "Debe registrar al menos un vehículo, un chofer "
                "y una ruta antes de registrar una operación."
            )

        else:
            with st.form("form_operacion"):

                vehiculos_dict = {
                    v["placa"]: v["placa"] for v in vehiculos
                }

                choferes_dict = {
                    f'{c["dni"]} - {c["nombres"]} {c["apellidos"]}': c["dni"]
                    for c in choferes
                }

                rutas_dict = {
                    f'{r["id_ruta"]} - {r["nombre"]}': r["id_ruta"]
                    for r in rutas
                }

                placa = st.selectbox(
                    "Vehículo",
                    list(vehiculos_dict.keys())
                )

                chofer = st.selectbox(
                    "Chofer",
                    list(choferes_dict.keys())
                )

                ruta = st.selectbox(
                    "Ruta",
                    list(rutas_dict.keys())
                )

                fecha_operacion = st.date_input(
                    "Fecha de operación",
                    value=date.today()
                )

                vueltas = st.number_input(
                    "Cantidad de vueltas",
                    min_value=1,
                    value=1,
                    step=1
                )

                tarifas = {
                    r["id_ruta"]: float(r["tarifa"])
                    for r in rutas
                }

                tarifa_actual = tarifas[rutas_dict[ruta]]
                total = vueltas * tarifa_actual

                st.info(f"Tarifa por vuelta: S/ {tarifa_actual:.2f}")
                st.success(f"Recaudación calculada: S/ {total:.2f}")

                guardar = st.form_submit_button(
                    "Registrar operación",
                    use_container_width=True
                )

                if guardar:
                    operacion = OperacionDiaria(
                        vehiculos_dict[placa],
                        choferes_dict[chofer],
                        rutas_dict[ruta],
                        fecha_operacion,
                        int(vueltas),
                        tarifa_actual,
                        total
                    )

                    registrar_operacion(operacion)
                    st.success("Operación registrada correctamente.")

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

    try:
        operaciones = listar_operaciones()
        mostrar_tabla(operaciones)

    except Exception as error:
        mostrar_error(error)


# ==========================================
# REPORTE DE RECAUDACION
# ==========================================

elif opcion == "Reporte de recaudación":

    st.title("💰 Reporte de recaudación")

    fecha_reporte = st.date_input(
        "Seleccione la fecha del reporte",
        value=date.today()
    )

    if st.button("Consultar recaudación"):
        try:
            total = calcular_recaudacion(fecha_reporte)

            st.metric(
                "Recaudación total del día",
                f"S/ {total:.2f}"
            )

            operaciones = [
                op for op in listar_operaciones()
                if str(op["fecha"]) == str(fecha_reporte)
            ]

            st.subheader("Operaciones del día")
            mostrar_tabla(operaciones)

        except Exception as error:
            mostrar_error(error)
