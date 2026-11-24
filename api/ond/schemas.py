from pydantic import BaseModel


class AfectacionIndicadores(BaseModel):
    departamentos_con_afectacion: int = 0
    desastre_departamental: int = 0
    emergencia_departamental: int = 0
    desastre_municipal: int = 0
    emergencia_municipal: int = 0
    evento_municipios: int = 0
    municipios: int = 0
    comunidades: int = 0
    familias_afectadas: int = 0
    familias_damnificadas: int = 0
    total_familias: int = 0
    has_afectadas: float = 0
    has_perdidas: float = 0
    ganado_afectadas: int = 0
    ganado_perdido: int = 0
    viviendas_afectadas: int = 0
    viviendas_destruidas: int = 0
    fallecidos: int = 0
    desaparecidos: int = 0
    evacuados: int = 0
    fecha_corte: str | None = None
    fuente: str | None = None
