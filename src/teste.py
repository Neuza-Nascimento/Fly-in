from pydantic import BaseModel, Field, model_validator, ValidationError

class Astronauta(BaseModel):
    nome: str = Field(max_length=5)
    idade: int = Field(ge=20, le=60)
    oxigenio: float = Field(ge=90, le=100)
    energia: float = Field(ge=90, le=100)
    experiencia: int = Field(ge=5)
    trabalho_em_equipa: bool = Field(default=True)

    # mode="before": recebe dados BRUTOS (dict), corre ANTES da validação de campos
    @model_validator(mode="before")
    @classmethod
    def antes(cls, dados: "Astronauta") -> "Astronauta":
        if "nome" in dados.keys():
            if len(dados["nome"]) >= 5:
                dados["nome"] = "Luana"

        if 60 < dados["idade"] < 62:
            dados["idade"] = 60

        if isinstance(dados["experiencia"], float):
            dados["experiencia"] = int(dados["experiencia"])

        if dados["experiencia"] < 5:
            dados["experiencia"] = 6


        if not (90 < dados["energia"] < 100):
            dados["energia"] = 100

        print(dados)
        return dados


try:
    neuza = Astronauta(
        nome="neuza teresa do nascimento",
        idade=61,
        oxigenio=90,
        energia=101,
        experiencia=4.9,
        trabalho_em_equipa=False,
        )
except ValidationError as e:
    print(e)


print(neuza)
