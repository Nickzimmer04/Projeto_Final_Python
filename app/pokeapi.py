import httpx


# Consulta a PokéAPI externa pelo nome do Pokémon.
def get_pokemon(name: str):
    try:
        response = httpx.get(
            f"https://pokeapi.co/api/v2/pokemon/{name.strip().lower()}",
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()
        return {
            "id": data["id"],
            "name": data["name"],
            "type": [item["type"]["name"] for item in data["types"]],
            "base_experience": data["base_experience"],
            "height": data["height"],
            "weight": data["weight"],
            "sprites": data["sprites"]["front_default"],
        }
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code == 404:
            return {"error": "Pokémon não encontrado na PokéAPI.", "status_code": 404}
        return {
            "error": "A PokéAPI retornou uma resposta de erro.",
            "status_code": 502,
        }
    except httpx.RequestError:
        return {
            "error": "Não foi possível conectar à PokéAPI no momento.",
            "status_code": 503,
        }
    except (KeyError, TypeError, ValueError):
        return {
            "error": "A resposta recebida da PokéAPI é inválida.",
            "status_code": 502,
        }
