from datetime import datetime, timedelta
from typing import Tuple, List, Dict, Optional
import re
from src.core.database import db
from src.core.usuarios.models import Usuario
from src.core.roles.models import Rol
from src.core.rol_tiene_permisos.models import Rol_tiene_permiso
from src.core.rol_permisos.models import Rol_permiso
from sqlalchemy.exc import IntegrityError
from src.core.extensions import bcrypt


def search_users(
    email: Optional[str] = None,
    activo: Optional[str] = None,  # 'SI', 'NO', o None
    rol: Optional[str] = None,
    sort: str = "",  # columna para ordenar
    order: str = "asc",  # 'asc' o 'desc'
    page: int = 1,
    per_page: int = 25,
) -> List[Usuario]:
    """
    Busca usuarios según filtros opcionales.
    activo: 'SI' -> True, 'NO' -> False, None -> no filtra
    """
    query = db.session.query(Usuario).filter(Usuario.eliminado == False)

    if email:
        query = query.filter(Usuario.email.ilike(f"%{email.strip()}%"))

    if activo is not None:
        if activo.upper() == "SI":
            act = True
        elif activo.upper() == "NO":
            act = False
        else:
            act = None  # ignora filtro si no es SI/NO

        if act is not None:
            query = query.filter(Usuario.activo == act)

    if rol:
        query = query.filter(Usuario.rol.ilike(f"%{rol.strip()}%"))
        # Total antes de la paginación
    total = query.count()

    # Ordenamiento seguro
    if sort == "fecha_creacion":
        sort_col = Usuario.created_at
    elif sort == "email":
        sort_col = Usuario.email
    else:
        sort_col = Usuario.id

    if order.lower() == "desc":
        query = query.order_by(sort_col.desc())
    else:
        query = query.order_by(sort_col.asc())

    # Paginación
    usuarios = query.offset((page - 1) * per_page).limit(per_page).all()

    return usuarios, total


def email_exists(email: str) -> bool:
    """
    Retorna True si existe un usuario con ese email EXACTO
    """
    return db.session.query(Usuario).filter(Usuario.email == email).first() is not None


def validate_role_name(role_display: str) -> bool:
    # validar rol exista en tabla rol
    return db.session.query(Rol).filter(Rol.nombre == role_display).first() is not None


def create_user(user: Usuario) -> Tuple[bool, str, Optional[Usuario]]:
    """Crea un nuevo usuario en la base de datos.
    Retorna una tupla (exito: bool, mensaje: str, usuario: Optional[Usuario])
    """
    try:
        db.session.add(user)
        db.session.commit()
        db.session.refresh(user)
        return True, "Usuario creado.", user
    except Exception as e:
        db.session.rollback()
        return False, f"Error al persistir: {e}", None


def authenticate(
    email: str, password: str
) -> Tuple[Optional[Usuario], List[str], Optional[str]]:
    """
    Autentica a un usuario de la aplicación privada por email y contraseña.
    Retorna una tupla (usuario, permisos) si las credenciales son correctas,
    o (None, []) si fallan.
    """
    user = (
        db.session.query(Usuario)
        .filter(
            Usuario.email == email.strip(),
            Usuario.eliminado == False,
            Usuario.rol != "usuario publico",
        )
        .first()
    )

    if not user:
        return None, [], "Usuario o clave incorrecto."

    if user.bloqueado is True:
        return None, [], "El usuario está bloqueado."

    if user and user.activo is False:
        return None, [], "El usuario está inactivo."

    # Traer permisos del rol del usuario
    try:
        permisos = (
            db.session.query(Rol_tiene_permiso)
            .join(Rol_permiso, Rol_permiso.nombre == Rol_tiene_permiso.permiso_id)
            .filter(Rol_tiene_permiso.rol_id == user.rol)
            .all()
        )
        permisos_nombres = [p.permiso.nombre for p in permisos]

        if bcrypt.check_password_hash(user.password, password):
            return user, permisos_nombres, "ok"
    except Exception:
        pass

    # Credenciales inválidas o error en permisos
    return None, [], "Usuario o clave incorrecto."


def get_user(user_id: int) -> Optional[Usuario]:
    return db.session.query(Usuario).filter(Usuario.id == user_id).first()


def get_user_by_email(email: str) -> Optional[Usuario]:
    return (
        db.session.query(Usuario)
        .filter(Usuario.email == email, Usuario.eliminado == False)
        .first()
    )


def delete_user(user: Usuario) -> bool:
    """Elimina (marca como eliminado) un usuario por su ID."""
    user.eliminado = True
    db.session.commit()
    return True


def edit_user(user: Usuario) -> Tuple[bool, str, Optional[Usuario]]:
    """
    Edita un usuario existente en la base de datos.
    user: instancia de Usuario con los cambios ya aplicados
    Retorna una tupla (exito: bool, mensaje: str, usuario: Optional[Usuario])
    """
    try:
        db.session.commit()
        db.session.refresh(user)
        return True, "Usuario actualizado.", user
    except IntegrityError as e:
        db.session.rollback()
        if "unique constraint" in str(e).lower():
            return False, "Ya existe un usuario con ese email.", None
        return False, f"Error al persistir: {e}", None
    except Exception as e:
        db.session.rollback()
        return False, f"Error al persistir: {e}", None


def block_user(user: Usuario) -> Tuple[bool, str, Optional[Usuario]]:
    """
    Bloquea o desbloquea un usuario existente en la base de datos.
    user: instancia de Usuario con los cambios ya aplicados
    block: True para bloquear, False para desbloquear
    Retorna una tupla (exito: bool, mensaje: str, usuario: Optional[Usuario])
    """
    try:
        user.bloqueado = True
        db.session.commit()
        db.session.refresh(user)
        return True, "Usuario bloqueado exitosamente.", user
    except Exception as e:
        db.session.rollback()
        return False, f"Error al persistir: {e}", None


def unblock_user(user: Usuario) -> Tuple[bool, str, Optional[Usuario]]:
    """
    Desbloquea un usuario existente en la base de datos.
    user: instancia de Usuario con los cambios ya aplicados
    Retorna una tupla (exito: bool, mensaje: str, usuario: Optional[Usuario])
    """
    try:
        user.bloqueado = False
        db.session.commit()
        db.session.refresh(user)
        return True, "Usuario desbloqueado exitosamente.", user
    except Exception as e:
        db.session.rollback()
        return False, f"Error al persistir: {e}", None


def reactivate_user(user: Usuario) -> bool:
    try:
        db.session.commit()
        db.session.refresh(user)
        return True
    except Exception as e:
        db.session.rollback()
        return False


def email_exists_eliminated(email: str) -> Tuple[bool, Optional[Usuario]]:
    """
    Retorna (True, usuario) si existe un usuario con ese email marcado como eliminado.
    Caso contrario (False, None).
    """
    if not email:
        return False, None
    user = (
        db.session.query(Usuario)
        .filter(Usuario.email == email.strip(), Usuario.eliminado == True)
        .first()
    )
    return (user is not None, user)
