from src.core.usuarios import repository
from typing import Tuple, List, Dict, Optional
import re
from src.core.extensions import bcrypt
from src.core.usuarios.models import Usuario


def search_users(
    email: Optional[str] = None,
    activo: Optional[str] = None,  # 'SI', 'NO', o None
    rol: Optional[str] = None,
    sort: str = "",  # columna para ordenar
    order: str = "asc",  # 'asc' o 'desc'
    page: int = 1,
    per_page: int = 25,
) -> List[Usuario]:
    """Busca usuarios según filtros opcionales.
    activo: 'SI' -> True, 'NO' -> False, None -> no filtra
    """

    return repository.search_users(email, activo, rol, sort, order, page, per_page)


def email_exists(email: str) -> bool:
    """
    Retorna True si existe un usuario con ese email EXACTO
    y que no esté marcado como eliminado.
    """
    if not email:
        return False
    e = email.strip()
    return repository.email_exists(e)


def _normalize_role_name(role_display: str) -> str:
    """
    Convierte nombres de rol de la UI a los de la DB.
    Ej: 'Administrador' -> 'admin', 'Usuario público' -> 'usuario publico'.
    Si no hay mapeo exacto, devuelve el original sin espacios extremos.
    """
    mapping = {
        "Administrador": "admin",
        "Editor": "editor",
        "Usuario público": "usuario publico",
        "Usuario publico": "usuario publico",
    }
    key = (role_display or "").strip()
    return mapping.get(key, key)


def create_user(data: Dict) -> Tuple[bool, str, Optional[Usuario]]:
    """
    data keys: email,nombre,apellido,password,activo (SI|NO|bool),rol
    Validaciones servidor:
      - todos los campos requeridos
      - formato básico de email
      - nombres sin dígitos (validación simple)
      - unicidad de email
    """
    email = (data.get("email") or "").strip()
    nombre = (data.get("nombre") or "").strip()
    apellido = (data.get("apellido") or "").strip()
    password = data.get("password") or ""
    activo = data.get("activo")
    rol = _normalize_role_name(data.get("rol") or "")

    # validar rol exista en tabla rol
    if not repository.validate_role_name(rol):
        return False, "Rol inválido.", None

    # unicidad de email exacta (ignorando eliminados)
    if email_exists(email):
        return False, "Ya existe un usuario con ese email.", None

    # normalizar activo
    if isinstance(activo, str):
        activo = (activo or "").strip().upper() == "SI"

    # persistir en base de datos usando ORM
    user = Usuario(
        email=email,
        nombre=nombre,
        apellido=apellido,
        password=bcrypt.generate_password_hash(password).decode("utf-8"),
        activo=bool(activo) if activo is not None else True,
        rol=rol,
        system_admin=bool(data.get("system_admin", False)),
    )

    return repository.create_user(user)


def authenticate(
    email: str, password: str
) -> Tuple[Optional[Usuario], List[str], Optional[str]]:
    """
    Autentica a un usuario por email y contraseña (en pleno texto por ahora).
    Retorna el diccionario del usuario si las credenciales son correctas, sino None.
    """
    return repository.authenticate(email, password)


def get_user(id: int) -> Optional[Usuario]:
    """Obtiene un usuario por su ID, o None si no existe o está eliminado."""
    return repository.get_user(id)


def get_by_email(email: str) -> Optional[Usuario]:
    """Obtiene un usuario por su email, o None si no existe o está eliminado."""
    return repository.get_user_by_email(email)


def delete_user(user_id: int) -> bool:
    user = get_user(user_id)
    if not user:
        return False
    # no eliminar usuarios con rol admin
    if (getattr(user, "rol", "") or "").strip().lower() == "admin":
        return False
    return repository.delete_user(user)


def edit_user(user_id: int, data: Dict) -> Tuple[bool, str, Optional[Usuario]]:
    """
    Edita un usuario existente en la base de datos.
    data keys: email,nombre,apellido,password (opcional),activo (SI|NO|bool),rol
    Retorna una tupla (exito: bool, mensaje: str, usuario: Optional[Usuario])
    """
    email = (data.get("email") or "").strip()
    nombre = (data.get("nombre") or "").strip()
    apellido = (data.get("apellido") or "").strip()
    password = data.get("password") or ""
    activo = data.get("activo")
    rol = _normalize_role_name(data.get("rol") or "")

    # validar rol exista en tabla rol
    if not repository.validate_role_name(rol):
        return False, "Rol inválido.", None

    user = get_user(user_id)

    # unicidad de email exacta (ignorando eliminados)
    if email != user.email and email_exists(email):
        return False, "Ya existe un usuario con ese email.", None

    # normalizar activo
    if isinstance(activo, str):
        activo = (activo or "").strip().upper() == "SI"

    # actualizar campos
    user.email = email
    user.nombre = nombre
    user.apellido = apellido
    if password:
        user.password = bcrypt.generate_password_hash(password).decode("utf-8")
    user.activo = bool(activo) if activo is not None else user.activo
    user.rol = rol

    return repository.edit_user(user)


def change_user_role(user_id, role):
    user = get_user(user_id)
    if not user:
        return False, "Usuario no encontrado.", None

    user.rol = role
    return repository.edit_user(user)


def block_user(user_id: int) -> Tuple[bool, str]:
    user = get_user(user_id)
    if not user:
        return False, "Usuario no encontrado."
    if user.rol == "admin":
        return False, "No se puede bloquear a un usuario con rol admin."
    if user.bloqueado:
        return False, "El usuario ya está bloqueado."
    user.bloqueado = True
    return repository.block_user(user)


def unblock_user(user_id: int) -> Tuple[bool, str]:
    user = get_user(user_id)
    if not user:
        return False, "Usuario no encontrado."
    if not user.bloqueado:
        return False, "El usuario no está bloqueado."
    user.bloqueado = False
    return repository.unblock_user(user)


def reactivate_user(user: Usuario, data: Dict) -> bool:
    """
    data keys: email,nombre,apellido,password (opcional),activo (SI|NO|bool),rol
    Reactiva un usuario eliminado.
    Retorna True si se reactivó correctamente, False si no se encontró.
    """
    email = (data.get("email") or "").strip()
    nombre = (data.get("nombre") or "").strip()
    apellido = (data.get("apellido") or "").strip()
    password = data.get("password") or ""
    activo = data.get("activo")
    rol = _normalize_role_name(data.get("rol") or "")

    # validar rol exista en tabla rol
    if not repository.validate_role_name(rol):
        return False

    # normalizar activo
    if isinstance(activo, str):
        activo = (activo or "").strip().upper() == "SI"

    # actualizar campos
    user.nombre = nombre
    user.apellido = apellido
    if password:
        user.password = bcrypt.generate_password_hash(password).decode("utf-8")
    user.activo = bool(activo) if activo is not None else True
    user.rol = rol
    user.eliminado = False
    return repository.reactivate_user(user)


def email_exists_eliminated(email: str) -> Tuple[bool, Optional[Usuario]]:
    """
    Retorna True si existe un usuario con ese email EXACTO
    y que esté marcado como eliminado."""

    e = email.strip()
    return repository.email_exists_eliminated(e)


def validate_fields(data: dict, require_password: bool = True) -> tuple[bool, str]:
    email = (data.get("email") or "").strip()
    nombre = (data.get("nombre") or "").strip()
    apellido = (data.get("apellido") or "").strip()
    password = data.get("password") or ""
    rol = (data.get("rol") or "").strip()

    if not email:
        return False, "El email es obligatorio."
    if not _EMAIL_RE.match(email):
        return False, "Formato de email inválido."
    if not nombre:
        return False, "El nombre es obligatorio."
    if any(ch.isdigit() for ch in nombre):
        return False, "El nombre contiene caracteres inválidos."
    if not apellido:
        return False, "El apellido es obligatorio."
    if any(ch.isdigit() for ch in apellido):
        return False, "El apellido contiene caracteres inválidos."
    if require_password and not password:
        return False, "La contraseña es obligatoria."
    if not rol:
        return False, "El rol es obligatorio."
    if rol not in _ALLOWED_ROLES:
        return False, "Rol inválido."
    return True, ""


def update_profile(
    user_id: int, nombre: str, apellido: str
) -> Tuple[bool, str, Optional[Usuario]]:
    """
    Actualiza el nombre y apellido del usuario autenticado.
    Validaciones:
      - nombre y apellido no pueden estar vacíos
      - no pueden contener dígitos
    Retorna una tupla (exito: bool, mensaje: str, usuario: Optional[Usuario])
    """
    nombre = nombre.strip()
    apellido = apellido.strip()

    if not nombre:
        return False, "El nombre es obligatorio.", None
    if not apellido:
        return False, "El apellido es obligatorio.", None
    if any(ch.isdigit() for ch in nombre):
        return False, "El nombre contiene caracteres inválidos.", None
    if any(ch.isdigit() for ch in apellido):
        return False, "El apellido contiene caracteres inválidos.", None

    user = get_user(user_id)
    if not user:
        return False, "Usuario no encontrado.", None

    user.nombre = nombre
    user.apellido = apellido

    return repository.edit_user(user)


def _validate_format(data: dict, require_password: bool = True) -> tuple[bool, str]:
    """
    Valida formato de los campos:
      - email: formato correcto si se proporciona
      - nombre/apellido: sin dígitos si se proporcionan
      - password: si se proporciona (o si require_password=True) verificar longitud mínima
      - rol: si se proporciona verificar que esté en _ALLOWED_ROLES
    No realiza checks de 'requerido' (eso lo hace _validate_payload).
    """
    email = (data.get("email") or "").strip()
    nombre = (data.get("nombre") or "").strip()
    apellido = (data.get("apellido") or "").strip()
    password = data.get("password") or ""
    rol = (data.get("rol") or "").strip()

    if email and not _EMAIL_RE.match(email):
        return False, "Formato de email inválido."
    if nombre and any(ch.isdigit() for ch in nombre):
        return False, "El nombre contiene caracteres inválidos."
    if apellido and any(ch.isdigit() for ch in apellido):
        return False, "El apellido contiene caracteres inválidos."
    # validar contraseña: si se exige o si se envía, comprobar longitud mínima
    if require_password and not password:
        return False, "La contraseña es obligatoria."
    if password and len(password) < 6:
        return False, "La contraseña debe tener al menos 6 caracteres."
    if rol and rol not in _ALLOWED_ROLES:
        return False, "Rol inválido."
    return True, ""
