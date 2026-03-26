"""
Sistema de Finanzas Personales - Backend Python
Incluye modelos, conexión a base de datos y operaciones CRUD
"""

import mysql.connector
from mysql.connector import Error
from datetime import datetime, date, timedelta
from decimal import Decimal
from typing import List, Optional, Dict, Tuple
import hashlib
import secrets
from dataclasses import dataclass
from enum import Enum


# Enums para tipos de datos
class TipoTransaccion(Enum):
    GASTO = "gasto"
    INGRESO = "ingreso"


class TipoCuenta(Enum):
    EFECTIVO = "efectivo"
    DEBITO = "debito"
    CREDITO = "credito"
    AHORROS = "ahorros"
    INVERSION = "inversion"


class Frecuencia(Enum):
    DIARIA = "diaria"
    SEMANAL = "semanal"
    QUINCENAL = "quincenal"
    MENSUAL = "mensual"
    BIMENSUAL = "bimensual"
    TRIMESTRAL = "trimestral"
    SEMESTRAL = "semestral"
    ANUAL = "anual"


class EstadoCobro(Enum):
    PENDIENTE = "pendiente"
    PAGADO = "pagado"
    FALLIDO = "fallido"
    CANCELADO = "cancelado"


# Clase de conexión a base de datos
class DatabaseConnection:
    def __init__(self, host="localhost", user="luna", password="root", database="lunance"):
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.connection = None
        self.cursor = None

    def connect(self):
        try:
            self.connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database
            )
            self.cursor = self.connection.cursor(dictionary=True)
            return True
        except Error as e:
            print(f"Error al conectar a la base de datos: {e}")
            return False

    def disconnect(self):
        if self.connection and self.connection.is_connected():
            self.cursor.close()
            self.connection.close()

    def execute_query(self, query: str, params: tuple = None):
        try:
            self.cursor.execute(query, params)
            self.connection.commit()
            return True
        except Error as e:
            print(f"Error ejecutando query: {e}")
            self.connection.rollback()
            return False

    def fetch_one(self, query: str, params: tuple = None):
        try:
            self.cursor.execute(query, params)
            return self.cursor.fetchone()
        except Error as e:
            print(f"Error: {e}")
            return None

    def fetch_all(self, query: str, params: tuple = None):
        try:
            self.cursor.execute(query, params)
            return self.cursor.fetchall()
        except Error as e:
            print(f"Error: {e}")
            return []


# Modelos
@dataclass
class Usuario:
    id_usuario: int = None
    nombre: str = None
    email: str = None
    password_hash: str = None
    fecha_registro: datetime = None
    activo: bool = True


@dataclass
class Cuenta:
    id_cuenta: int = None
    id_usuario: int = None
    nombre: str = None
    tipo: TipoCuenta = None
    banco: str = None
    saldo_actual: Decimal = Decimal('0.00')
    moneda: str = 'MXN'
    activa: bool = True
    fecha_creacion: datetime = None


@dataclass
class Transaccion:
    id_transaccion: int = None
    id_usuario: int = None
    id_cuenta: int = None
    id_categoria: int = None
    tipo: TipoTransaccion = None
    monto: Decimal = None
    fecha: date = None
    descripcion: str = None
    notas: str = None
    fecha_registro: datetime = None


@dataclass
class Suscripcion:
    id_suscripcion: int = None
    id_usuario: int = None
    id_cuenta: int = None
    id_categoria: int = None
    nombre: str = None
    monto: Decimal = None
    frecuencia: Frecuencia = None
    fecha_inicio: date = None
    fecha_fin: date = None
    dia_cobro: int = None
    activa: bool = True
    descripcion: str = None
    url_servicio: str = None
    fecha_creacion: datetime = None


# Clase principal del sistema
class SistemaFinanzasPersonales:
    def __init__(self, db_connection: DatabaseConnection):
        self.db = db_connection

    # Métodos para usuarios
    def crear_usuario(self, nombre: str, email: str, password: str) -> Optional[int]:
        """Crea un nuevo usuario con contraseña hasheada"""
        # Hashear contraseña
        salt = secrets.token_hex(32)
        password_hash = hashlib.pbkdf2_hmac('sha256',
                                            password.encode('utf-8'),
                                            salt.encode('utf-8'),
                                            100000)
        password_hash = salt + password_hash.hex()

        query = """
                INSERT INTO usuarios (nombre, email, password_hash)
                VALUES (%s, %s, %s) \
                """

        if self.db.execute_query(query, (nombre, email, password_hash)):
            return self.db.cursor.lastrowid
        return None

    def autenticar_usuario(self, email: str, password: str) -> Optional[Usuario]:
        """Autentica un usuario y retorna sus datos si es válido"""
        query = "SELECT * FROM usuarios WHERE email = %s AND activo = TRUE"
        user_data = self.db.fetch_one(query, (email,))

        if not user_data:
            return None

        # Verificar contraseña
        stored_password = user_data['password_hash']
        salt = stored_password[:64]
        stored_hash = stored_password[64:]

        pwd_hash = hashlib.pbkdf2_hmac('sha256',
                                       password.encode('utf-8'),
                                       salt.encode('utf-8'),
                                       100000)

        if pwd_hash.hex() == stored_hash:
            return Usuario(**user_data)
        return None

    # Métodos para cuentas
    def crear_cuenta(self, id_usuario: int, nombre: str, tipo: TipoCuenta,
                     banco: str = None, saldo_inicial: Decimal = Decimal('0.00')) -> Optional[int]:
        """Crea una nueva cuenta bancaria"""
        query = """
                INSERT INTO cuentas (id_usuario, nombre, tipo, banco, saldo_actual)
                VALUES (%s, %s, %s, %s, %s) \
                """

        if self.db.execute_query(query, (id_usuario, nombre, tipo.value, banco, saldo_inicial)):
            return self.db.cursor.lastrowid
        return None

    def obtener_cuentas_usuario(self, id_usuario: int) -> List[Dict]:
        """Obtiene todas las cuentas de un usuario"""
        query = """
                SELECT * \
                FROM cuentas
                WHERE id_usuario = %s \
                  AND activa = TRUE
                ORDER BY fecha_creacion DESC \
                """
        return self.db.fetch_all(query, (id_usuario,))

    def actualizar_saldo_cuenta(self, id_cuenta: int, nuevo_saldo: Decimal) -> bool:
        """Actualiza el saldo de una cuenta"""
        query = "UPDATE cuentas SET saldo_actual = %s WHERE id_cuenta = %s"
        return self.db.execute_query(query, (nuevo_saldo, id_cuenta))

    # Métodos para transacciones
    def registrar_transaccion(self, transaccion: Transaccion) -> Optional[int]:
        """Registra una nueva transacción y actualiza el saldo de la cuenta"""
        # Insertar transacción
        query = """
                INSERT INTO transacciones
                (id_usuario, id_cuenta, id_categoria, tipo, monto, fecha, descripcion, notas)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s) \
                """

        params = (
            transaccion.id_usuario,
            transaccion.id_cuenta,
            transaccion.id_categoria,
            transaccion.tipo.value,
            transaccion.monto,
            transaccion.fecha,
            transaccion.descripcion,
            transaccion.notas
        )

        if self.db.execute_query(query, params):
            id_transaccion = self.db.cursor.lastrowid

            # Actualizar saldo de cuenta
            cuenta = self.db.fetch_one(
                "SELECT saldo_actual FROM cuentas WHERE id_cuenta = %s",
                (transaccion.id_cuenta,)
            )

            if cuenta:
                if transaccion.tipo == TipoTransaccion.INGRESO:
                    nuevo_saldo = cuenta['saldo_actual'] + transaccion.monto
                else:
                    nuevo_saldo = cuenta['saldo_actual'] - transaccion.monto

                self.actualizar_saldo_cuenta(transaccion.id_cuenta, nuevo_saldo)

            return id_transaccion
        return None

    def obtener_transacciones_usuario(self, id_usuario: int,
                                      fecha_inicio: date = None,
                                      fecha_fin: date = None,
                                      tipo: TipoTransaccion = None) -> List[Dict]:
        """Obtiene transacciones de un usuario con filtros opcionales"""
        query = """
                SELECT t.*, c.nombre as categoria_nombre, cu.nombre as cuenta_nombre
                FROM transacciones t
                         JOIN categorias c ON t.id_categoria = c.id_categoria
                         JOIN cuentas cu ON t.id_cuenta = cu.id_cuenta
                WHERE t.id_usuario = %s \
                """
        params = [id_usuario]

        if fecha_inicio:
            query += " AND t.fecha >= %s"
            params.append(fecha_inicio)

        if fecha_fin:
            query += " AND t.fecha <= %s"
            params.append(fecha_fin)

        if tipo:
            query += " AND t.tipo = %s"
            params.append(tipo.value)

        query += " ORDER BY t.fecha DESC, t.fecha_registro DESC"

        return self.db.fetch_all(query, tuple(params))

    # Métodos para suscripciones
    def crear_suscripcion(self, suscripcion: Suscripcion) -> Optional[int]:
        """Crea una nueva suscripción"""
        query = """
                INSERT INTO suscripciones
                (id_usuario, id_cuenta, id_categoria, nombre, monto, frecuencia,
                 fecha_inicio, fecha_fin, dia_cobro, descripcion, url_servicio)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) \
                """

        params = (
            suscripcion.id_usuario,
            suscripcion.id_cuenta,
            suscripcion.id_categoria,
            suscripcion.nombre,
            suscripcion.monto,
            suscripcion.frecuencia.value,
            suscripcion.fecha_inicio,
            suscripcion.fecha_fin,
            suscripcion.dia_cobro,
            suscripcion.descripcion,
            suscripcion.url_servicio
        )

        if self.db.execute_query(query, params):
            return self.db.cursor.lastrowid
        return None

    def obtener_suscripciones_activas(self, id_usuario: int) -> List[Dict]:
        """Obtiene todas las suscripciones activas de un usuario"""
        query = """
                SELECT s.*, \
                       c.nombre  as categoria_nombre, \
                       cu.nombre as cuenta_nombre,
                       CASE
                           WHEN s.frecuencia = 'mensual' THEN s.monto
                           WHEN s.frecuencia = 'anual' THEN s.monto / 12
                           WHEN s.frecuencia = 'trimestral' THEN s.monto / 3
                           WHEN s.frecuencia = 'semestral' THEN s.monto / 6
                           WHEN s.frecuencia = 'quincenal' THEN s.monto * 2
                           WHEN s.frecuencia = 'semanal' THEN s.monto * 4.33
                           WHEN s.frecuencia = 'diaria' THEN s.monto * 30
                           END   AS costo_mensual_estimado
                FROM suscripciones s
                         JOIN categorias c ON s.id_categoria = c.id_categoria
                         JOIN cuentas cu ON s.id_cuenta = cu.id_cuenta
                WHERE s.id_usuario = %s \
                  AND s.activa = TRUE
                  AND (s.fecha_fin IS NULL OR s.fecha_fin >= CURDATE())
                ORDER BY s.costo_mensual_estimado DESC \
                """
        return self.db.fetch_all(query, (id_usuario,))

    def procesar_cobros_suscripciones(self, id_usuario: int = None):
        """Procesa los cobros pendientes de suscripciones"""
        if id_usuario:
            self.db.cursor.callproc('generar_cobros_suscripciones')

        # Obtener cobros pendientes
        query = """
                SELECT cs.*, s.id_usuario, s.id_cuenta, s.id_categoria, s.nombre
                FROM cobros_suscripcion cs
                         JOIN suscripciones s ON cs.id_suscripcion = s.id_suscripcion
                WHERE cs.estado = 'pendiente' \
                  AND cs.fecha_cobro <= CURDATE() \
                """

        if id_usuario:
            query += " AND s.id_usuario = %s"
            cobros = self.db.fetch_all(query, (id_usuario,))
        else:
            cobros = self.db.fetch_all(query)

        # Procesar cada cobro pendiente
        for cobro in cobros:
            # Crear transacción
            transaccion = Transaccion(
                id_usuario=cobro['id_usuario'],
                id_cuenta=cobro['id_cuenta'],
                id_categoria=cobro['id_categoria'],
                tipo=TipoTransaccion.GASTO,
                monto=cobro['monto'],
                fecha=cobro['fecha_cobro'],
                descripcion=f"Cobro suscripción: {cobro['nombre']}",
                notas="Cobro automático de suscripción"
            )

            id_transaccion = self.registrar_transaccion(transaccion)

            if id_transaccion:
                # Actualizar estado del cobro
                update_query = """
                               UPDATE cobros_suscripcion
                               SET estado              = 'pagado',
                                   id_transaccion      = %s,
                                   fecha_procesamiento = NOW()
                               WHERE id_cobro = %s \
                               """
                self.db.execute_query(update_query, (id_transaccion, cobro['id_cobro']))

    # Métodos para reportes y estadísticas
    def obtener_resumen_mensual(self, id_usuario: int, año: int, mes: int) -> Dict:
        """Obtiene el resumen financiero de un mes específico"""
        query = """
                SELECT SUM(CASE WHEN tipo = 'ingreso' THEN monto ELSE 0 END)      as total_ingresos, \
                       SUM(CASE WHEN tipo = 'gasto' THEN monto ELSE 0 END)        as total_gastos, \
                       SUM(CASE WHEN tipo = 'ingreso' THEN monto ELSE -monto END) as balance
                FROM transacciones
                WHERE id_usuario = %s AND YEAR (fecha) = %s \
                  AND MONTH (fecha) = %s \
                """

        resultado = self.db.fetch_one(query, (id_usuario, año, mes))

        # Obtener gastos por categoría
        query_categorias = """
                           SELECT c.nombre, c.color, SUM(t.monto) as total, COUNT(*) as num_transacciones
                           FROM transacciones t
                                    JOIN categorias c ON t.id_categoria = c.id_categoria
                           WHERE t.id_usuario = %s AND YEAR (t.fecha) = %s \
                             AND MONTH (t.fecha) = %s
                             AND t.tipo = 'gasto'
                           GROUP BY c.id_categoria
                           ORDER BY total DESC \
                           """

        gastos_por_categoria = self.db.fetch_all(query_categorias, (id_usuario, año, mes))

        return {
            'resumen': resultado,
            'gastos_por_categoria': gastos_por_categoria
        }

    def obtener_tendencia_anual(self, id_usuario: int, año: int) -> List[Dict]:
        """Obtiene la tendencia de ingresos y gastos mes a mes durante un año"""
        query = """
                SELECT
                    MONTH (fecha) as mes, SUM (CASE WHEN tipo = 'ingreso' THEN monto ELSE 0 END) as ingresos, SUM (CASE WHEN tipo = 'gasto' THEN monto ELSE 0 END) as gastos, SUM (CASE WHEN tipo = 'ingreso' THEN monto ELSE -monto END) as balance
                FROM transacciones
                WHERE id_usuario = %s \
                  AND YEAR (fecha) = %s
                GROUP BY MONTH (fecha)
                ORDER BY mes \
                """

        return self.db.fetch_all(query, (id_usuario, año))

    # Métodos para presupuestos
    def crear_presupuesto(self, id_usuario: int, nombre: str, monto_limite: Decimal,
                          periodo: str, fecha_inicio: date, id_categoria: int = None) -> Optional[int]:
        """Crea un nuevo presupuesto"""
        query = """
                INSERT INTO presupuestos
                    (id_usuario, id_categoria, nombre, monto_limite, periodo, fecha_inicio)
                VALUES (%s, %s, %s, %s, %s, %s) \
                """

        if self.db.execute_query(query, (id_usuario, id_categoria, nombre,
                                         monto_limite, periodo, fecha_inicio)):
            return self.db.cursor.lastrowid
        return None

    def verificar_presupuestos(self, id_usuario: int) -> List[Dict]:
        """Verifica el estado de los presupuestos activos"""
        # Obtener presupuestos activos
        query_presupuestos = """
                             SELECT p.*, c.nombre as categoria_nombre
                             FROM presupuestos p
                                      LEFT JOIN categorias c ON p.id_categoria = c.id_categoria
                             WHERE p.id_usuario = %s \
                               AND p.activo = TRUE \
                             """

        presupuestos = self.db.fetch_all(query_presupuestos, (id_usuario,))
        resultados = []

        for presupuesto in presupuestos:
            # Calcular fechas según el periodo
            fecha_inicio = presupuesto['fecha_inicio']
            fecha_fin = date.today()

            if presupuesto['periodo'] == 'mensual':
                fecha_inicio = date(fecha_fin.year, fecha_fin.month, 1)
            elif presupuesto['periodo'] == 'semanal':
                fecha_inicio = fecha_fin - timedelta(days=7)
            elif presupuesto['periodo'] == 'anual':
                fecha_inicio = date(fecha_fin.year, 1, 1)

            # Calcular gasto actual
            if presupuesto['id_categoria']:
                query_gasto = """
                              SELECT SUM(monto) as total_gastado
                              FROM transacciones
                              WHERE id_usuario = %s \
                                AND id_categoria = %s
                                AND tipo = 'gasto' \
                                AND fecha >= %s \
                                AND fecha <= %s \
                              """
                params = (id_usuario, presupuesto['id_categoria'], fecha_inicio, fecha_fin)
            else:
                query_gasto = """
                              SELECT SUM(monto) as total_gastado
                              FROM transacciones
                              WHERE id_usuario = %s \
                                AND tipo = 'gasto'
                                AND fecha >= %s \
                                AND fecha <= %s \
                              """
                params = (id_usuario, fecha_inicio, fecha_fin)

            gasto = self.db.fetch_one(query_gasto, params)
            total_gastado = gasto['total_gastado'] or Decimal('0.00')

            # Calcular porcentaje usado
            porcentaje_usado = (total_gastado / presupuesto['monto_limite'] * 100) if presupuesto[
                                                                                          'monto_limite'] > 0 else 0

            resultados.append({
                'presupuesto': presupuesto,
                'total_gastado': total_gastado,
                'disponible': presupuesto['monto_limite'] - total_gastado,
                'porcentaje_usado': porcentaje_usado,
                'alerta': porcentaje_usado >= presupuesto['alertar_porcentaje']
            })

        return resultados

    # Métodos para metas de ahorro
    def crear_meta_ahorro(self, id_usuario: int, nombre: str, monto_objetivo: Decimal,
                          fecha_objetivo: date = None, id_cuenta: int = None) -> Optional[int]:
        """Crea una nueva meta de ahorro"""
        query = """
                INSERT INTO metas_ahorro
                    (id_usuario, id_cuenta, nombre, monto_objetivo, fecha_objetivo)
                VALUES (%s, %s, %s, %s, %s) \
                """

        if self.db.execute_query(query, (id_usuario, id_cuenta, nombre,
                                         monto_objetivo, fecha_objetivo)):
            return self.db.cursor.lastrowid
        return None

    def actualizar_progreso_meta(self, id_meta: int, monto_aportado: Decimal) -> bool:
        """Actualiza el progreso de una meta de ahorro"""
        # Obtener monto actual
        meta = self.db.fetch_one(
            "SELECT monto_actual, monto_objetivo FROM metas_ahorro WHERE id_meta = %s",
            (id_meta,)
        )

        if meta:
            nuevo_monto = meta['monto_actual'] + monto_aportado

            # Verificar si se completó la meta
            if nuevo_monto >= meta['monto_objetivo']:
                query = """
                        UPDATE metas_ahorro
                        SET monto_actual     = %s, \
                            fecha_completada = CURDATE()
                        WHERE id_meta = %s \
                        """
            else:
                query = "UPDATE metas_ahorro SET monto_actual = %s WHERE id_meta = %s"

            return self.db.execute_query(query, (nuevo_monto, id_meta))
        return False

    def obtener_metas_activas(self, id_usuario: int) -> List[Dict]:
        """Obtiene las metas de ahorro activas con su progreso"""
        query = """
                SELECT m.*, \
                       c.nombre                                  as cuenta_nombre,
                       (m.monto_actual / m.monto_objetivo * 100) as porcentaje_completado,
                       DATEDIFF(m.fecha_objetivo, CURDATE())     as dias_restantes
                FROM metas_ahorro m
                         LEFT JOIN cuentas c ON m.id_cuenta = c.id_cuenta
                WHERE m.id_usuario = %s \
                  AND m.activa = TRUE
                ORDER BY m.fecha_objetivo ASC \
                """

        return self.db.fetch_all(query, (id_usuario,))

    # Métodos para exportación de datos
    def exportar_transacciones_csv(self, id_usuario: int, fecha_inicio: date,
                                   fecha_fin: date, archivo: str):
        """Exporta las transacciones a un archivo CSV"""
        import csv

        transacciones = self.obtener_transacciones_usuario(
            id_usuario, fecha_inicio, fecha_fin
        )

        with open(archivo, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['Fecha', 'Tipo', 'Categoría', 'Cuenta', 'Monto',
                          'Descripción', 'Notas']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

            writer.writeheader()
            for t in transacciones:
                writer.writerow({
                    'Fecha': t['fecha'],
                    'Tipo': t['tipo'],
                    'Categoría': t['categoria_nombre'],
                    'Cuenta': t['cuenta_nombre'],
                    'Monto': t['monto'],
                    'Descripción': t['descripcion'],
                    'Notas': t['notas']
                })

    def generar_reporte_pdf(self, id_usuario: int, año: int, mes: int, archivo: str):
        """Genera un reporte mensual en PDF"""
        # Requiere: pip install reportlab
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
        from reportlab.lib.styles import getSampleStyleSheet

        # Obtener datos
        resumen = self.obtener_resumen_mensual(id_usuario, año, mes)

        # Crear PDF
        doc = SimpleDocTemplate(archivo, pagesize=letter)
        elements = []
        styles = getSampleStyleSheet()

        # Título
        title = Paragraph(f"Reporte Financiero - {mes}/{año}", styles['Title'])
        elements.append(title)

        # Resumen
        resumen_data = [
            ['Concepto', 'Monto'],
            ['Ingresos', f"${resumen['resumen']['total_ingresos']:.2f}"],
            ['Gastos', f"${resumen['resumen']['total_gastos']:.2f}"],
            ['Balance', f"${resumen['resumen']['balance']:.2f}"]
        ]

        resumen_table = Table(resumen_data)
        resumen_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))

        elements.append(resumen_table)

        # Generar PDF
        doc.build(elements)


# Ejemplo de uso
if __name__ == "__main__":
    # Conectar a la base de datos
    db = DatabaseConnection(
        host="localhost",
        user="luna",
        password="root",
        database="lunance"
    )

    if db.connect():
        sistema = SistemaFinanzasPersonales(db)

        # Crear un usuario de ejemplo
        id_usuario = sistema.crear_usuario("Juan Pérez", "juan@email.com", "password123")

        if id_usuario:
            print(f"Usuario creado con ID: {id_usuario}")

            # Crear una cuenta
            id_cuenta = sistema.crear_cuenta(
                id_usuario,
                "Cuenta Principal",
                TipoCuenta.DEBITO,
                "BBVA",
                Decimal('10000.00')
            )

            # Registrar una transacción
            transaccion = Transaccion(
                id_usuario=id_usuario,
                id_cuenta=id_cuenta,
                id_categoria=1,  # Alimentación
                tipo=TipoTransaccion.GASTO,
                monto=Decimal('250.00'),
                fecha=date.today(),
                descripcion="Compras en el supermercado"
            )

            id_transaccion = sistema.registrar_transaccion(transaccion)

            # Crear una suscripción
            suscripcion = Suscripcion(
                id_usuario=id_usuario,
                id_cuenta=id_cuenta,
                id_categoria=4,  # Servicios
                nombre="Netflix",
                monto=Decimal('299.00'),
                frecuencia=Frecuencia.MENSUAL,
                fecha_inicio=date.today(),
                dia_cobro=15,
                url_servicio="https://netflix.com"
            )

            id_suscripcion = sistema.crear_suscripcion(suscripcion)

            # Obtener resumen mensual
            resumen = sistema.obtener_resumen_mensual(
                id_usuario,
                date.today().year,
                date.today().month
            )

            print(f"Resumen del mes: {resumen}")

        db.disconnect()