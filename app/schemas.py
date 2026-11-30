from pydantic import BaseModel, ConfigDict, Field, field_validator


class PokemonBase(BaseModel):
    name: str = Field(
        min_length=1,
        description="Nome do Pokémon. Não pode ficar vazio ou conter apenas espaços.",
        examples=["pikachu"],
    )
    type: str = Field(
        min_length=1,
        description="Tipo do Pokémon.",
        examples=["electric"],
    )
    level: int = Field(
        ge=0,
        description="Nível do Pokémon. Deve ser um número inteiro igual ou maior que zero.",
        examples=[10],
    )

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {"name": "pikachu", "type": "electric", "level": 10}
            ]
        }
    )

    @field_validator("name", "type")
    @classmethod
    def strip_and_validate_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Este campo não pode ficar vazio ou conter apenas espaços.")
        return value


class PokemonUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=1,
        description="Novo nome do Pokémon. Não pode ficar vazio ou conter apenas espaços.",
        examples=["raichu"],
    )
    type: str | None = Field(
        default=None,
        min_length=1,
        description="Novo tipo do Pokémon.",
        examples=["electric"],
    )
    level: int | None = Field(
        default=None,
        ge=0,
        description="Novo nível do Pokémon. Deve ser igual ou maior que zero.",
        examples=[15],
    )

    model_config = ConfigDict(
        json_schema_extra={"examples": [{"name": "raichu", "level": 15}]}
    )

    @field_validator("name", "type")
    @classmethod
    def strip_and_validate_optional_text(cls, value: str | None) -> str | None:
        if value is None:
            return value
        value = value.strip()
        if not value:
            raise ValueError("Este campo não pode ficar vazio ou conter apenas espaços.")
        return value


class PokemonResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int = Field(description="Identificador do Pokémon no banco de dados.", examples=[1])
    name: str = Field(description="Nome do Pokémon.", examples=["pikachu"])
    type: str = Field(description="Tipo do Pokémon.", examples=["electric"])
    level: int = Field(description="Nível do Pokémon.", examples=[10])

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "examples": [
                {"id": 1, "name": "pikachu", "type": "electric", "level": 10}
            ]
        },
    )


class PokemonCreateResponse(BaseModel):
    message: str = Field(description="Mensagem de confirmação do cadastro.")
    pokemon: PokemonResponse = Field(description="Dados do Pokémon cadastrado.")

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "message": "Pokémon pikachu criado com sucesso!",
                    "pokemon": {"id": 1, "name": "pikachu", "type": "electric", "level": 10},
                }
            ]
        }
    )


class MessageResponse(BaseModel):
    message: str = Field(description="Mensagem de confirmação da operação.")

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [{"message": "Pokémon pikachu atualizado com sucesso!"}]
        }
    )


class PokeAPIResponse(BaseModel):
    id: int = Field(description="Identificador oficial do Pokémon na PokéAPI.")
    name: str = Field(description="Nome oficial do Pokémon.")
    type: list[str] = Field(description="Tipos oficiais do Pokémon.")
    base_experience: int | None = Field(description="Experiência base do Pokémon.")
    height: int = Field(description="Altura informada pela PokéAPI.")
    weight: int = Field(description="Peso informado pela PokéAPI.")
    sprites: str | None = Field(description="URL da imagem frontal do Pokémon.")

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "id": 25,
                    "name": "pikachu",
                    "type": ["electric"],
                    "base_experience": 112,
                    "height": 4,
                    "weight": 60,
                    "sprites": "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/25.png",
                }
            ]
        }
    )
