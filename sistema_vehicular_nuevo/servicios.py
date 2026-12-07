
import streamlit as st
from supabase import create_client, Client

from modelos import (
    Propietario,
    Vehiculo,
    Chofer,
    Ruta,
    OperacionDiaria
)


# =====================================
# CONEXIÓN CON SUPABASE
# =====================================

# PEGA AQUÍ TU URL Y TU KEY DE SUPABASE
SUPABASE_URL = "https://toehvavmpiakbljrewyf.supabase.co"
SUPABASE_KEY = "sb_publishable_9lUx5JuuMXknK6xP4d1B6A_HcIi3Ex8"

# Si no colocaste las credenciales directamente,
# intenta leerlas desde los secretos de Streamlit.
if not SUPABASE_URL.startswith("https://"):
    SUPABASE_URL = str(
        st.secrets.get("SUPABASE_URL", "")
    ).strip()

if not SUPABASE_KEY or SUPABASE_KEY == "PEGA_AQUI_TU_KEY":
    SUPABASE_KEY = str(
        st.secrets.get("SUPABASE_KEY", "")
    ).strip()

if not SUPABASE_URL or not SUPABASE_KEY:
    raise RuntimeError(
        "Falta configurar SUPABASE_URL y SUPABASE_KEY."
    )

supabase: Client = create_client(
    SUPABASE_URL.strip(),
    SUPABASE_KEY.strip()
)


# =====================================
# FUNCIONES GENERALES
# =====================================

def listar_registros(tabla):
    respuesta = (
        supabase.table(tabla)
        .select("*")
        .execute()
    )
    return respuesta.data or []


def buscar_registro(tabla, campo, valor):
    respuesta = (
        supabase.table(tabla)
        .select("*")
        .eq(campo, valor)
        .limit(1)
        .execute()
    )
    return respuesta.data[0] if respuesta.data else None


def eliminar_con_validacion(
    tabla,
    campo,
    valor,
    tabla_relacionada=None,
    campo_relacionado=None,
    nombre="registro"
):
    if tabla_relacionada and campo_relacionado:
        relacionados = (
            supabase.table(tabla_relacionada)
            .select(campo_relacionado)
            .eq(campo_relacionado, valor)
            .limit(1)
            .execute()
        )

        if relacionados.data:
            raise ValueError(
                f"No se puede eliminar este {nombre} porque "
                f"tiene registros relacionados en "
                f"'{tabla_relacionada}'. Se debe conservar "
                "el historial de operaciones."
            )

    respuesta = (
        supabase.table(tabla)
        .delete()
        .eq(campo, valor)
        .execute()
    )
    return bool(respuesta.data)


# =====================================
# PROPIETARIOS
# =====================================

def registrar_propietario(propietario: Propietario):
    existente = buscar_registro(
        "propietarios", "dni", propietario.dni
    )

    if existente:
        raise ValueError(
            "Ya existe un propietario con ese DNI."
        )

    respuesta = (
        supabase.table("propietarios")
        .insert(propietario.to_dict())
        .execute()
    )
    return respuesta.data[0] if respuesta.data else None


def listar_propietarios():
    return listar_registros("propietarios")


def buscar_propietario_por_dni(dni):
    return buscar_registro("propietarios", "dni", dni)


def actualizar_propietario(
    dni, nombres, apellidos, telefono
):
    cambios = {
        "nombres": nombres,
        "apellidos": apellidos,
        "telefono": telefono
    }

    respuesta = (
        supabase.table("propietarios")
        .update(cambios)
        .eq("dni", dni)
        .execute()
    )
    return respuesta.data


def eliminar_propietario(dni):
    return eliminar_con_validacion(
        "propietarios",
        "dni",
        dni,
        "vehiculos",
        "dni_propietario",
        "propietario"
    )


# =====================================
# VEHÍCULOS
# =====================================

def registrar_vehiculo(vehiculo: Vehiculo):
    existente = buscar_registro(
        "vehiculos", "placa", vehiculo.placa
    )

    if existente:
        raise ValueError(
            "Ya existe un vehículo con esa placa."
        )

    respuesta = (
        supabase.table("vehiculos")
        .insert(vehiculo.to_dict())
        .execute()
    )
    return respuesta.data[0] if respuesta.data else None


def listar_vehiculos():
    return listar_registros("vehiculos")


def buscar_vehiculo_por_placa(placa):
    return buscar_registro("vehiculos", "placa", placa)


def actualizar_vehiculo(
    placa, marca, modelo, tipo, anio
):
    cambios = {
        "marca": marca,
        "modelo": modelo,
        "tipo": tipo,
        "anio": int(anio)
    }

    respuesta = (
        supabase.table("vehiculos")
        .update(cambios)
        .eq("placa", placa)
        .execute()
    )
    return respuesta.data


def eliminar_vehiculo(placa):
    return eliminar_con_validacion(
        "vehiculos",
        "placa",
        placa,
        "operaciones",
        "placa",
        "vehículo"
    )


# =====================================
# CHOFERES
# =====================================

def registrar_chofer(chofer: Chofer):
    existente = buscar_registro(
        "choferes", "dni", chofer.dni
    )

    if existente:
        raise ValueError(
            "Ya existe un chofer con ese DNI."
        )

    respuesta = (
        supabase.table("choferes")
        .insert(chofer.to_dict())
        .execute()
    )
    return respuesta.data[0] if respuesta.data else None


def listar_choferes():
    return listar_registros("choferes")


def buscar_chofer_por_dni(dni):
    return buscar_registro("choferes", "dni", dni)


def actualizar_chofer(
    dni, nombres, apellidos, telefono, licencia
):
    cambios = {
        "nombres": nombres,
        "apellidos": apellidos,
        "telefono": telefono,
        "licencia": licencia
    }

    respuesta = (
        supabase.table("choferes")
        .update(cambios)
        .eq("dni", dni)
        .execute()
    )
    return respuesta.data


def eliminar_chofer(dni):
    return eliminar_con_validacion(
        "choferes",
        "dni",
        dni,
        "operaciones",
        "dni_chofer",
        "chofer"
    )


# =====================================
# RUTAS
# =====================================

def registrar_ruta(ruta: Ruta):
    respuesta = (
        supabase.table("rutas")
        .insert(ruta.to_dict())
        .execute()
    )
    return respuesta.data[0] if respuesta.data else None


def listar_rutas():
    return listar_registros("rutas")


def buscar_ruta_por_id(id_ruta):
    return buscar_registro(
        "rutas", "id_ruta", id_ruta
    )


def actualizar_ruta(
    id_ruta, nombre, punto_partida, destino, tarifa
):
    cambios = {
        "nombre": nombre,
        "punto_partida": punto_partida,
        "destino": destino,
        "tarifa": float(tarifa)
    }

    respuesta = (
        supabase.table("rutas")
        .update(cambios)
        .eq("id_ruta", id_ruta)
        .execute()
    )
    return respuesta.data


def eliminar_ruta(id_ruta):
    return eliminar_con_validacion(
        "rutas",
        "id_ruta",
        id_ruta,
        "operaciones",
        "id_ruta",
        "ruta"
    )


# =====================================
# OPERACIONES DIARIAS
# =====================================

def registrar_operacion(operacion: OperacionDiaria):
    if operacion.vueltas < 1:
        raise ValueError(
            "La cantidad de vueltas debe ser como mínimo 1."
        )

    if operacion.total_recaudado < 0:
        raise ValueError(
            "La recaudación no puede ser negativa."
        )

    respuesta = (
        supabase.table("operaciones")
        .insert(operacion.to_dict())
        .execute()
    )
    return respuesta.data[0] if respuesta.data else None


def listar_operaciones():
    return listar_registros("operaciones")


def buscar_operaciones_por_fecha(fecha):
    respuesta = (
        supabase.table("operaciones")
        .select("*")
        .eq("fecha", str(fecha))
        .execute()
    )
    return respuesta.data or []


def eliminar_operacion(id_operacion):
    respuesta = (
        supabase.table("operaciones")
        .delete()
        .eq("id_operacion", id_operacion)
        .execute()
    )
    return bool(respuesta.data)


# =====================================
# REPORTE DE RECAUDACIÓN
# =====================================

def calcular_recaudacion(fecha):
    operaciones = buscar_operaciones_por_fecha(fecha)

    total = sum(
        float(op.get("total_recaudado") or 0)
        for op in operaciones
    )

    return total
