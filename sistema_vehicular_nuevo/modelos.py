
from datetime import date


class Propietario:
    def __init__(self, dni, nombres, apellidos, telefono):
        self.dni = str(dni).strip()
        self.nombres = str(nombres).strip()
        self.apellidos = str(apellidos).strip()
        self.telefono = str(telefono).strip()

    def to_dict(self):
        return {
            "dni": self.dni,
            "nombres": self.nombres,
            "apellidos": self.apellidos,
            "telefono": self.telefono
        }


class Vehiculo:
    def __init__(self, placa, marca, modelo, tipo, anio, dni_propietario):
        self.placa = str(placa).strip().upper()
        self.marca = str(marca).strip()
        self.modelo = str(modelo).strip()
        self.tipo = str(tipo).strip()
        self.anio = int(anio)
        self.dni_propietario = str(dni_propietario).strip()

    def to_dict(self):
        return {
            "placa": self.placa,
            "marca": self.marca,
            "modelo": self.modelo,
            "tipo": self.tipo,
            "anio": self.anio,
            "dni_propietario": self.dni_propietario
        }


class Chofer:
    def __init__(self, dni, nombres, apellidos, telefono, licencia):
        self.dni = str(dni).strip()
        self.nombres = str(nombres).strip()
        self.apellidos = str(apellidos).strip()
        self.telefono = str(telefono).strip()
        self.licencia = str(licencia).strip()

    def to_dict(self):
        return {
            "dni": self.dni,
            "nombres": self.nombres,
            "apellidos": self.apellidos,
            "telefono": self.telefono,
            "licencia": self.licencia
        }


class Ruta:
    def __init__(self, nombre, punto_partida, destino, tarifa, id_ruta=None):
        self.id_ruta = id_ruta
        self.nombre = str(nombre).strip()
        self.punto_partida = str(punto_partida).strip()
        self.destino = str(destino).strip()
        self.tarifa = float(tarifa)

    def to_dict(self):
        return {
            "nombre": self.nombre,
            "punto_partida": self.punto_partida,
            "destino": self.destino,
            "tarifa": self.tarifa
        }


class OperacionDiaria:
    def __init__(
        self,
        placa,
        dni_chofer,
        id_ruta,
        fecha,
        vueltas,
        tarifa,
        total_recaudado,
        id_operacion=None,
        registrado_por=""
    ):
        self.id_operacion = id_operacion
        self.placa = str(placa).strip().upper()
        self.dni_chofer = str(dni_chofer).strip()
        self.id_ruta = int(id_ruta)
        self.fecha = fecha if isinstance(fecha, date) else str(fecha)
        self.vueltas = int(vueltas)
        self.tarifa = float(tarifa)
        self.total_recaudado = float(total_recaudado)
        self.registrado_por = str(registrado_por).strip()

    def to_dict(self):
        return {
            "placa": self.placa,
            "dni_chofer": self.dni_chofer,
            "id_ruta": self.id_ruta,
            "fecha": str(self.fecha),
            "vueltas": self.vueltas,
            "tarifa": self.tarifa,
            "total_recaudado": self.total_recaudado,
            "registrado_por": self.registrado_por
        }
