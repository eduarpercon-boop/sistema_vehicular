
from supabase import create_client, Client

from modelos import (
    Propietario,
    Vehiculo,
    Chofer,
    Ruta,
    OperacionDiaria
)

# =====================================
# CONEXION CON SUPABASE
# =====================================

SUPABASE_URL = "https://toehvavmpiakbljrewyf.supabase.co"

# Coloca aquí tu clave publishable actual.
SUPABASE_KEY = "sb_publishable_9lUx5JuuMXknK6xP4d1B6A_HcIi3Ex8"

supabase: Client = create_client(
    SUPABASE_URL.strip(),
    SUPABASE_KEY.strip()
)

# =====================================
# FUNCIONES GENERALES
# =====================================

def listar_registros(tabla):
    respuesta = supabase.table(tabla).select("*").execute()
    return respuesta.data


# =====================================
# PROPIETARIOS
# =====================================

def registrar_propietario(propietario: Propietario):
    existente = (
        supabase.table("propietarios")
        .select("dni")
        .eq("dni", propietario.dni)
        .execute()
    )

    if existente.data:
        raise ValueError("Ya existe un propietario con ese DNI.")

    respuesta = (
        supabase.table("propietarios")
        .insert(propietario.to_dict())
        .execute()
    )

    return respuesta.data[0]


def listar_propietarios():
    return listar_registros("propietarios")


def buscar_propietario_por_dni(dni):
    respuesta = (
        supabase.table("propietarios")
        .select("*")
        .eq("dni", dni)
        .execute()
    )

    return respuesta.data[0] if respuesta.data else None


def actualizar_propietario(dni, nombres, apellidos, telefono):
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
    respuesta = (
        supabase.table("propietarios")
        .delete()
        .eq("dni", dni)
        .execute()
    )

    return bool(respuesta.data)


# =====================================
# VEHICULOS
# =====================================

def registrar_vehiculo(vehiculo: Vehiculo):
    existente = (
        supabase.table("vehiculos")
        .select("placa")
        .eq("placa", vehiculo.placa)
        .execute()
    )

    if existente.data:
        raise ValueError("Ya existe un vehículo con esa placa.")

    respuesta = (
        supabase.table("vehiculos")
        .insert(vehiculo.to_dict())
        .execute()
    )

    return respuesta.data[0]


def listar_vehiculos():
    return listar_registros("vehiculos")


def buscar_vehiculo_por_placa(placa):
    respuesta = (
        supabase.table("vehiculos")
        .select("*")
        .eq("placa", placa)
        .execute()
    )

    return respuesta.data[0] if respuesta.data else None


def actualizar_vehiculo(placa, marca, modelo, tipo, anio):
    cambios = {
        "marca": marca,
        "modelo": modelo,
        "tipo": tipo,
        "anio": anio
    }

    respuesta = (
        supabase.table("vehiculos")
        .update(cambios)
        .eq("placa", placa)
        .execute()
    )

    return respuesta.data


def eliminar_vehiculo(placa):
    respuesta = (
        supabase.table("vehiculos")
        .delete()
        .eq("placa", placa)
        .execute()
    )

    return bool(respuesta.data)


# =====================================
# CHOFERES
# =====================================

def registrar_chofer(chofer: Chofer):
    existente = (
        supabase.table("choferes")
        .select("dni")
        .eq("dni", chofer.dni)
        .execute()
    )

    if existente.data:
        raise ValueError("Ya existe un chofer con ese DNI.")

    respuesta = (
        supabase.table("choferes")
        .insert(chofer.to_dict())
        .execute()
    )

    return respuesta.data[0]


def listar_choferes():
    return listar_registros("choferes")


def buscar_chofer_por_dni(dni):
    respuesta = (
        supabase.table("choferes")
        .select("*")
        .eq("dni", dni)
        .execute()
    )

    return respuesta.data[0] if respuesta.data else None


def actualizar_chofer(dni, nombres, apellidos, telefono, licencia):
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
    respuesta = (
        supabase.table("choferes")
        .delete()
        .eq("dni", dni)
        .execute()
    )

    return bool(respuesta.data)


# =====================================
# RUTAS
# =====================================

def registrar_ruta(ruta: Ruta):
    respuesta = (
        supabase.table("rutas")
        .insert(ruta.to_dict())
        .execute()
    )

    return respuesta.data[0]


def listar_rutas():
    return listar_registros("rutas")


def buscar_ruta_por_id(id_ruta):
    respuesta = (
        supabase.table("rutas")
        .select("*")
        .eq("id_ruta", id_ruta)
        .execute()
    )

    return respuesta.data[0] if respuesta.data else None


def actualizar_ruta(id_ruta, nombre, punto_partida, destino, tarifa):
    cambios = {
        "nombre": nombre,
        "punto_partida": punto_partida,
        "destino": destino,
        "tarifa": tarifa
    }

    respuesta = (
        supabase.table("rutas")
        .update(cambios)
        .eq("id_ruta", id_ruta)
        .execute()
    )

    return respuesta.data


def eliminar_ruta(id_ruta):
    respuesta = (
        supabase.table("rutas")
        .delete()
        .eq("id_ruta", id_ruta)
        .execute()
    )

    return bool(respuesta.data)


# =====================================
# OPERACIONES DIARIAS
# =====================================

def registrar_operacion(operacion: OperacionDiaria):
    respuesta = (
        supabase.table("operaciones")
        .insert(operacion.to_dict())
        .execute()
    )

    return respuesta.data[0]


def listar_operaciones():
    return listar_registros("operaciones")


def buscar_operaciones_por_fecha(fecha):
    respuesta = (
        supabase.table("operaciones")
        .select("*")
        .eq("fecha", str(fecha))
        .execute()
    )

    return respuesta.data


def eliminar_operacion(id_operacion):
    respuesta = (
        supabase.table("operaciones")
        .delete()
        .eq("id_operacion", id_operacion)
        .execute()
    )

    return bool(respuesta.data)


# =====================================
# REPORTE DE RECAUDACION
# =====================================

def calcular_recaudacion(fecha):
    operaciones = buscar_operaciones_por_fecha(fecha)

    total = sum(
        float(op["total_recaudado"])
        for op in operaciones
    )

    return total
