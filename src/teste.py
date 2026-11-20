from pydantic import BaseModel, Field, model_validator, ValidationError


class Astronauta(BaseModel):
    nome: str = Field(max_length=50)
    idade: int = Field(ge=20, le=60)
    oxigenio: float = Field(ge=90, le=100)

    @model_validator(mode="before")
    @classmethod
    def antes(cls, dados: "Astronauta") -> "Astronauta":
        if "nome" in dados.keys():
            if len(dados["nome"]) >= 5:
                dados["nome"] = "Luana"

        if 60 < dados["idade"] < 62:
            dados["idade"] = 60

        return dados


try:
    neuza = {}

    neuza["nome"] = "neuza teresa do nascimento"
    neuza["idade"] = 60
    # neuza["oxigenio"] = 90
    teste = Astronauta(**neuza, oxigenio=99)
    print(teste)
except ValidationError as e:
    print(e)


