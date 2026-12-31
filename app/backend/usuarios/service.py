from datetime import datetime, timedelta, timezone

from sqlalchemy import delete, or_, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from core.auditoria import registrar_auditoria
from core.errores import DuplicadoError, NoAutenticadoError, NoEncontradoError
from core.paginacion import paginar
from core.seguridad import crear_hash, crear_token, hash_token, verificar_password
from usuarios.modelos import Rol, TokenRecuperacion, Usuario, UsuarioRol
from usuarios.schemas import LoginEntrada, PerfilEditar, RecuperarEntrada, RegistroEntrada
from usuarios.schemas import RestablecerEntrada, RolesEntrada, UsuarioAdminSalida

ROLES = {"estudiante": "Estudiante", "revisor": "Revisor", "admin": "Administrador"}

# [PENDIENTE: P-07] El catálogo de requisitos propone 1 hora.
DURACION_TOKEN = timedelta(hours=1)

# Se compara contra este hash cuando el correo no existe (ver autenticar_usuario).
_HASH_FALSO = crear_hash("no-corresponde-a-nadie")


# Funciones de apoyo
def _normalizar_email(email: str):
    return email.strip().lower()

def _buscar_roles(sesion: Session, codigos: set[str]):
    # Si la tabla rol todavía no tiene alguno de los roles del sistema, lo crea.
    roles = list(sesion.scalars(select(Rol).where(Rol.codigo.in_(codigos))))
    existentes = {rol.codigo for rol in roles}
    for codigo in sorted(codigos - existentes):
        rol = Rol(codigo=codigo, nombre=ROLES[codigo])
        sesion.add(rol)
        roles.append(rol)
    sesion.flush()   # envía los INSERT para obtener los id, sin hacer commit
    return roles

def _armar_salidas(sesion: Session, usuarios: list[Usuario]):
    # Una sola consulta trae los roles de todos: evita el problema N+1.
    consulta = (
        select(UsuarioRol.usuario_id, Rol.codigo)
        .join(UsuarioRol.rol)
        .where(UsuarioRol.usuario_id.in_([usuario.id for usuario in usuarios]))
        .order_by(Rol.id)
    )
    roles = {usuario.id: [] for usuario in usuarios}
    for usuario_id, codigo in sesion.execute(consulta):
        roles[usuario_id].append(codigo)

    return [
        UsuarioAdminSalida(
            id=usuario.id,
            nombre=usuario.nombre,
            apellido=usuario.apellido,
            email=usuario.email,
            rango_edad=usuario.rango_edad,
            carrera_interes=usuario.carrera_interes,
            activo=usuario.activo,
            creado_en=usuario.creado_en,
            roles=roles[usuario.id],
        )
        for usuario in usuarios
    ]


# Interfaz para los demás módulos
def obtener_usuario(sesion: Session, usuario_id: int):
    usuario = sesion.get(Usuario, usuario_id)
    if usuario is None or not usuario.activo:
        raise NoEncontradoError("No existe el usuario")
    return usuario

def obtener_roles(sesion: Session, usuario_id: int):
    consulta = (
        select(Rol.codigo)
        .join(UsuarioRol, UsuarioRol.rol_id == Rol.id)
        .where(UsuarioRol.usuario_id == usuario_id)
        .order_by(Rol.id)
    )
    return list(sesion.scalars(consulta))


# Registro y login
def registrar_usuario(sesion: Session, datos: RegistroEntrada):
    usuario = Usuario(
        nombre=datos.nombre,
        apellido=datos.apellido,
        email=_normalizar_email(datos.email),
        password_hash=crear_hash(datos.password),
        rango_edad=datos.rango_edad,
        carrera_interes=datos.carrera_interes,
    )
    roles = _buscar_roles(sesion, {"estudiante"})
    sesion.add(usuario)
    try:
        sesion.flush()
        sesion.add(UsuarioRol(usuario_id=usuario.id, rol_id=roles[0].id))
        sesion.commit()
    except IntegrityError:
        sesion.rollback()
        raise DuplicadoError("Ese correo ya tiene una cuenta", "EMAIL_REGISTRADO")
    return obtener_perfil(sesion, usuario.id)

def autenticar_usuario(sesion: Session, datos: LoginEntrada):
    # Solo comprueba las credenciales. El JWT se creará al hacer la ruta de login.
    consulta = select(Usuario).where(Usuario.email == _normalizar_email(datos.email))
    usuario = sesion.scalar(consulta)

    # Se verifica siempre, exista o no el correo: así ambos casos tardan lo mismo
    # y nadie puede averiguar qué correos están registrados.
    password_hash = usuario.password_hash if usuario is not None else _HASH_FALSO
    correcta = verificar_password(datos.password, password_hash)

    if usuario is None or not usuario.activo or not correcta:
        raise NoAutenticadoError("Correo o contraseña incorrectos", "CREDENCIALES_INVALIDAS")
    return obtener_perfil(sesion, usuario.id)


# Recuperar contraseña
def solicitar_recuperacion(sesion: Session, datos: RecuperarEntrada):
    # Devuelve el token para enviarlo por correo, o None si el correo no existe.
    # La ruta responde 204 en los dos casos y nunca debe mostrar el token.
    usuario = sesion.scalar(select(Usuario).where(Usuario.email == _normalizar_email(datos.email)))
    if usuario is None or not usuario.activo:
        return None

    ahora = datetime.now(timezone.utc)
    _anular_tokens(sesion, usuario.id, ahora)

    token = crear_token()
    sesion.add(TokenRecuperacion(
        usuario_id=usuario.id,
        token_hash=hash_token(token),
        expira_en=ahora + DURACION_TOKEN,
    ))
    sesion.commit()
    return token

def restablecer_password(sesion: Session, datos: RestablecerEntrada):
    ahora = datetime.now(timezone.utc)
    # with_for_update bloquea la fila: dos peticiones a la vez no pueden usar el mismo token.
    token = sesion.scalar(
        select(TokenRecuperacion)
        .where(TokenRecuperacion.token_hash == hash_token(datos.token))
        .with_for_update()
    )
    if token is None or token.usado_en is not None or token.expira_en <= ahora:
        raise NoAutenticadoError("El enlace venció o ya se usó", "TOKEN_EXPIRADO")

    token.usuario.password_hash = crear_hash(datos.nueva_password)
    _anular_tokens(sesion, token.usuario_id, ahora)
    sesion.commit()

def _anular_tokens(sesion: Session, usuario_id: int, momento: datetime):
    sesion.execute(
        update(TokenRecuperacion)
        .where(TokenRecuperacion.usuario_id == usuario_id, TokenRecuperacion.usado_en.is_(None))
        .values(usado_en=momento)
    )


# Perfil
def obtener_perfil(sesion: Session, usuario_id: int):
    usuario = obtener_usuario(sesion, usuario_id)
    return _armar_salidas(sesion, [usuario])[0]

def editar_perfil(sesion: Session, datos: PerfilEditar, usuario_id: int):
    usuario = obtener_usuario(sesion, usuario_id)
    if datos.nombre is not None:
        usuario.nombre = datos.nombre
    if datos.apellido is not None:
        usuario.apellido = datos.apellido
    if datos.email is not None:
        usuario.email = _normalizar_email(datos.email)
    if datos.rango_edad is not None:
        usuario.rango_edad = datos.rango_edad
    # model_fields_set tiene los campos que sí llegaron: permite borrar la carrera enviando null.
    if "carrera_interes" in datos.model_fields_set:
        usuario.carrera_interes = datos.carrera_interes
    try:
        sesion.commit()
    except IntegrityError:
        sesion.rollback()
        raise DuplicadoError("Ese correo ya tiene una cuenta", "EMAIL_REGISTRADO")
    return obtener_perfil(sesion, usuario_id)


# Administración
def listar_usuarios(sesion: Session, busqueda: str | None = None, pagina: int = 1, tamano: int = 20):
    consulta = select(Usuario).order_by(Usuario.apellido, Usuario.nombre, Usuario.id)
    if busqueda:
        # icontains busca el texto sin distinguir mayúsculas (ILIKE '%...%').
        consulta = consulta.where(or_(
            Usuario.nombre.icontains(busqueda, autoescape=True),
            Usuario.apellido.icontains(busqueda, autoescape=True),
            Usuario.email.icontains(busqueda, autoescape=True),
        ))
    resultado = paginar(sesion, consulta, pagina, tamano)
    resultado["items"] = _armar_salidas(sesion, resultado["items"])
    return resultado

def fijar_roles(sesion: Session, datos: RolesEntrada, usuario_id: int, admin_id: int):
    # Bloquea al usuario para que dos administradores no cambien sus roles a la vez.
    usuario = sesion.get(Usuario, usuario_id, with_for_update=True)
    if usuario is None:
        raise NoEncontradoError("No existe el usuario")

    antes = obtener_roles(sesion, usuario_id)
    roles = _buscar_roles(sesion, set(datos.roles))

    sesion.execute(delete(UsuarioRol).where(UsuarioRol.usuario_id == usuario_id))
    sesion.add_all([UsuarioRol(usuario_id=usuario_id, rol_id=rol.id) for rol in roles])
    registrar_auditoria(
        sesion, admin_id, "usuario_rol", usuario_id, "editar",
        antes={"roles": antes}, despues={"roles": sorted(set(datos.roles))},
    )
    sesion.commit()
    return _armar_salidas(sesion, [usuario])[0]
