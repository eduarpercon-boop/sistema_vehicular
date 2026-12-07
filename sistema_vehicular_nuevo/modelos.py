class Propietario:
    def __init__(self, dni, nombres, apellidos, telefono):
        self.dni = dni
        self.nombres = nombres
        self.apellidos = apellidos
        self.telefono = telefono

    def to_dict(self):
        return {
            "dni": self.dni,
            "nombres": self.nombres,
            "apellidos": self.apellidos,
            "telefono": self.telefono
        }


class Vehiculo:
    def __init__(self, placa, marca, modelo, tipo, anio, dni_propietario):
        self.placa = placa
        self.marca = marca
        self.modelo = modelo
        self.tipo = tipo
        self.anio = anio
        self.dni_propietario = dni_propietario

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
        self.dni = dni
        self.nombres = nombres
        self.apellidos = apellidos
        self.telefono = telefono
        self.licencia = licencia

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
        self.nombre = nombre
        self.punto_partida = punto_partida
        self.destino = destino
        self.tarifa = tarifa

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
        self.placa = placa
        self.dni_chofer = dni_chofer
        self.id_ruta = id_ruta
        self.fecha = fecha
        self.vueltas = vueltas
        self.tarifa = tarifa
        self.total_recaudado = total_recaudado
        self.registrado_por = registrado_por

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
