from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Pokemon
from app.pokeapi import get_pokemon
from app.schemas import (
    MessageResponse,
    PokeAPIResponse,
    PokemonBase,
    PokemonCreateResponse,
    PokemonResponse,
    PokemonUpdate,
)
from app.services.pokemon_service import (
    create_pokemon as create_pokemon_service,
    delete_pokemon as delete_pokemon_service,
    get_pokemon_by_id as get_pokemon_by_id_service,
    list_pokemons as list_pokemons_service,
    update_pokemon as update_pokemon_service,
)

router = APIRouter()


@router.get(
    "/pokemon",
    response_model=list[PokemonResponse],
    summary="Listar Pokémon cadastrados",
    description=(
        "Retorna os Pokémon armazenados no banco de dados. Use `skip` para "
        "definir quantos registros serão ignorados e `limit` para definir "
        "o número máximo de resultados."
    ),
    responses={422: {"description": "Parâmetros de paginação inválidos."}},
)
def list_pokemon(
    db: Session = Depends(get_db),
    skip: int = Query(default=0, ge=0, description="Quantidade de registros a ignorar.", examples=[0]),
    limit: int = Query(default=10, gt=0, description="Quantidade máxima de registros retornados.", examples=[10]),
):
    return list_pokemons_service(db, skip, limit)


@router.get(
    "/pokemon/id/{pokemon_id}",
    response_model=PokemonResponse,
    summary="Buscar Pokémon pelo ID",
    description="Busca um Pokémon cadastrado utilizando seu identificador no banco de dados.",
    responses={404: {"description": "Pokémon não encontrado."}},
)
def get_pokemon_by_id(pokemon_id: int, db: Session = Depends(get_db)):
    pokemon = get_pokemon_by_id_service(pokemon_id, db)

    if pokemon is None:
        raise HTTPException(status_code=404, detail="Pokémon não encontrado")

    return pokemon


@router.get(
    "/pokemon/{name}",
    response_model=PokeAPIResponse,
    summary="Buscar Pokémon pelo nome na PokéAPI",
    description=(
        "Consulta a PokéAPI externa (https://pokeapi.co/) pelo nome informado. "
        "Esta operação não consulta os registros cadastrados no banco de dados."
    ),
    responses={
        404: {"description": "O Pokémon não existe na PokéAPI."},
        503: {"description": "Não foi possível conectar à PokéAPI."},
        502: {"description": "A PokéAPI retornou uma falha na consulta."},
    },
)
def read_pokemon(name: str):
    pokemon = get_pokemon(name)

    if "error" in pokemon:
        raise HTTPException(
            status_code=pokemon.get("status_code", 502),
            detail=pokemon["error"],
        )

    return pokemon


@router.post(
    "/pokemon",
    response_model=PokemonCreateResponse,
    summary="Cadastrar Pokémon",
    description=(
        "Cadastra um Pokémon no banco de dados. O nome e o tipo não podem "
        "ser vazios, e o nível deve ser igual ou maior que zero. Nomes duplicados não são permitidos."
    ),
    responses={
        409: {"description": "Já existe um Pokémon cadastrado com esse nome."},
        422: {"description": "Os dados enviados não passaram pela validação."},
    },
)
def create_pokemon(pokemon: PokemonBase, db: Session = Depends(get_db)):
    new_pokemon = Pokemon(
        name=pokemon.name,
        type=pokemon.type,
        level=pokemon.level,
    )
    try:
        created_pokemon = create_pokemon_service(new_pokemon, db)
        return {
            "message": f"Pokémon {created_pokemon.name} criado com sucesso!",
            "pokemon": created_pokemon,
        }
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.put(
    "/pokemon/{pokemon_id}",
    response_model=MessageResponse,
    summary="Atualizar Pokémon",
    description=(
        "Atualiza os campos informados de um Pokémon cadastrado. "
        "Campos omitidos permanecem inalterados. O nome não pode ser vazio "
        "e o nível deve ser igual ou maior que zero."
    ),
    responses={
        404: {"description": "Pokémon não encontrado."},
        409: {"description": "Já existe outro Pokémon com o nome informado."},
        422: {"description": "Os dados enviados não passaram pela validação."},
    },
)
def update_pokemon(pokemon_id: int, pokemon: PokemonUpdate, db: Session = Depends(get_db)):
    try:
        updated_pokemon = update_pokemon_service(pokemon_id, pokemon, db)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    if updated_pokemon is None:
        raise HTTPException(status_code=404, detail="Pokémon não encontrado")

    return {"message": f"Pokémon {updated_pokemon.name} atualizado com sucesso!"}


@router.delete(
    "/pokemon/{pokemon_id}",
    response_model=MessageResponse,
    summary="Excluir Pokémon",
    description="Remove permanentemente do banco de dados o Pokémon correspondente ao ID informado.",
    responses={404: {"description": "Pokémon não encontrado."}},
)
def delete_pokemon(pokemon_id: int, db: Session = Depends(get_db)):
    deleted_pokemon = delete_pokemon_service(pokemon_id, db)

    # O serviço retorna None somente quando o registro não existe.
    # Uma string vazia não deve ser confundida com ausência do registro.
    if deleted_pokemon is None:
        raise HTTPException(status_code=404, detail="Pokémon não encontrado")

    return {"message": f"Pokémon {deleted_pokemon} deletado com sucesso!"}
