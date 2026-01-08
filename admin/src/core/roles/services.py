from src.core.roles import repository


# Aplical a lógica de negocio antes de la consulta a la base de datos
def fetch_by_nombre(name: str):
    """
    Busca un rol por su nombre.
    """
    if name is None:
        return None
    if name.strip() == "":
        return None
    return repository.fetch_by_name(name)


def create(role):
    """
    Crea un nuevo rol con el nombre dado.
    """
    if role is None:
        return None
    if role.strip() == "":
        return None
    return repository.create(name=role)
